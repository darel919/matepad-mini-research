import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from compare_vintf import VintfInputError, compare_summaries, load_vintf


def manifest(entries, target_level="4", root="manifest"):
    level_attribute = "target-level" if root == "manifest" else "level"
    return f"""<{root} xmlns="urn:android:vintf" version="1.0" type="device" {level_attribute}="{target_level}">
{entries}
</{root}>"""


def hal(package, version, interface, instance, hal_format="aidl", instance_tag="instance", optional=None):
    optional_attribute = f' optional="{optional}"' if optional is not None else ""
    return f"""  <hal format="{hal_format}"{optional_attribute}>
    <name>{package}</name>
    <version>{version}</version>
    <interface><name>{interface}</name><{instance_tag}>{instance}</{instance_tag}></interface>
  </hal>"""


class VintfComparisonTests(unittest.TestCase):
    def write_xml(self, directory, name, content):
        path = Path(directory) / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_inventory_comparison_is_order_independent(self):
        one = hal("android.hardware.example", "1", "IExample", "default")
        two = hal("android.hardware.sample", "2", "ISample", "primary")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(one + "\n" + two)))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(two + "\n" + one)))

        result = compare_summaries(left, right)

        self.assertTrue(result["interfaces"]["tuple_set_equal"])
        self.assertEqual(result["interfaces"]["shared_count"], 2)
        self.assertEqual(result["interfaces"]["left_only"], [])
        self.assertEqual(result["interfaces"]["right_only"], [])

    def test_added_and_removed_hal_instances_are_reported_by_side(self):
        retained = hal("android.hardware.example", "1", "IExample", "default")
        removed = hal("android.hardware.legacy", "1", "ILegacy", "default")
        added = hal("android.hardware.new", "2", "INew", "primary")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(retained + "\n" + removed)))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(retained + "\n" + added)))

        result = compare_summaries(left, right)

        self.assertFalse(result["interfaces"]["tuple_set_equal"])
        self.assertEqual([item["package"] for item in result["interfaces"]["left_only"]], ["android.hardware.legacy"])
        self.assertEqual([item["package"] for item in result["interfaces"]["right_only"]], ["android.hardware.new"])
        self.assertEqual(result["interfaces"]["shared_count"], 1)

    def test_hal_format_is_part_of_the_normalized_tuple(self):
        hidl = hal("android.hardware.example", "1", "IExample", "default", "hidl")
        aidl = hal("android.hardware.example", "1", "IExample", "default", "aidl")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(hidl)))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(aidl)))

        result = compare_summaries(left, right)

        self.assertFalse(result["interfaces"]["tuple_set_equal"])
        self.assertEqual(result["interfaces"]["left_only"][0]["format"], "hidl")
        self.assertEqual(result["interfaces"]["right_only"][0]["format"], "aidl")

    def test_hal_optional_attribute_is_part_of_the_normalized_tuple(self):
        optional = hal("android.hardware.example", "1", "IExample", "default", optional="true")
        mandatory = hal("android.hardware.example", "1", "IExample", "default", optional="false")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(optional)))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(mandatory)))

        result = compare_summaries(left, right)

        self.assertFalse(result["interfaces"]["tuple_set_equal"])
        self.assertEqual(result["interfaces"]["left_only"][0]["optional"], "true")
        self.assertEqual(result["interfaces"]["right_only"][0]["optional"], "false")

    def test_repeated_identical_declarations_are_collapsed_in_the_shared_parser(self):
        entry = hal("android.hardware.example", "1", "IExample", "default")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(entry + "\n" + entry)))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(entry)))

        result = compare_summaries(left, right)

        self.assertTrue(result["interfaces"]["tuple_set_equal"])
        self.assertEqual(result["left"]["interface_count"], 1)

    def test_compatibility_matrix_root_is_accepted_as_inventory_input(self):
        entry = hal("android.hardware.example", "1", "IExample", "default")
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_xml(directory, "matrix.xml", manifest(entry, root="compatibility-matrix"))
            parsed = load_vintf(path)

        self.assertEqual(parsed["root_tag"], "compatibility-matrix")
        self.assertEqual(parsed["root_type"], "device")
        self.assertEqual(parsed["root_level"], "4")
        self.assertEqual(parsed["interfaces"][0]["package"], "android.hardware.example")

    def test_matrix_levels_and_regex_instances_are_compared(self):
        regex_hal = hal(
            "android.hardware.example", "1", "IExample", "default/.*", instance_tag="regex-instance"
        )
        exact_hal = hal("android.hardware.example", "1", "IExample", "default")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(
                self.write_xml(directory, "left.xml", manifest(regex_hal, "4", "compatibility-matrix"))
            )
            right = load_vintf(
                self.write_xml(directory, "right.xml", manifest(exact_hal, "5", "compatibility-matrix"))
            )

        result = compare_summaries(left, right)

        self.assertEqual(result["root_metadata_differences"], [{"field": "root_level", "left": "4", "right": "5"}])
        self.assertFalse(result["interfaces"]["tuple_set_equal"])
        self.assertEqual(result["interfaces"]["left_only"][0]["instance_kind"], "regex-instance")
        self.assertEqual(result["interfaces"]["right_only"][0]["instance_kind"], "instance")

    def test_root_metadata_changes_are_reported_without_compatibility_claim(self):
        entry = hal("android.hardware.example", "1", "IExample", "default")
        with tempfile.TemporaryDirectory() as directory:
            left = load_vintf(self.write_xml(directory, "left.xml", manifest(entry, "4")))
            right = load_vintf(self.write_xml(directory, "right.xml", manifest(entry, "5")))

        result = compare_summaries(left, right)

        self.assertEqual(result["root_metadata_differences"], [{"field": "root_level", "left": "4", "right": "5"}])
        self.assertIn("does not evaluate libvintf compatibility", result["comparison_scope"])
        self.assertIn("repeated identical tuples collapse", result["comparison_scope"])
        self.assertIn("including optionality", result["comparison_scope"])

    def test_invalid_xml_and_non_manifest_roots_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            invalid = self.write_xml(directory, "invalid.xml", "<manifest>")
            wrong_root = self.write_xml(directory, "wrong.xml", "<not-a-manifest />")

            with self.assertRaisesRegex(VintfInputError, "invalid_xml"):
                load_vintf(invalid)
            with self.assertRaisesRegex(VintfInputError, "root_is_not_vintf_document"):
                load_vintf(wrong_root)

    def test_oversized_input_is_rejected_before_xml_parsing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.xml"
            with path.open("wb") as output:
                output.truncate(16 * 1024 * 1024 + 1)

            with self.assertRaisesRegex(VintfInputError, "input_too_large"):
                load_vintf(path)

    def test_cli_emits_json_without_input_paths(self):
        entry = hal("android.hardware.example", "1", "IExample", "default")
        with tempfile.TemporaryDirectory() as directory:
            left = self.write_xml(directory, "left.xml", manifest(entry))
            right = self.write_xml(directory, "right.xml", manifest(""))
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("compare_vintf.py")), str(left), str(right)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0)
        self.assertTrue(json.loads(result.stdout)["interfaces"]["left_only"])
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)


if __name__ == "__main__":
    unittest.main()
