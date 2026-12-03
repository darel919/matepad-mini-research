import io
import tarfile
import tempfile
import unittest
from pathlib import Path

from compare_archives import ArchiveComparisonError, archive_files, compare_archives, compare_configs


def write_archive(path, members):
    with tarfile.open(path, "w") as archive:
        for name, content in members:
            if isinstance(content, bytes):
                entry = tarfile.TarInfo(name)
                entry.size = len(content)
                archive.addfile(entry, io.BytesIO(content))
            else:
                archive.addfile(content)


class ArchiveComparisonTests(unittest.TestCase):
    def test_comparison_hashes_common_files_and_keeps_case_sensitive_names(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_a = Path(directory) / "a.tar"
            archive_b = Path(directory) / "b.tar"
            write_archive(archive_a, [
                ("source/shared.txt", b"shared"),
                ("source/change.txt", b"old"),
                ("source/Case.txt", b"case"),
                ("source/left.txt", b"left"),
            ])
            write_archive(archive_b, [
                ("kernel/shared.txt", b"shared"),
                ("kernel/change.txt", b"new"),
                ("kernel/case.txt", b"case"),
                ("kernel/right.txt", b"right"),
            ])

            files_a, files_b, common, identical, different = compare_archives(
                archive_a,
                "source/",
                archive_b,
                "kernel/",
            )

            self.assertEqual((len(files_a), len(files_b)), (4, 4))
            self.assertEqual(common, {"shared.txt", "change.txt"})
            self.assertEqual(identical, ["shared.txt"])
            self.assertEqual(different, 1)

            filtered_a, filtered_b, filtered_common, filtered_identical, filtered_different = compare_archives(
                archive_a,
                "source/",
                archive_b,
                "kernel/",
                contains="Case",
            )

            self.assertEqual(set(filtered_a), {"Case.txt"})
            self.assertEqual(filtered_b, {})
            self.assertEqual(filtered_common, set())
            self.assertEqual(filtered_identical, [])
            self.assertEqual(filtered_different, 0)

    def test_symlinks_are_not_treated_as_regular_source_files(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "source.tar"
            link = tarfile.TarInfo("source/link")
            link.type = tarfile.SYMTYPE
            link.linkname = "target"
            write_archive(archive_path, [("source/file.txt", b"data"), ("source/link", link)])

            files = archive_files(archive_path, "source/")

            self.assertEqual(set(files), {"file.txt"})

    def test_parent_traversal_is_rejected_even_outside_selected_prefix(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "unsafe.tar"
            write_archive(archive_path, [("../outside.txt", b"data")])

            with self.assertRaises(ArchiveComparisonError):
                archive_files(archive_path, "source/")

    def test_duplicate_normalized_paths_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "duplicate.tar"
            write_archive(archive_path, [
                ("source/file.txt", b"first"),
                ("source/./file.txt", b"second"),
            ])

            with self.assertRaises(ArchiveComparisonError):
                archive_files(archive_path, "source/")

    def test_regular_file_and_symlink_collision_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "collision.tar"
            link = tarfile.TarInfo("source/file.txt")
            link.type = tarfile.SYMTYPE
            link.linkname = "other.txt"
            write_archive(archive_path, [("source/file.txt", link), ("source/file.txt", b"data")])

            with self.assertRaises(ArchiveComparisonError):
                archive_files(archive_path, "source/")

    def test_config_comparison_counts_equal_different_and_unique_symbols(self):
        config_a = b"CONFIG_ALPHA=y\nCONFIG_BETA=1\n# CONFIG_GAMMA is not set\n"
        config_b = b"CONFIG_ALPHA=y\nCONFIG_BETA=2\nCONFIG_DELTA=m\n"

        report = compare_configs(config_a, config_b)

        self.assertEqual(report, {
            "symbol_count_a": 3,
            "symbol_count_b": 3,
            "common_symbol_count": 2,
            "equal_value_count": 1,
            "different_value_count": 1,
            "only_a_count": 1,
            "only_b_count": 1,
        })

    def test_conflicting_duplicate_config_values_are_rejected(self):
        config = b"CONFIG_ALPHA=y\nCONFIG_ALPHA=n\n"

        with self.assertRaises(ArchiveComparisonError):
            compare_configs(config, b"CONFIG_ALPHA=y\n")


if __name__ == "__main__":
    unittest.main()
