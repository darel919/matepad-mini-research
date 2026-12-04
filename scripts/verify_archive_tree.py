import argparse
import hashlib
import json
import os
import posixpath
import stat
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path


class ArchiveTreeVerificationError(ValueError):
    pass


@dataclass(frozen=True)
class TreeEntry:
    kind: str
    size: int | None = None
    sha256: str | None = None
    target: str | None = None
    mode: int | None = None


def normalize_archive_path(name):
    if posixpath.isabs(name) or ".." in name.split("/"):
        raise ArchiveTreeVerificationError(f"unsafe archive path: {name!r}")
    normalized = posixpath.normpath(name)
    if normalized == ".." or normalized.startswith("../"):
        raise ArchiveTreeVerificationError(f"unsafe archive path: {name!r}")
    return normalized


def normalize_prefix(prefix):
    normalized = normalize_archive_path(prefix.rstrip("/"))
    if normalized in {"", "."}:
        raise ArchiveTreeVerificationError("archive prefix must name a directory")
    return normalized


def hash_stream(stream):
    digest = hashlib.sha256()
    size = 0
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
        size += len(block)
    return size, digest.hexdigest()


def archive_entries(archive_path, prefix):
    normalized_prefix = normalize_prefix(prefix)
    selected = {}
    seen = set()
    with tarfile.open(archive_path, "r:*") as archive:
        for member in archive:
            name = normalize_archive_path(member.name)
            if name != normalized_prefix and not name.startswith(normalized_prefix + "/"):
                continue
            if name == normalized_prefix:
                if not member.isdir():
                    raise ArchiveTreeVerificationError("archive prefix is not a directory")
                continue
            relative = name[len(normalized_prefix) + 1:]
            if not relative or relative in seen:
                raise ArchiveTreeVerificationError(f"duplicate normalized archive path: {relative!r}")
            seen.add(relative)
            mode = stat.S_IMODE(member.mode)
            if member.isfile():
                content = archive.extractfile(member)
                if content is None:
                    raise ArchiveTreeVerificationError(f"unable to read archive member: {relative!r}")
                size, digest = hash_stream(content)
                if size != member.size:
                    raise ArchiveTreeVerificationError(f"archive member size mismatch: {relative!r}")
                selected[relative] = TreeEntry("file", size, digest, mode=mode)
            elif member.isdir():
                selected[relative] = TreeEntry("directory", mode=mode)
            elif member.issym():
                selected[relative] = TreeEntry("symlink", target=member.linkname)
            else:
                raise ArchiveTreeVerificationError(f"unsupported archive member type: {relative!r}")
    complete = dict(selected)
    for relative in selected:
        parent = posixpath.dirname(relative)
        while parent and parent != ".":
            existing = complete.get(parent)
            if existing is not None and existing.kind != "directory":
                raise ArchiveTreeVerificationError(f"archive path is nested under a non-directory: {parent!r}")
            complete.setdefault(parent, TreeEntry("directory"))
            parent = posixpath.dirname(parent)
    return complete


def local_entries(tree_path):
    root = Path(tree_path)
    try:
        root_stat = root.lstat()
    except OSError as error:
        raise ArchiveTreeVerificationError(f"unable to inspect tree root: {error.strerror or error.__class__.__name__}") from error
    if not stat.S_ISDIR(root_stat.st_mode):
        raise ArchiveTreeVerificationError("tree root must be a real directory")
    entries = {}

    def scan(directory, parent_relative):
        try:
            children = list(os.scandir(directory))
        except OSError as error:
            raise ArchiveTreeVerificationError(f"unable to inspect tree directory: {error.strerror or error.__class__.__name__}") from error
        for child in children:
            relative = posixpath.join(parent_relative, child.name) if parent_relative else child.name
            try:
                metadata = child.stat(follow_symlinks=False)
            except OSError as error:
                raise ArchiveTreeVerificationError(f"unable to inspect tree entry: {error.strerror or error.__class__.__name__}") from error
            mode = stat.S_IMODE(metadata.st_mode)
            if stat.S_ISLNK(metadata.st_mode):
                try:
                    target = os.readlink(child.path)
                except OSError as error:
                    raise ArchiveTreeVerificationError(f"unable to read tree symlink: {error.strerror or error.__class__.__name__}") from error
                entries[relative] = TreeEntry("symlink", target=target)
            elif stat.S_ISDIR(metadata.st_mode):
                entries[relative] = TreeEntry("directory", mode=mode)
                scan(child.path, relative)
            elif stat.S_ISREG(metadata.st_mode):
                flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
                try:
                    descriptor = os.open(child.path, flags)
                    with os.fdopen(descriptor, "rb") as content:
                        opened = os.fstat(content.fileno())
                        if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (metadata.st_dev, metadata.st_ino):
                            raise ArchiveTreeVerificationError(f"tree entry changed while being read: {relative!r}")
                        size, digest = hash_stream(content)
                except OSError as error:
                    raise ArchiveTreeVerificationError(f"unable to read tree file: {error.strerror or error.__class__.__name__}") from error
                entries[relative] = TreeEntry("file", size, digest, mode=mode)
            else:
                raise ArchiveTreeVerificationError(f"unsupported tree entry type: {relative!r}")

    scan(root, "")
    return entries


