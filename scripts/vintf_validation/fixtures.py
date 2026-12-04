import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

from runner import run_case, validate_manifest


HAL_MATRIX = """<compatibility-matrix version="1.0" type="framework" level="4">
  <hal format="aidl" optional="{optional}">
    <name>android.hardware.example</name>
    <version>{version}</version>
    <interface><name>IExample</name><instance>default</instance></interface>
  </hal>
</compatibility-matrix>
"""
FRAMEWORK_MANIFEST = """<manifest version="1.0" type="framework"/>
"""
SYSTEM_DEVICE_MATRIX = """<compatibility-matrix version="4.0" type="framework">
  <sepolicy>
    <kernel-sepolicy-version>30</kernel-sepolicy-version>
    <sepolicy-version>31.0</sepolicy-version>
  </sepolicy>
</compatibility-matrix>
"""
DEVICE_MANIFEST = """<manifest version="1.0" type="device" target-level="4">
  <sepolicy><version>31.0</version></sepolicy>
{hal}
</manifest>
"""
DEVICE_HAL = """  <hal format="aidl">
    <name>android.hardware.example</name>
    <version>{version}</version>
    <interface><name>IExample</name><instance>{instance}</instance></interface>
  </hal>
"""
DEVICE_MATRIX = """<compatibility-matrix version="1.0" type="device" target-level="4"/>
"""
EXPECTED_CASES = {
    "optional_hal_absent": "compatible",
    "missing_required_instance": "incompatible",
    "version_mismatch": "incompatible",
    "malformed_manifest": {"checker_result": "checker_error", "exit_code": 70},
}


def digest_record(path, relative):
    content = path.read_bytes()
    return {
        "path": relative,
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def write_input(root, partition, relative, content):
    path = root / "partitions" / partition / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return digest_record(path, relative)


def fixture_documents(case):
    if case == "optional_hal_absent":
        framework_matrix = HAL_MATRIX.format(optional="true", version="1")
        provided_hal = ""
    elif case == "missing_required_instance":
        framework_matrix = HAL_MATRIX.format(optional="false", version="1")
        provided_hal = DEVICE_HAL.format(version="1", instance="other")
    elif case == "version_mismatch":
        framework_matrix = HAL_MATRIX.format(optional="false", version="2")
        provided_hal = DEVICE_HAL.format(version="1", instance="default")
    elif case == "malformed_manifest":
        framework_matrix = HAL_MATRIX.format(optional="false", version="1")
        provided_hal = ""
    else:
        raise ValueError("unknown fixture")
    device_manifest = DEVICE_MANIFEST.format(hal=provided_hal)
    if case == "malformed_manifest":
        device_manifest = "<manifest version=\"1.0\" type=\"device\""
    return {
        "system/etc/vintf/manifest.xml": FRAMEWORK_MANIFEST,
        "system/etc/vintf/compatibility_matrix.4.xml": framework_matrix,
        "system/etc/vintf/compatibility_matrix.device.xml": SYSTEM_DEVICE_MATRIX,
        "vendor/etc/vintf/manifest.xml": device_manifest,
        "vendor/etc/vintf/compatibility_matrix.xml": DEVICE_MATRIX,
    }


def create_fixture_bundle(root, case, source_root, source_manifest):
    checker_record = source_manifest["checker"]
    checker_source = source_root / checker_record["path"]
    checker_destination = root / checker_record["path"]
    checker_destination.parent.mkdir(parents=True, exist_ok=True)
    if not checker_destination.exists():
        os.link(checker_source, checker_destination)

    (root / "empty-product").mkdir(exist_ok=True)
    partitions = {}
    for name in ("system", "system_ext", "vendor", "odm"):
        (root / "partitions" / name).mkdir(parents=True, exist_ok=True)
        partitions[name] = {
            "status": "present",
            "path": f"partitions/{name}",
            "files": [],
        }
    partitions["product"] = {"status": "not_present", "path": None, "files": []}

    for path, content in fixture_documents(case).items():
        partition, relative = path.split("/", 1)
        partitions[partition]["files"].append(write_input(root, partition, relative, content))

    kernel = {}
    for name in ("live", "candidate"):
        relative = f"kernel/{name}.config"
        config = root / relative
        config.parent.mkdir(exist_ok=True)
        config.write_text("CONFIG_FIXTURE=y\n", encoding="utf-8")
        kernel[name] = {**digest_record(config, relative), "version": "5.10.43"}

    manifest = {
        "schema_version": 1,
        "checker": checker_record,
        "container": source_manifest["container"],
        "properties": source_manifest["properties"],
        "partitions": partitions,
        "kernel": kernel,
    }
    path = root / "manifest.json"
    path.write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    return path


def expected_matches(case, result):
    expected = EXPECTED_CASES[case]
    if isinstance(expected, dict):
        return all(result.get(key) == value for key, value in expected.items())
    return result["checker_result"] == expected


def main():
    parser = argparse.ArgumentParser(prog="vintf-fixtures")
    parser.add_argument("manifest", help="verified private input bundle manifest")
    parser.add_argument("--docker", default="docker")
    args = parser.parse_args()
    source_root, source_manifest, _ = validate_manifest(args.manifest)
    report = []
    with tempfile.TemporaryDirectory(prefix="vintf-fixtures-") as temporary:
        root = Path(temporary) / "synthetic"
        root.mkdir()
        for case in EXPECTED_CASES:
            manifest_path = create_fixture_bundle(root, case, source_root, source_manifest)
            result = run_case(manifest_path, "metadata", args.docker)
            report.append({
                "case": case,
                "expected": EXPECTED_CASES[case],
                "actual": result["checker_result"],
                "exit_code": result["exit_code"],
                "passed": expected_matches(case, result),
                "stdout_sha256": result["stdout_sha256"],
            })
    print(json.dumps({"schema_version": 1, "fixtures": report}, sort_keys=True))
    return 0 if all(item["passed"] for item in report) else 1


if __name__ == "__main__":
    raise SystemExit(main())
