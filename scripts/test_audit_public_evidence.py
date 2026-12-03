import tempfile
import unittest
from pathlib import Path

from audit_public_evidence import audit_public_evidence


class PublicEvidenceAuditTests(unittest.TestCase):
    def test_reports_sensitive_categories_without_echoing_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evidence").mkdir()
            (root / "evidence" / "report.md").write_text(
                "serialno=SERIAL-TEST-001 alice@private.test 01:23:45:67:89:ab "
                "/Users/alice/private.txt ssid=SampleNetwork 192.168.4.12 "
                "ghp_abcdefghijklmnopqrstuvwxyz1234567890\n",
                encoding="utf-8",
            )

            file_count, findings = audit_public_evidence(root)
            output = repr(findings)
            categories = {finding[2] for finding in findings}

            self.assertEqual(file_count, 1)
            self.assertTrue({
                "personal_identifier_field",
                "email_address",
                "mac_address",
                "personal_path",
                "private_network_address",
                "credential_or_token",
            }.issubset(categories))
            self.assertNotIn("SERIAL-TEST-001", output)
            self.assertNotIn("alice@private.test", output)
            self.assertNotIn("01:23:45:67:89:ab", output)
            self.assertNotIn("ghp_abcdefghijklmnopqrstuvwxyz1234567890", output)
            self.assertNotIn("report.md", output)

    def test_ignores_documentation_addresses_and_redacted_placeholders(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "serialno=[redacted-serial] password=[redacted] owner@example.com 127.0.0.1 192.0.2.10\n",
                encoding="utf-8",
            )

            _, findings = audit_public_evidence(root)

            self.assertEqual(findings, [])

    def test_ignores_versioned_package_names_that_contain_at_signs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "android.hidl.allocator@1.0-service and ConfigStore@1.1.so\n",
                encoding="utf-8",
            )

            _, findings = audit_public_evidence(root)

            self.assertEqual(findings, [])

    def test_reports_private_artifacts_and_skips_private_directory_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            private = evidence / "private" / "account-76543210"
            private.mkdir(parents=True)
            (private / "capture.md").write_text("serialno=PRIVATE-DEVICE-001\n", encoding="utf-8")
            (evidence / "capture-SERIAL-TEST-001.log").write_text("private log contents", encoding="utf-8")

            _, findings = audit_public_evidence(root)
            rendered = repr(findings)

            self.assertTrue(any(finding[2] == "private_artifact_directory" for finding in findings))
            self.assertTrue(any(finding[2] == "private_artifact_file" for finding in findings))
            self.assertNotIn("PRIVATE-DEVICE-001", rendered)
            self.assertNotIn("account-76543210", rendered)
            self.assertNotIn("SERIAL-TEST-001", rendered)
            self.assertNotIn("capture.log", rendered)
            self.assertNotIn("private log contents", rendered)

    def test_scans_tsv_files_as_public_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "inventory.tsv").write_text("label\tvalue\naccount_id\t76543210\n", encoding="utf-8")

            file_count, findings = audit_public_evidence(root)

            self.assertEqual(file_count, 1)
            self.assertTrue(any(finding[2] == "personal_identifier_field" for finding in findings))

    def test_scans_txt_evidence_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "properties.txt").write_text("bssid\t01:23:45:67:89:ab\n", encoding="utf-8")

            file_count, findings = audit_public_evidence(root)

            self.assertEqual(file_count, 1)
            self.assertTrue(any(finding[2] == "mac_address" for finding in findings))

    def test_detects_quoted_json_and_xml_style_fields_in_markdown(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                '{"serial":"SERIAL-TEST-002","access_token":"synthetic-token-value-12345"}\n'
                '<device imei="IMEI-TEST-002" password="synthetic-password-value-12345"/>\n',
                encoding="utf-8",
            )

            _, findings = audit_public_evidence(root)
            categories = {finding[2] for finding in findings}

            self.assertIn("personal_identifier_field", categories)
            self.assertIn("credential_or_token", categories)
            self.assertNotIn("SERIAL-TEST-002", repr(findings))

    def test_detects_short_password_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("password=short123\n", encoding="utf-8")

            _, findings = audit_public_evidence(root)

            self.assertTrue(any(finding[2] == "credential_or_token" for finding in findings))

    def test_does_not_follow_public_directory_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repository"
            external = Path(directory) / "external"
            root.mkdir()
            external.mkdir()
            (external / "report.md").write_text("owner@private.test\n", encoding="utf-8")
            try:
                (root / "docs").symlink_to(external, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"directory symlinks are unavailable: {error.__class__.__name__}")

            _, findings = audit_public_evidence(root)

            self.assertTrue(any(finding[2] == "symlink_in_public_evidence" for finding in findings))
            self.assertFalse(any(finding[2] == "email_address" for finding in findings))


if __name__ == "__main__":
    unittest.main()
