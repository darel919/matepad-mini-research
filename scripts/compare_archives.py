import argparse
import hashlib
import json
import posixpath
import re
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path


CONFIG_ASSIGNMENT = re.compile(r"CONFIG_([A-Za-z0-9_]+)=(.*)")
CONFIG_DISABLED = re.compile(r"# CONFIG_([A-Za-z0-9_]+) is not set")
MAX_CONFIG_BYTES = 16 * 1024 * 1024


class ArchiveComparisonError(ValueError):
    pass


@dataclass(frozen=True)
class ArchivedFile:
    size: int
    sha256: str


def normalize_member_name(name):
    if posixpath.isabs(name):
        raise ArchiveComparisonError(f"absolute archive path: {name!r}")
    if ".." in name.split("/"):
        raise ArchiveComparisonError(f"parent traversal archive path: {name!r}")
    normalized = posixpath.normpath(name)
    if normalized == ".." or normalized.startswith("../"):
        raise ArchiveComparisonError(f"parent traversal archive path: {name!r}")
    return normalized


def normalize_prefix(prefix):
    normalized = normalize_member_name(prefix.rstrip("/"))
    if normalized in {"", "."}:
        raise ArchiveComparisonError("archive prefix must name a directory")
    return normalized


def archive_files(archive_path, prefix):
    normalized_prefix = normalize_prefix(prefix)
    selected = {}
    seen = set()
    with tarfile.open(archive_path, "r:*") as archive:
        for member in archive:
            name = normalize_member_name(member.name)
            if not name.startswith(normalized_prefix + "/"):
                continue
            relative = name[len(normalized_prefix) + 1:]
            if not relative or relative in seen:
                raise ArchiveComparisonError(f"duplicate normalized archive path: {relative!r}")
            seen.add(relative)
            if not member.isfile():
                continue
            content = archive.extractfile(member)
            if content is None:
                raise ArchiveComparisonError(f"unable to read archive member: {relative!r}")
            digest = hashlib.sha256()
            read_size = 0
            for block in iter(lambda: content.read(1024 * 1024), b""):
                digest.update(block)
                read_size += len(block)
            if read_size != member.size:
                raise ArchiveComparisonError(f"archive member size mismatch: {relative!r}")
            selected[relative] = ArchivedFile(member.size, digest.hexdigest())
    return selected


def read_archive_file(archive_path, prefix, relative_path):
    normalized_prefix = normalize_prefix(prefix)
    normalized_relative = normalize_member_name(relative_path)
    if normalized_relative in {"", "."} or normalized_relative.startswith("../"):
        raise ArchiveComparisonError("archive member path must be relative to its prefix")
    full_path = normalized_prefix + "/" + normalized_relative
    result = None
    found = False
    with tarfile.open(archive_path, "r:*") as archive:
        for member in archive:
            name = normalize_member_name(member.name)
            if name != full_path:
                continue
            if found:
                raise ArchiveComparisonError(f"duplicate normalized archive path: {normalized_relative!r}")
            found = True
            if not member.isfile():
                raise ArchiveComparisonError(f"requested archive member is not a regular file: {normalized_relative!r}")
            if member.size > MAX_CONFIG_BYTES:
                raise ArchiveComparisonError(f"requested text member exceeds size limit: {normalized_relative!r}")
            content = archive.extractfile(member)
            if content is None:
                raise ArchiveComparisonError(f"unable to read archive member: {normalized_relative!r}")
            result = content.read()
            if len(result) != member.size:
                raise ArchiveComparisonError(f"archive member size mismatch: {normalized_relative!r}")
    if result is None:
        raise ArchiveComparisonError(f"archive member not found: {normalized_relative!r}")
    return result


