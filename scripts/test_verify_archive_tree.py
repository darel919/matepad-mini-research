import io
import os
import tarfile
import tempfile
import unittest
from pathlib import Path

from verify_archive_tree import ArchiveTreeVerificationError, verify_archive_tree


def write_archive(path, members):
    with tarfile.open(path, "w") as archive:
        for member in members:
            if isinstance(member, tuple):
                name, content, mode = member
                entry = tarfile.TarInfo(name)
                entry.mode = mode
                entry.size = len(content)
                archive.addfile(entry, io.BytesIO(content))
            else:
                archive.addfile(member)


class ArchiveTreeVerificationTests(unittest.TestCase):
    def test_matching_tree_verifies_contents_modes_and_case_collisions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "source.tar"
            tree = root / "tree"
            tree.mkdir()
            (tree / "Dir").mkdir()
            (tree / "Dir" / "Lib.c").write_bytes(b"upper")
            (tree / "Dir" / "Lib.c").chmod(0o644)
            (tree / "Dir" / "other.c").write_bytes(b"other")
            (tree / "Dir" / "other.c").chmod(0o644)
            directory_entry = tarfile.TarInfo("source/Dir/")
            directory_entry.type = tarfile.DIRTYPE
            directory_entry.mode = 0o755
            write_archive(archive_path, [
                directory_entry,
                ("source/Dir/Lib.c", b"upper", 0o644),
                ("source/Dir/other.c", b"other", 0o644),
            ])

            result = verify_archive_tree(archive_path, "source/", tree)

            self.assertTrue(result["matches"])
            self.assertEqual(result["verified_file_count"], 2)
            self.assertEqual(result["verified_directory_count"], 1)
            self.assertEqual(result["casefold_collision_group_count"], 0)

    def test_reports_archive_casefold_collisions_without_collapsing_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "source.tar"
            tree = root / "tree"
            (tree / "Dir").mkdir(parents=True)
            write_archive(archive_path, [
                ("source/Dir/Lib.c", b"upper", 0o644),
                ("source/Dir/lib.c", b"lower", 0o644),
            ])

            result = verify_archive_tree(archive_path, "source", tree)

            self.assertEqual(result["casefold_collision_group_count"], 1)
            self.assertEqual(result["missing_path_count"], 2)

    def test_reports_missing_extra_content_and_mode_mismatches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "source.tar"
            tree = root / "tree"
            tree.mkdir()
            (tree / "changed.txt").write_bytes(b"new")
            (tree / "extra.txt").write_bytes(b"extra")
            os.chmod(tree / "changed.txt", 0o600)
            write_archive(archive_path, [
                ("source/changed.txt", b"old", 0o644),
                ("source/missing.txt", b"missing", 0o644),
            ])

            result = verify_archive_tree(archive_path, "source", tree, list_mismatches=True)

            self.assertFalse(result["matches"])
            self.assertEqual(result["missing_path_count"], 1)
            self.assertEqual(result["extra_path_count"], 1)
            self.assertEqual(result["hash_mismatch_count"], 1)
            self.assertEqual(result["mode_mismatch_count"], 1)
            self.assertEqual(result["mismatches"]["missing_paths"], ["missing.txt"])

    def test_rejects_duplicate_normalized_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "duplicate.tar"
            write_archive(archive_path, [
                ("source/file.txt", b"first", 0o644),
                ("source/./file.txt", b"second", 0o644),
            ])

            with self.assertRaises(ArchiveTreeVerificationError):
                verify_archive_tree(archive_path, "source", root / "tree")

    def test_rejects_parent_traversal_even_outside_selected_prefix(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "unsafe.tar"
            write_archive(archive_path, [("../outside.txt", b"data", 0o644)])

            with self.assertRaises(ArchiveTreeVerificationError):
                verify_archive_tree(archive_path, "source", root / "tree")

    def test_rejects_unsupported_archive_member_types(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_path = root / "link.tar"
            link = tarfile.TarInfo("source/link")
            link.type = tarfile.SYMTYPE
            link.linkname = "target"
            write_archive(archive_path, [link])

            with self.assertRaises(ArchiveTreeVerificationError):
                verify_archive_tree(archive_path, "source", root / "tree")


if __name__ == "__main__":
    unittest.main()
