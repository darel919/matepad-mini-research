import subprocess
import unittest

from collect_readonly import classify, markdown, parse_display, parse_input, parse_vintf, redact


class CollectorParsingTests(unittest.TestCase):
    def test_redacts_device_identifiers_from_selected_values(self):
        value = redact("serialno=ABC123 account_id=8675309 01:23:45:67:89:ab owner@example.com")

        self.assertNotIn("ABC123", value)
        self.assertNotIn("8675309", value)
        self.assertNotIn("01:23:45:67:89:ab", value)
        self.assertNotIn("owner@example.com", value)

    def test_display_modes_keep_unique_resolution_and_refresh_rate(self):
        output = """mSupportedModes=[{id=1, width=1600, height=2560, fps=60.000004}, {id=2, width=1600, height=2560, fps=90.0}, {id=3, width=1600, height=2560, fps=120.00001}]
otherModes=[{modeId=9, width=1600, height=2560, refreshRate=90.0}]
mActiveModeId=1
"""

        parsed = parse_display(output)

        self.assertEqual([mode["refresh_rate_hz"] for mode in parsed["modes"]], [60.000004, 90.0, 120.00001])
        self.assertTrue(all(mode["width"] == 1600 and mode["height"] == 2560 for mode in parsed["modes"]))
        self.assertEqual(parsed["active_mode_id"], 1)

    def test_input_inventory_keeps_kernel_event_names(self):
        output = """add device 1: /dev/input/event1
  name: "input_mt_wrapper"
  events:
    KEY (0001): BTN_TOUCH
add device 2: /dev/input/event2
  name: "huawei,ts_pen"
  events:
    KEY (0001): BTN_TOUCH
"""

        parsed = parse_input(output)

        self.assertEqual(parsed["parse_status"], "parsed")
        self.assertEqual(parsed["devices"], [
            {"event_node": "event1", "name": "input_mt_wrapper"},
            {"event_node": "event2", "name": "huawei,ts_pen"},
        ])

    def test_vintf_parser_preserves_hal_interface_and_instance(self):
        xml = """<manifest version="1.0" type="device">
  <hal format="hidl">
    <name>vendor.example.hardware.sample</name>
    <version>1.2</version>
    <interface>
      <name>ISample</name>
      <instance>default</instance>
    </interface>
  </hal>
</manifest>"""

        parsed = parse_vintf(xml)

        self.assertEqual(parsed["root_type"], "device")
        self.assertEqual(parsed["root_tag"], "manifest")
        self.assertEqual(parsed["interfaces"], [{
            "package": "vendor.example.hardware.sample",
            "version": "1.2",
            "format": "hidl",
            "optional": "false",
            "interface": "ISample",
            "instance_kind": "instance",
            "instance": "default",
        }])

    def test_vintf_parser_preserves_aidl_interface_and_root_metadata(self):
        xml = """<manifest xmlns="urn:android:vintf" version="1.0" type="device" target-level="4">
  <hal format="aidl">
    <name>android.hardware.example</name>
    <version>1</version>
    <interface>
      <name>IExample</name>
      <instance>default</instance>
    </interface>
  </hal>
</manifest>"""

        parsed = parse_vintf(xml)

        self.assertEqual(parsed["root_type"], "device")
        self.assertEqual(parsed["root_version"], "1.0")
        self.assertEqual(parsed["target_level"], "4")
        self.assertEqual(parsed["root_tag"], "manifest")
        self.assertEqual(parsed["root_level"], "4")
        self.assertEqual(parsed["interfaces"], [{
            "package": "android.hardware.example",
            "version": "1",
            "format": "aidl",
            "optional": "false",
            "interface": "IExample",
            "instance_kind": "instance",
            "instance": "default",
        }])

    def test_vintf_parser_reads_optional_from_hal_attribute(self):
        xml = """<compatibility-matrix version="1.0" type="device" level="4">
  <hal format="hidl" optional="true">
    <name>android.hardware.example</name>
    <version>1.0</version>
    <interface><name>IExample</name><instance>default</instance></interface>
  </hal>
  <hal format="hidl">
    <name>android.hardware.sample</name>
    <version>1.0</version>
    <interface><name>ISample</name><instance>default</instance></interface>
  </hal>
</compatibility-matrix>"""

        parsed = parse_vintf(xml)

        self.assertEqual(
            {item["package"]: item["optional"] for item in parsed["interfaces"]},
            {
                "android.hardware.example": "true",
                "android.hardware.sample": "false",
            },
        )

    def test_vintf_markdown_includes_matrix_level_and_regex_instance_kind(self):
        data = {
            "evidence": "E000",
            "capture_date": "2026-12-03",
            "status": "complete",
            "device": {},
            "properties": {},
            "display": {},
            "input": {},
            "vintf": [{
                "path": "/system/etc/vintf/compatibility_matrix.xml",
                "status": "parsed",
                "root_tag": "compatibility-matrix",
                "root_type": "framework",
                "root_version": "1.0",
                "target_level": "",
                "root_level": "6",
                "interfaces": [{
                    "package": "android.hardware.example",
                    "version": "1",
                    "format": "aidl",
                    "optional": "false",
                    "interface": "IExample",
                    "instance_kind": "regex-instance",
                    "instance": "default/.*",
                }],
            }],
        }

        output = markdown(data)

        self.assertIn("Root: `compatibility-matrix` type `framework` version `1.0`, level `6`", output)
        self.assertIn("`aidl` optional `false` `IExample` regex-instance `default/.*`", output)

    def test_vintf_markdown_keeps_untrusted_values_inside_inline_code(self):
        data = {
            "evidence": "E000",
            "capture_date": "2026-12-03",
            "status": "complete",
            "device": {},
            "properties": {},
            "display": {},
            "input": {},
            "vintf": [{
                "path": "/system/etc/vintf/manifest.xml",
                "status": "parsed",
                "root_tag": "manifest`|\n# injected",
                "root_type": "device",
                "root_version": "1.0",
                "target_level": "4",
                "root_level": "4",
                "interfaces": [{
                    "package": "android.hardware.example",
                    "version": "1",
                    "format": "aidl",
                    "optional": "false",
                    "interface": "IExample",
                    "instance_kind": "regex-instance",
                    "instance": "default`|\n# injected",
                }],
            }],
        }

        output = markdown(data)

        self.assertIn("Root: `manifest'| # injected`", output)
        self.assertIn("regex-instance `default'| # injected`", output)
        self.assertNotIn("\n# injected", output)

    def test_permission_denial_is_detected_even_with_zero_exit_code(self):
        result = subprocess.CompletedProcess(["adb"], 0, "Permission denied", "")

        self.assertEqual(classify(result), "permission_denied")


if __name__ == "__main__":
    unittest.main()