def parse_kernel_config(content):
    values = {}
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ArchiveComparisonError("kernel config is not valid UTF-8") from error
    for line_number, line in enumerate(text.splitlines(), 1):
        assignment = CONFIG_ASSIGNMENT.fullmatch(line)
        if assignment:
            name, value = assignment.groups()
        else:
            disabled = CONFIG_DISABLED.fullmatch(line)
            if not disabled:
                continue
            name, value = disabled.group(1), "n"
        if name in values and values[name] != value:
            raise ArchiveComparisonError(f"conflicting config values for CONFIG_{name} at line {line_number}")
        values[name] = value
    return values


def compare_configs(config_a, config_b):
    symbols_a = parse_kernel_config(config_a)
    symbols_b = parse_kernel_config(config_b)
    common = set(symbols_a) & set(symbols_b)
    equal = sum(symbols_a[name] == symbols_b[name] for name in common)
    return {
        "symbol_count_a": len(symbols_a),
        "symbol_count_b": len(symbols_b),
        "common_symbol_count": len(common),
        "equal_value_count": equal,
        "different_value_count": len(common) - equal,
        "only_a_count": len(set(symbols_a) - set(symbols_b)),
        "only_b_count": len(set(symbols_b) - set(symbols_a)),
    }


def compare_archives(archive_a, prefix_a, archive_b, prefix_b, contains=None):
    files_a = archive_files(archive_a, prefix_a)
    files_b = archive_files(archive_b, prefix_b)
    if contains is not None:
        files_a = {path: file for path, file in files_a.items() if contains in path}
        files_b = {path: file for path, file in files_b.items() if contains in path}
    common = set(files_a) & set(files_b)
    identical = sorted(
        path for path in common
        if files_a[path].size == files_b[path].size and files_a[path].sha256 == files_b[path].sha256
    )
    different = len(common) - len(identical)
    return files_a, files_b, common, identical, different


def parse_arguments():
    parser = argparse.ArgumentParser(prog="compare_archives")
    parser.add_argument("--archive-a", required=True, type=Path)
    parser.add_argument("--prefix-a", required=True)
    parser.add_argument("--archive-b", required=True, type=Path)
    parser.add_argument("--prefix-b", required=True)
    parser.add_argument("--config-a", help="Relative config path under prefix-a")
    parser.add_argument("--config-b", help="Relative config path under prefix-b")
    parser.add_argument("--contains", help="Restrict comparison to relative paths containing this case-sensitive text")
    parser.add_argument("--list-identical", action="store_true")
    return parser.parse_args()


def main():
    args = parse_arguments()
    if (args.config_a is None) != (args.config_b is None):
        print("both --config-a and --config-b are required together", file=sys.stderr)
        return 2
    try:
        files_a, files_b, common, identical, different = compare_archives(
            args.archive_a,
            args.prefix_a,
            args.archive_b,
            args.prefix_b,
            args.contains,
        )
        report = {
            "prefix_a": normalize_prefix(args.prefix_a),
            "prefix_b": normalize_prefix(args.prefix_b),
            "path_filter": args.contains,
            "file_count_a": len(files_a),
            "file_count_b": len(files_b),
            "common_path_count": len(common),
            "identical_file_count": len(identical),
            "different_file_count": different,
            "only_a_count": len(set(files_a) - set(files_b)),
            "only_b_count": len(set(files_b) - set(files_a)),
        }
        if args.config_a is not None and args.config_b is not None:
            config_a = read_archive_file(args.archive_a, args.prefix_a, args.config_a)
            config_b = read_archive_file(args.archive_b, args.prefix_b, args.config_b)
            report["config_comparison"] = {
                "config_a": args.config_a,
                "config_b": args.config_b,
                **compare_configs(config_a, config_b),
            }
        if args.list_identical:
            report["identical_files"] = [
                {"path": path, "size": files_a[path].size, "sha256": files_a[path].sha256}
                for path in identical
            ]
        print(json.dumps(report, indent=2, sort_keys=True))
    except ArchiveComparisonError as error:
        print(f"archive comparison failed: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"archive comparison failed: {error.strerror or error.__class__.__name__}", file=sys.stderr)
        return 2
    except tarfile.TarError as error:
        print(f"archive comparison failed: {error.__class__.__name__}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
