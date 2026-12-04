import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path, PurePosixPath


PARTITIONS = ("system", "system_ext", "product", "vendor", "odm")
KERNEL_CASES = {"live", "candidate"}
PROPERTY_NAMES = {
    "ro.product.first_api_level",
    "ro.boot.product.hardware.sku",
    "ro.boot.product.vendor.sku",
}
SHA256 = re.compile(r"^[0-9a-f]{64}$")
IMAGE_ID = re.compile(r"^sha256:[0-9a-f]{64}$")


class BundleError(Exception):
    pass


def read_json(path):
    try:
        with Path(path).open("r", encoding="utf-8") as source:
            return json.load(source)
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise BundleError("manifest_unreadable") from None


def safe_path(root, relative):
    if not isinstance(relative, str):
        raise BundleError("invalid_bundle_path")
    path = PurePosixPath(relative)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise BundleError("invalid_bundle_path")
    current = root
    try:
        for part in path.parts:
            current = current / part
            mode = current.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise BundleError("bundle_symlink_rejected")
    except OSError:
        raise BundleError("bundle_input_missing") from None
    try:
        current.resolve(strict=True).relative_to(root.resolve(strict=True))
    except (OSError, ValueError):
        raise BundleError("bundle_path_outside_root") from None
    return current


def verify_file(root, relative, expected_bytes, expected_digest):
    if not isinstance(expected_bytes, int) or expected_bytes < 0:
        raise BundleError("invalid_file_record")
    if not isinstance(expected_digest, str) or not SHA256.fullmatch(expected_digest):
        raise BundleError("invalid_file_record")
    path = safe_path(root, relative)
    try:
        mode = path.stat().st_mode
        if not stat.S_ISREG(mode):
            raise BundleError("bundle_file_type_rejected")
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as source:
            while True:
                block = source.read(1024 * 1024)
                if not block:
                    break
                size += len(block)
                digest.update(block)
    except OSError:
        raise BundleError("bundle_input_unreadable") from None
    if size != expected_bytes or digest.hexdigest() != expected_digest:
        raise BundleError("bundle_input_hash_mismatch")
    return path


def actual_files(directory):
    found = set()
    try:
        for current, directories, files in os.walk(directory, followlinks=False):
            current_path = Path(current)
            for name in directories:
                if (current_path / name).is_symlink():
                    raise BundleError("bundle_symlink_rejected")
            for name in files:
                path = current_path / name
                if path.is_symlink() or not path.is_file():
                    raise BundleError("bundle_file_type_rejected")
                found.add(path.relative_to(directory).as_posix())
    except OSError:
        raise BundleError("bundle_inventory_unreadable") from None
    return found


def validate_manifest(manifest_path):
    manifest_path = Path(manifest_path)
    root = manifest_path.parent
    if root.is_symlink() or not root.is_dir():
        raise BundleError("bundle_root_invalid")
    manifest = read_json(manifest_path)
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise BundleError("unsupported_manifest_schema")

    checker = manifest.get("checker")
    if not isinstance(checker, dict):
        raise BundleError("checker_record_missing")
    checker_path = safe_path(root, checker.get("path"))
    if not checker_path.stat().st_mode & stat.S_IXUSR:
        raise BundleError("checker_not_executable")
    verify_file(root, checker.get("path"), checker.get("bytes"), checker.get("sha256"))

    container = manifest.get("container")
    if not isinstance(container, dict) or container.get("platform") != "linux/amd64":
        raise BundleError("unsupported_container_platform")
    image_id = container.get("image_id")
    if not isinstance(image_id, str) or not IMAGE_ID.fullmatch(image_id):
        raise BundleError("invalid_container_image_id")

    properties = manifest.get("properties")
    if not isinstance(properties, dict) or set(properties) != PROPERTY_NAMES:
        raise BundleError("invalid_checker_properties")
    if any(not isinstance(value, str) or any(ord(char) < 32 for char in value) for value in properties.values()):
        raise BundleError("invalid_checker_properties")

    partitions = manifest.get("partitions")
    if not isinstance(partitions, dict) or set(partitions) != set(PARTITIONS):
        raise BundleError("invalid_partition_inventory")
    verified_file_count = 0
    for name in PARTITIONS:
        record = partitions[name]
        if not isinstance(record, dict) or not isinstance(record.get("files"), list):
            raise BundleError("invalid_partition_inventory")
        files = record["files"]
        if record.get("status") == "not_present":
            if name != "product" or files:
                raise BundleError("partition_missing_without_capture_status")
            if record.get("path") is not None:
                raise BundleError("missing_partition_has_path")
            if (root / "partitions" / name).exists():
                raise BundleError("missing_partition_has_directory")
            continue
        if record.get("status") != "present" or record.get("path") != f"partitions/{name}":
            raise BundleError("invalid_partition_status")
        directory = safe_path(root, record["path"])
        if not directory.is_dir():
            raise BundleError("partition_directory_missing")
        expected_paths = set()
        for item in files:
            if not isinstance(item, dict):
                raise BundleError("invalid_file_record")
            relative = item.get("path")
            relative_path = PurePosixPath(relative) if isinstance(relative, str) else None
            if (
                relative_path is None
                or relative_path.is_absolute()
                or not relative_path.parts
                or any(part in {"", ".", ".."} for part in relative_path.parts)
                or relative in expected_paths
            ):
                raise BundleError("invalid_file_record")
            expected_paths.add(relative)
            verify_file(
                root,
                f"partitions/{name}/{relative}",
                item.get("bytes"),
                item.get("sha256"),
            )
            verified_file_count += 1
        if actual_files(directory) != expected_paths:
            raise BundleError("partition_file_inventory_mismatch")

    empty_product = safe_path(root, "empty-product")
    if not empty_product.is_dir() or actual_files(empty_product):
        raise BundleError("empty_product_directory_invalid")

    kernel = manifest.get("kernel")
    if not isinstance(kernel, dict) or set(kernel) != KERNEL_CASES:
        raise BundleError("invalid_kernel_inventory")
    for name in sorted(KERNEL_CASES):
        record = kernel[name]
        if not isinstance(record, dict) or record.get("version") != "5.10.43":
            raise BundleError("invalid_kernel_record")
        verify_file(root, record.get("path"), record.get("bytes"), record.get("sha256"))

    return root, manifest, verified_file_count