def casefold_collision_groups(entries):
    paths_by_folded_name = {}
    for path in entries:
        paths_by_folded_name.setdefault(path.casefold(), set()).add(path)
    return [sorted(paths) for paths in paths_by_folded_name.values() if len(paths) > 1]


def verify_archive_tree(archive_path, prefix, tree_path, list_mismatches=False):
    expected = archive_entries(archive_path, prefix)
    actual = local_entries(tree_path)
    archive_paths = set(expected)
    tree_paths = set(actual)
    common = archive_paths & tree_paths
    results = {
        "archive_prefix": normalize_prefix(prefix),
        "archive_entry_count": len(expected),
        "tree_entry_count": len(actual),
        "archive_file_count": sum(entry.kind == "file" for entry in expected.values()),
        "archive_directory_count": sum(entry.kind == "directory" for entry in expected.values()),
        "archive_symlink_count": sum(entry.kind == "symlink" for entry in expected.values()),
        "casefold_collision_group_count": len(casefold_collision_groups(expected)),
        "missing_path_count": len(archive_paths - tree_paths),
        "extra_path_count": len(tree_paths - archive_paths),
        "type_mismatch_count": 0,
        "size_mismatch_count": 0,
        "hash_mismatch_count": 0,
        "mode_mismatch_count": 0,
        "symlink_target_mismatch_count": 0,
        "verified_file_count": 0,
        "verified_directory_count": 0,
        "verified_symlink_count": 0,
    }
    mismatch_paths = {
        "missing_paths": sorted(archive_paths - tree_paths),
        "extra_paths": sorted(tree_paths - archive_paths),
        "type_mismatches": [],
        "size_mismatches": [],
        "hash_mismatches": [],
        "mode_mismatches": [],
        "symlink_target_mismatches": [],
    }
    for path in sorted(common):
        source = expected[path]
        extracted = actual[path]
        if source.kind != extracted.kind:
            results["type_mismatch_count"] += 1
            mismatch_paths["type_mismatches"].append(path)
            continue
        if source.kind == "file":
            if source.size != extracted.size:
                results["size_mismatch_count"] += 1
                mismatch_paths["size_mismatches"].append(path)
            elif source.sha256 != extracted.sha256:
                results["hash_mismatch_count"] += 1
                mismatch_paths["hash_mismatches"].append(path)
            else:
                results["verified_file_count"] += 1
        elif source.kind == "directory":
            results["verified_directory_count"] += 1
        else:
            if source.target != extracted.target:
                results["symlink_target_mismatch_count"] += 1
                mismatch_paths["symlink_target_mismatches"].append(path)
            else:
                results["verified_symlink_count"] += 1
        if source.kind != "symlink" and source.mode is not None and source.mode != extracted.mode:
            results["mode_mismatch_count"] += 1
            mismatch_paths["mode_mismatches"].append(path)
    mismatch_count = sum(
        results[key]
        for key in (
            "missing_path_count",
            "extra_path_count",
            "type_mismatch_count",
            "size_mismatch_count",
            "hash_mismatch_count",
            "mode_mismatch_count",
            "symlink_target_mismatch_count",
        )
    )
    results["mismatch_count"] = mismatch_count
    results["matches"] = mismatch_count == 0
    if list_mismatches:
        results["mismatches"] = mismatch_paths
    return results


def parse_arguments():
    parser = argparse.ArgumentParser(prog="verify_archive_tree")
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--tree", required=True, type=Path)
    parser.add_argument("--list-mismatches", action="store_true")
    return parser.parse_args()


def main():
    args = parse_arguments()
    try:
        report = verify_archive_tree(args.archive, args.prefix, args.tree, args.list_mismatches)
        print(json.dumps(report, indent=2, sort_keys=True))
    except ArchiveTreeVerificationError as error:
        print(f"archive/tree verification failed: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"archive/tree verification failed: {error.strerror or error.__class__.__name__}", file=sys.stderr)
        return 2
    except tarfile.TarError as error:
        print(f"archive/tree verification failed: {error.__class__.__name__}", file=sys.stderr)
        return 2
    return 0 if report["matches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
