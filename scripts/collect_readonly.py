import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


PROPERTY_NAMES = (
    "ro.product.model",
    "ro.product.device",
    "ro.build.display.id",
    "ro.build.version.incremental",
    "ro.build.version.release",
    "ro.build.version.sdk",
    "ro.product.first_api_level",
    "ro.board.first_api_level",
    "ro.hardware",
    "ro.soc.model",
    "ro.boot.dynamic_partitions",
    "ro.boot.slot_suffix",
    "ro.build.ab_update",
    "ro.product.cpu.abi",
)

VINTF_PATHS = (
    "/vendor/etc/vintf/manifest.xml",
    "/vendor/etc/vintf/compatibility_matrix.xml",
    "/odm/etc/vintf/manifest.xml",
    "/odm/etc/vintf/compatibility_matrix.xml",
    "/system/etc/vintf/manifest.xml",
    "/system/etc/vintf/compatibility_matrix.xml",
    "/system_ext/etc/vintf/manifest.xml",
    "/system_ext/etc/vintf/compatibility_matrix.xml",
    "/product/etc/vintf/manifest.xml",
    "/product/etc/vintf/compatibility_matrix.xml",
)

REDACTIONS = (
    (re.compile(r"(?<![0-9A-Fa-f])(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}(?![0-9A-Fa-f])"), "[redacted-mac]"),
    (re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"), "[redacted-email]"),
    (re.compile(r"(?i)\b(?:serial(?:[_ ]?(?:no|number))?|account(?:[_ ]?id)?|user(?:[_ ]?(?:id|name))?|email|ssid|bssid|mac(?:[_ ]?address)?)\s*[:=]\s*[^\s,;]+"), "[redacted-identifier]"),
)

DENIED = re.compile(r"permission denied|operation not permitted|permission denial", re.I)
MISSING = re.compile(r"no such file|not found|does not exist", re.I)
MODE_BLOCK = re.compile(r"\{([^{}\n]+)\}")
MODE_FIELD = re.compile(r"\b(id|modeId|width|height|fps|refreshRate)\s*[=:]\s*([0-9.]+)", re.I)
ACTIVE_MODE = re.compile(r"\b(?:mActiveModeId|activeModeId)\s*[=:]\s*(\d+)", re.I)
INPUT_DEVICE = re.compile(r"^\s*add device\s+\d+\s*:\s*(?:/dev/input/)?(event\d+)\b", re.I)
INPUT_NAME = re.compile(r'^\s*name:\s*"([^"\n]{1,200})"\s*$', re.I)


class StopCollection(Exception):
    pass


def redact(value):
    result = "".join(character for character in str(value) if character.isprintable())
    for pattern, replacement in REDACTIONS:
        result = pattern.sub(replacement, result)
    return result.strip()[:256]


def run(command, timeout=45):
    try:
        return subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=timeout)
    except FileNotFoundError:
        raise StopCollection("adb_not_found")
    except subprocess.TimeoutExpired:
        raise StopCollection("adb_timeout")


def classify(result):
    combined = (result.stdout or "") + "\n" + (result.stderr or "")
    if DENIED.search(combined):
        return "permission_denied"
    if MISSING.search(combined) and (result.returncode != 0 or not result.stdout.strip()):
        return "not_present"
    if result.returncode == 0:
        return "ok"
    return "command_error"


def parse_arguments():
    parser = argparse.ArgumentParser(prog="collect_readonly")
    parser.add_argument("--evidence", required=True, help="Unique evidence label such as E090")
    parser.add_argument("--output-dir", required=True, help="Private output directory outside this repository")
    parser.add_argument("--expected-model", default="MLR-W09")
    parser.add_argument("--expected-device", default="HWMLR")
    parser.add_argument("--expected-build", default="MLR-W09 4.3.0.118(C301E3R1P2)")
    parser.add_argument("--expected-incremental", default="104.3.0.118C301")
    return parser.parse_args()


