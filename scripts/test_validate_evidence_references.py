import tempfile
import unittest
from pathlib import Path

from validate_evidence_references import validate_evidence_references


class EvidenceReferenceValidationTests(unittest.TestCase):
    def test_resolves_evidence_records_and_journal_entry_fallbacks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evidence").mkdir()
            (root / "journal").mkdir()
            (root / "evidence" / "baseline.md").write_text(
                "# Baseline evidence E001\n\nSee E007.\n",
                encoding="utf-8",
            )
            (root / "journal" / "notes.md").write_text(
                "# 2026-12-03: Entry 001: Baseline log\n\n"
                "# 2026-12-03: Entry 007: Source check\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("See E001 and E007.\n", encoding="utf-8")

            files, records, references, issues = validate_evidence_references(root)

            self.assertEqual(len(files), 3)
            self.assertEqual(records, 2)
            self.assertEqual(references, 2)
            self.assertEqual(issues, [])

    def test_reports_missing_ids_with_source_line(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("heading\nSee E099.\n", encoding="utf-8")

            _, _, _, issues = validate_evidence_references(root)

            self.assertEqual(issues, ["README.md:2: missing evidence record: E099"])

    def test_reports_duplicate_evidence_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "first.md").write_text("# E001: First record\n", encoding="utf-8")
            (evidence / "second.md").write_text("# E001: Second record\n", encoding="utf-8")

            _, _, _, issues = validate_evidence_references(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("duplicate evidence record E001", issues[0])

    def test_reports_duplicate_journal_fallback_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            journal = root / "journal"
            journal.mkdir()
            (journal / "notes.md").write_text(
                "# 2026-12-03: Entry 007: First\n"
                "# 2026-12-03: Entry 007: Second\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("See E007.\n", encoding="utf-8")

            _, _, _, issues = validate_evidence_references(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("duplicate evidence record E007", issues[0])

    def test_does_not_truncate_overlong_journal_entry_numbers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            journal = root / "journal"
            journal.mkdir()
            (journal / "notes.md").write_text(
                "# 2026-12-03: Entry 0012: Invalid\n"
                "# 2026-12-03: Entry 1000: Invalid\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text("See E001 and E100.\n", encoding="utf-8")

            _, _, _, issues = validate_evidence_references(root)

            self.assertEqual(issues, [
                "README.md:1: missing evidence record: E001",
                "README.md:1: missing evidence record: E100",
            ])

    def test_ignores_ids_inside_code_and_html_comments(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "record.md").write_text("# E001: Record\n", encoding="utf-8")
            (root / "README.md").write_text(
                "`E998`\n\n```text\nE997\n```\n\n<!-- E996 -->\n",
                encoding="utf-8",
            )

            _, _, references, issues = validate_evidence_references(root)

            self.assertEqual(references, 1)
            self.assertEqual(issues, [])

    def test_expands_evidence_id_ranges(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "first.md").write_text("# E001: First\n", encoding="utf-8")
            (evidence / "third.md").write_text("# E003: Third\n", encoding="utf-8")
            (root / "README.md").write_text("Coverage E001–E003.\n", encoding="utf-8")

            _, _, references, issues = validate_evidence_references(root)

            self.assertEqual(references, 3)
            self.assertEqual(issues, ["README.md:1: missing evidence record: E002"])

    def test_reports_descending_evidence_id_ranges(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "first.md").write_text("# E001: First\n", encoding="utf-8")
            (evidence / "third.md").write_text("# E003: Third\n", encoding="utf-8")
            (root / "README.md").write_text("Coverage E003-E001.\n", encoding="utf-8")

            _, _, _, issues = validate_evidence_references(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("descending evidence ID range", issues[0])

    def test_does_not_follow_markdown_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repository"
            root.mkdir()
            outside = Path(directory) / "outside.md"
            outside.write_text("E999\n", encoding="utf-8")
            (root / "README.md").symlink_to(outside)

            files, records, references, issues = validate_evidence_references(root)

            self.assertEqual(files, [])
            self.assertEqual(records, 0)
            self.assertEqual(references, 0)
            self.assertEqual(issues, [])


if __name__ == "__main__":
    unittest.main()
