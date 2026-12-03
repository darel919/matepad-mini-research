import tempfile
import unittest
from pathlib import Path

from validate_evidence_links import validate_markdown_links


class EvidenceLinkValidationTests(unittest.TestCase):
    def test_resolves_relative_links_and_ignores_external_and_fragment_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "evidence").mkdir()
            (root / "evidence" / "E001.md").write_text("evidence", encoding="utf-8")
            source = root / "docs" / "report.md"
            source.write_text(
                "[evidence](../evidence/E001.md#finding) [web](https://example.test/page) [section](#local)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(issues, [])

    def test_reports_missing_links_with_the_source_line(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            source.write_text("intro\n[missing](evidence/absent.md)\n", encoding="utf-8")

            _, issues = validate_markdown_links(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("README.md:2", issues[0])
            self.assertIn("missing local path", issues[0])

    def test_rejects_case_mismatches_and_paths_outside_the_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evidence").mkdir()
            (root / "evidence" / "E001.md").write_text("evidence", encoding="utf-8")
            source = root / "README.md"
            source.write_text(
                "[case](evidence/e001.md) [outside](../outside.md) [absolute](/private/file.md)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(len(issues), 3)
            self.assertTrue(any("missing local path" in issue for issue in issues))
            self.assertTrue(any("path escapes repository root" in issue for issue in issues))
            self.assertTrue(any("absolute local path" in issue for issue in issues))

    def test_ignores_links_inside_fenced_and_inline_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            source.write_text(
                "`[inline](missing.md)`\n\n"
                "`multi-line\n[inline](missing.md)\ncode`\n\n"
                "    [indented](missing.md)\n\n"
                "> ```md\n> [quoted fence](missing.md)\n> ```\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(issues, [])

    def test_ignores_list_item_fences_and_checks_links_after_the_closing_fence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            source.write_text(
                "- ```md\n"
                "  [fenced](missing.md)\n"
                "  ```\n\n"
                "[outside](missing-after-fence.md)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("README.md:5", issues[0])
            self.assertIn("missing-after-fence.md", issues[0])

    def test_resolves_angle_bracket_destinations_with_spaces(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evidence").mkdir()
            (root / "evidence" / "source notes.md").write_text("notes", encoding="utf-8")
            source = root / "README.md"
            source.write_text("[notes](<evidence/source notes.md>)\n", encoding="utf-8")

            _, issues = validate_markdown_links(root)

            self.assertEqual(issues, [])

    def test_resolves_parentheses_and_multiline_destinations(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs" / "guide(2).md").write_text("guide", encoding="utf-8")
            (root / "docs" / "source notes.md").write_text("notes", encoding="utf-8")
            source = root / "README.md"
            source.write_text(
                "[parentheses](docs/guide(2).md)\n"
                "[multiline](\n  <docs/source notes.md>\n  \"source note\"\n)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(issues, [])

    def test_resolves_backslash_escaped_destination_punctuation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs" / "guide(2).md").write_text("guide", encoding="utf-8")
            source = root / "README.md"
            source.write_text("[guide](docs/guide\\(2\\).md)\n", encoding="utf-8")

            _, issues = validate_markdown_links(root)

            self.assertEqual(issues, [])

    def test_unescapes_destinations_before_url_and_absolute_path_classification(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            source.write_text(
                "[web](https\\://example.test/page) [windows](C\\:/foo)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("absolute local path", issues[0])

    def test_reports_indented_paragraph_continuations_but_ignores_code_blocks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            source.write_text(
                "paragraph\n"
                "    [missing](missing.md)\n\n"
                "    [code](also-missing.md)\n",
                encoding="utf-8",
            )

            _, issues = validate_markdown_links(root)

            self.assertEqual(len(issues), 1)
            self.assertIn("README.md:2", issues[0])

    def test_scans_root_level_markdown_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text("[missing](not-here.md)\n", encoding="utf-8")
            (root / "CONTRIBUTING.md").write_text("contribution guide\n", encoding="utf-8")

            files, issues = validate_markdown_links(root)

            self.assertEqual(len(files), 2)
            self.assertEqual(len(issues), 1)
            self.assertIn("AGENTS.md:1", issues[0])


if __name__ == "__main__":
    unittest.main()