def validate_output(args):
    if not re.fullmatch(r"E\d{3}", args.evidence):
        raise StopCollection("invalid_evidence_label")
    repository = Path(__file__).resolve().parents[1]
    output = Path(args.output_dir).expanduser().resolve()
    try:
        output.relative_to(repository)
        raise StopCollection("output_must_be_outside_repository")
    except ValueError:
        pass
    if output == Path(output.anchor):
        raise StopCollection("invalid_output_directory")
    return output


def one_ready_device():
    result = run(["adb", "devices"])
    if classify(result) != "ok":
        raise StopCollection("adb_devices_failed")
    rows = []
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] in {"device", "offline", "unauthorized"}:
            rows.append((fields[0], fields[1]))
    if len(rows) != 1 or rows[0][1] != "device":
        raise StopCollection("expected_exactly_one_ready_target")
    return rows[0][0]


def adb(serial, *arguments):
    return run(["adb", "-s", serial, *arguments])


def get_property(serial, name):
    result = adb(serial, "shell", "getprop", name)
    if classify(result) != "ok":
        raise StopCollection("identity_property_read_failed")
    return result.stdout.strip()


def check_identity(serial, args):
    expected = {
        "ro.product.model": args.expected_model,
        "ro.product.device": args.expected_device,
        "ro.build.display.id": args.expected_build,
        "ro.build.version.incremental": args.expected_incremental,
    }
    values = {name: get_property(serial, name) for name in expected}
    if values != expected:
        raise StopCollection("identity_guard_failed")
    return values


def read_query(data, serial, label, arguments, missing_ok=False):
    result = adb(serial, *arguments)
    status = classify(result)
    if missing_ok and status == "ok" and MISSING.search(result.stdout) and not result.stdout.lstrip().startswith("<"):
        status = "not_present"
    data["queries"].append({"name": label, "status": status, "exit_code": result.returncode})
    if status == "ok":
        return result.stdout
    if status == "not_present" and missing_ok:
        return None
    data["status"] = "blocked" if status == "permission_denied" else "incomplete"
    data["stopped_at"] = label
    raise StopCollection("collection_stopped")


def parse_display(output):
    modes = set()
    active = None
    for line in output.splitlines():
        active_match = ACTIVE_MODE.search(line)
        if active_match:
            active = int(active_match.group(1))
        for block in MODE_BLOCK.findall(line):
            fields = {}
            for key, value in MODE_FIELD.findall(block):
                fields[key.lower()] = value
            width = fields.get("width")
            height = fields.get("height")
            rate = fields.get("fps") or fields.get("refreshrate")
            if width and height and rate:
                try:
                    modes.add((int(width), int(height), float(rate)))
                except ValueError:
                    continue
    return {
        "active_mode_id": active,
        "modes": [
            {"width": width, "height": height, "refresh_rate_hz": rate}
            for width, height, rate in sorted(modes)
        ],
        "parse_status": "parsed" if modes else "no_mode_records_parsed",
    }


def parse_input(output):
    devices = []
    current = None
    for line in output.splitlines():
        device_match = INPUT_DEVICE.match(line)
        if device_match:
            if current and current.get("name"):
                devices.append(current)
            current = {"event_node": device_match.group(1)}
        if current is None:
            continue
        name_match = INPUT_NAME.match(line)
        if name_match:
            current["name"] = redact(name_match.group(1))
    if current and current.get("name"):
        devices.append(current)
    unique = {(device["event_node"], device["name"]) for device in devices if device.get("name")}
    return {
        "devices": [{"event_node": node, "name": name} for node, name in sorted(unique)],
        "parse_status": "parsed" if unique else "no_device_names_parsed",
    }


def child_text(element, name):
    for child in element:
        if child.tag.rsplit("}", 1)[-1] == name and child.text:
            return redact(child.text)
    return ""


