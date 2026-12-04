import unittest
import xml.etree.ElementTree as ET

from fixtures import EXPECTED_CASES, fixture_documents


class FixtureDefinitionTests(unittest.TestCase):
    def test_negative_cases_require_specific_checker_outcomes(self):
        self.assertEqual(EXPECTED_CASES["optional_hal_absent"], "compatible")
        self.assertEqual(EXPECTED_CASES["missing_required_instance"], "incompatible")
        self.assertEqual(EXPECTED_CASES["version_mismatch"], "incompatible")
        self.assertEqual(
            EXPECTED_CASES["malformed_manifest"],
            {"checker_result": "checker_error", "exit_code": 70},
        )

    def test_valid_fixture_documents_parse_and_malformed_manifest_does_not(self):
        for case in ("optional_hal_absent", "missing_required_instance", "version_mismatch"):
            for document in fixture_documents(case).values():
                ET.fromstring(document)

        with self.assertRaises(ET.ParseError):
            ET.fromstring(fixture_documents("malformed_manifest")["vendor/etc/vintf/manifest.xml"])

    def test_required_fixtures_differ_only_in_hal_requirement_or_provider(self):
        missing = fixture_documents("missing_required_instance")
        mismatch = fixture_documents("version_mismatch")
        optional = fixture_documents("optional_hal_absent")

        self.assertIn('optional="false"', missing["system/etc/vintf/compatibility_matrix.4.xml"])
        self.assertIn("<version>1</version>", missing["system/etc/vintf/compatibility_matrix.4.xml"])
        self.assertIn("<instance>other</instance>", missing["vendor/etc/vintf/manifest.xml"])
        self.assertIn("<version>2</version>", mismatch["system/etc/vintf/compatibility_matrix.4.xml"])
        self.assertIn("<version>1</version>", mismatch["vendor/etc/vintf/manifest.xml"])
        self.assertIn('optional="true"', optional["system/etc/vintf/compatibility_matrix.4.xml"])
        self.assertNotIn("android.hardware.example", optional["vendor/etc/vintf/manifest.xml"])


if __name__ == "__main__":
    unittest.main()