def docker_image_id(docker, image_id):
    result = subprocess.run(
        [docker, "image", "inspect", "--format", "{{.Id}}", image_id],
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )
    if result.returncode != 0 or result.stdout.strip() != image_id:
        raise BundleError("container_image_id_mismatch")


def build_command(root, manifest, case, docker="docker"):
    if case not in {"metadata", *KERNEL_CASES}:
        raise BundleError("unsupported_check_case")
    checker = manifest["checker"]
    container = manifest["container"]
    command = [
        docker,
        "run",
        "--rm",
        "--pull=never",
        "--platform",
        container["platform"],
        "--network",
        "none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user",
        "65534:65534",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=16m",
        "--mount",
        f"type=bind,src={root},dst=/bundle,readonly",
        container["image_id"],
        f"/bundle/{checker['path']}",
        "--check-compat",
    ]
    for partition in PARTITIONS:
        path = manifest["partitions"][partition].get("path")
        if partition == "product" and manifest["partitions"][partition]["status"] == "not_present":
            continue
        command.extend(["--dirmap", f"/{partition}:/bundle/{path}"])
    if manifest["partitions"]["product"]["status"] == "not_present":
        command.extend(["--dirmap", "/product:/bundle/empty-product"])
    for name in sorted(manifest["properties"]):
        command.extend(["--property", f"{name}={manifest['properties'][name]}"])
    if case in KERNEL_CASES:
        kernel = manifest["kernel"][case]
        command.extend(["--kernel", f"{kernel['version']}:/bundle/{kernel['path']}"])
    return command


def run_case(manifest_path, case, docker="docker"):
    root, manifest, file_count = validate_manifest(manifest_path)
    docker_image_id(docker, manifest["container"]["image_id"])
    command = build_command(root, manifest, case, docker)
    try:
        result = subprocess.run(command, capture_output=True, check=False)
    except FileNotFoundError:
        raise BundleError("docker_not_found") from None
    stdout = result.stdout.decode("utf-8", errors="replace")
    lines = {line.strip() for line in stdout.splitlines()}
    if result.returncode == 0 and "COMPATIBLE" in lines:
        checker_result = "compatible"
    elif result.returncode == 65 or "INCOMPATIBLE" in lines:
        checker_result = "incompatible"
    else:
        checker_result = "checker_error"
    return {
        "schema_version": 1,
        "case": case,
        "checker_result": checker_result,
        "exit_code": result.returncode,
        "manifest_verified_file_count": file_count,
        "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
        "stdout_line_count": len(stdout.splitlines()),
    }


def parse_arguments():
    parser = argparse.ArgumentParser(prog="vintf-runner")
    subparsers = parser.add_subparsers(dest="action", required=True)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("manifest")
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("manifest")
    run_parser.add_argument("--case", choices=("metadata", "live", "candidate"), required=True)
    run_parser.add_argument("--docker", default="docker")
    return parser.parse_args()


def main():
    args = parse_arguments()
    try:
        if args.action == "validate":
            _, _, count = validate_manifest(args.manifest)
            print(json.dumps({"schema_version": 1, "validation": "passed", "verified_file_count": count}, sort_keys=True))
            return 0
        print(json.dumps(run_case(args.manifest, args.case, args.docker), sort_keys=True))
        return 0
    except BundleError as error:
        print(f"VINTF runner stopped: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