def parse_vintf(xml_text):
    root = ET.fromstring(xml_text)
    root_tag = root.tag.rsplit("}", 1)[-1]
    root_level = root.attrib.get("target-level", "") if root_tag == "manifest" else root.attrib.get("level", "")
    interfaces = set()
    for hal in root.iter():
        if hal.tag.rsplit("}", 1)[-1] != "hal":
            continue
        package = child_text(hal, "name")
        hal_format = redact(hal.attrib.get("format", ""))
        optional = redact(hal.attrib.get("optional", "false"))
        versions = [redact(child.text) for child in hal if child.tag.rsplit("}", 1)[-1] == "version" and child.text]
        for interface in hal:
            if interface.tag.rsplit("}", 1)[-1] != "interface":
                continue
            name = child_text(interface, "name")
            instances = [
                (child.tag.rsplit("}", 1)[-1], redact(child.text))
                for child in interface
                if child.tag.rsplit("}", 1)[-1] in {"instance", "regex-instance"} and child.text
            ]
            for instance_kind, instance in instances or [("", "")]:
                interfaces.add((package, ",".join(versions), hal_format, optional, name, instance_kind, instance))
        for fqname in hal:
            if fqname.tag.rsplit("}", 1)[-1] == "fqname" and fqname.text:
                interfaces.add((package, ",".join(versions), hal_format, optional, redact(fqname.text), "fqname", ""))
    return {
        "root_tag": redact(root_tag),
        "root_type": redact(root.attrib.get("type", "")),
        "root_version": redact(root.attrib.get("version", "")),
        "target_level": redact(root.attrib.get("target-level", "")),
        "root_level": redact(root_level),
        "interfaces": [
            {
                "package": package,
                "version": version,
                "format": hal_format,
                "optional": optional,
                "interface": name,
                "instance_kind": instance_kind,
                "instance": instance,
            }
            for package, version, hal_format, optional, name, instance_kind, instance in sorted(interfaces)
        ],
    }


def collect(serial, identity):
    data = {
        "schema_version": 1,
        "evidence": "",
        "capture_date": datetime.date.today().isoformat(),
        "status": "complete",
        "device": {name: redact(value) for name, value in identity.items()},
        "host": {},
        "properties": {},
        "display": {},
        "input": {},
        "vintf": [],
        "queries": [],
        "issues": [],
    }
    try:
        version = run(["adb", "version"])
        if classify(version) != "ok":
            raise StopCollection("adb_version_failed")
        version_lines = [line.strip() for line in version.stdout.splitlines() if re.fullmatch(r"(?:Android Debug Bridge version|Version)\s+[A-Za-z0-9._-]+", line.strip())]
        data["host"]["adb_version"] = version_lines
        for name in PROPERTY_NAMES:
            if name in identity:
                data["properties"][name] = redact(identity[name])
                continue
            output = read_query(data, serial, name, ("shell", "getprop", name))
            data["properties"][name] = redact(output.strip())
        display = read_query(data, serial, "dumpsys display", ("shell", "dumpsys", "display"))
        data["display"] = parse_display(display)
        input_dump = read_query(data, serial, "getevent -lp", ("shell", "getevent", "-lp"))
        data["input"] = parse_input(input_dump)
        for path in VINTF_PATHS:
            output = read_query(data, serial, path, ("exec-out", "cat", path), missing_ok=True)
            if output is None:
                data["vintf"].append({"path": path, "status": "not_present"})
                continue
            if not output.strip():
                data["vintf"].append({"path": path, "status": "empty_response"})
                continue
            try:
                manifest = parse_vintf(output)
            except ET.ParseError:
                data["status"] = "incomplete"
                data["issues"].append({"path": path, "status": "xml_parse_error"})
                data["vintf"].append({"path": path, "status": "xml_parse_error"})
                continue
            data["vintf"].append({"path": path, "status": "parsed", **manifest})
    except StopCollection as error:
        if not data.get("stopped_at"):
            data["status"] = "incomplete"
            data["stopped_at"] = data["queries"][-1]["name"] if data["queries"] else "collector"
            data["stop_reason"] = str(error)
    return data


def markdown(data):
    def cell(value):
        return str(value).replace("|", "\\|").replace("`", "'").replace("\n", " ")

    def inline(value):
        return str(value).replace("`", "'").replace("\r", " ").replace("\n", " ")

    lines = [
        f"# {data['evidence']}: Read-only device collection",
        "",
        f"Capture date: {data['capture_date']}",
        f"Collection status: {data['status']}",
        "",
        "## Device/build",
        "",
        "| Property | Value |",
        "|---|---|",
    ]
    for name, value in data["device"].items():
        lines.append(f"| `{cell(name)}` | `{cell(value)}` |")
    lines.extend(["", "## Properties", "", "| Property | Value |", "|---|---|"])
    for name, value in data["properties"].items():
        lines.append(f"| `{cell(name)}` | `{cell(value) if value else '<empty>'}` |")
    lines.extend(["", "## Display modes", ""])
    if data["display"].get("modes"):
        lines.extend(["| Width | Height | Refresh rate (Hz) |", "|---:|---:|---:|"])
        for mode in data["display"]["modes"]:
            lines.append(f"| {mode['width']} | {mode['height']} | {mode['refresh_rate_hz']} |")
    else:
        lines.append(f"No display mode records parsed (`{data['display'].get('parse_status', 'not_read')}`).")
    lines.extend(["", "## Input names", ""])
    lines.extend(f"- `{cell(device['event_node'])}`: `{cell(device['name'])}`" for device in data["input"].get("devices", []))
    if not data["input"].get("devices"):
        lines.append(f"No input names parsed (`{data['input'].get('parse_status', 'not_read')}`).")
    lines.extend(["", "## VINTF", ""])
    for item in data["vintf"]:
        lines.append(f"### `{item['path']}`")
        lines.append("")
        if item["status"] != "parsed":
            lines.append(f"Status: `{item['status']}`")
            lines.append("")
            continue
        lines.append(
            f"Root: `{inline(item['root_tag'])}` type `{inline(item['root_type'])}` "
            f"version `{inline(item['root_version'])}`, level `{inline(item['root_level'])}`"
        )
        for interface in item["interfaces"]:
            lines.append(
                f"- `{inline(interface['package'])}` {inline(interface['version'])} "
                f"`{inline(interface['format'])}` optional `{inline(interface['optional'])}` "
                f"`{inline(interface['interface'])}` "
                f"{inline(interface['instance_kind'])} `{inline(interface['instance'])}`"
            )
        lines.append("")
    if data.get("stopped_at"):
        lines.extend(["## Stop point", "", f"Collection stopped at `{cell(data['stopped_at'])}`. Raw error text was not retained.", ""])
    if data.get("issues"):
        lines.extend(["## Collection issues", ""])
        lines.extend(f"- `{cell(issue['path'])}`: `{cell(issue['status'])}`" for issue in data["issues"])
        lines.append("")
    lines.extend(["## Privacy", "", "The collector stores only allowlisted fields and parsed summaries. It does not save raw command output or the ADB serial. Review the artifacts before sharing.", ""])
    return "\n".join(lines)


def write_artifacts(data, output):
    stem = f"{data['evidence']}-readonly-collector"
    json_path = output / f"{stem}.json"
    markdown_path = output / f"{stem}.md"
    if json_path.exists() or markdown_path.exists():
        raise StopCollection("evidence_output_exists")
    output.mkdir(parents=True, exist_ok=True)
    with json_path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    with markdown_path.open("x", encoding="utf-8") as stream:
        stream.write(markdown(data))


def main():
    args = parse_arguments()
    try:
        output = validate_output(args)
        serial = one_ready_device()
        identity = check_identity(serial, args)
        data = collect(serial, identity)
        data["evidence"] = args.evidence
    except StopCollection as error:
        print(f"collector_stopped={error}", file=sys.stderr)
        return 2
    try:
        write_artifacts(data, output)
    except StopCollection as error:
        print(f"collector_stopped={error}", file=sys.stderr)
        return 2
    except OSError:
        print("collector_stopped=artifact_write_failed", file=sys.stderr)
        return 2
    status = data["status"]
    print(f"evidence={args.evidence}; status={status}; artifacts_written=2; output=private_directory")
    return 0 if status == "complete" else 2


if __name__ == "__main__":
    sys.exit(main())
