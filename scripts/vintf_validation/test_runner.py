import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from runner import BundleError, build_command, validate_manifest


class RunnerValidationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        checker = self.root / "tools" / "checkvintf"
        checker.parent.mkdir()
        checker.write_bytes(b"synthetic-checker")
        checker.chmod(0o755)
        checker_content = checker.read_bytes()
        self.manifest = {
            "schema_version": 1,
            "checker": {
                "path": "tools/checkvintf",
                "bytes": len(checker_content),
                "sha256": hashlib.sha256(checker_content).hexdigest(),
            },
            "container": {
                "platform": "linux/amd64",
                "image_id": "sha256:" + "a" * 64,
            },
            "properties": {
                "ro.product.first_api_level": "31",
                "ro.boot.product.hardware.sku": "MLR-W09",
                "ro.boot.product.vendor.sku": "",
            },
            "partitions": {},
            "kernel": {},
        }
        for name in ("system", "system_ext", "vendor", "odm"):
            relative = f"partitions/{name}"
            directory = self.root / relative
            file = directory / "etc" / "vintf" / "manifest.xml"
            content = f"<{name}/ >".encode()
            file.parent.mkdir(parents=True)
            file.write_bytes(content)
            self.manifest["partitions"][name] = {
                "status": "present",
                "path": relative,
                "files": [{
                    "path": "etc/vintf/manifest.xml",
                    "bytes": len(content),
                    "sha256": hashlib.sha256(content).hexdigest(),
                }],
            }
        self.manifest["partitions"]["product"] = {"status": "not_present", "path": None, "files": []}
        (self.root / "empty-product").mkdir()
        self.manifest["kernel"] = {}
        for name in ("live", "candidate"):
            relative = f"kernel/{name}.config"
            path = self.root / relative
            content = b"CONFIG_TEST=y\n"
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
            self.manifest["kernel"][name] = {
                "version": "5.10.43",
                "path": relative,
                "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
        self.manifest_path = self.root / "manifest.json"
        self.write_manifest()

    def tearDown(self):
        self.temporary.cleanup()

    def write_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_manifest_verifies_declared_partition_files(self):
        root, _, count = validate_manifest(self.manifest_path)

        self.assertEqual(root, self.root)
        self.assertEqual(count, 4)

    def test_changed_input_hash_is_rejected(self):
        (self.root / "partitions/vendor/etc/vintf/manifest.xml").write_text("changed")

        with self.assertRaisesRegex(BundleError, "bundle_input_hash_mismatch"):
            validate_manifest(self.manifest_path)

    def test_symlink_input_is_rejected(self):
        target = self.root / "partitions/vendor/etc/vintf/manifest.xml"
        target.unlink()
        target.symlink_to(self.root / "tools/checkvintf")

        with self.assertRaisesRegex(BundleError, "bundle_symlink_rejected"):
            validate_manifest(self.manifest_path)

    def test_unlisted_partition_file_is_rejected(self):
        (self.root / "partitions/vendor/unlisted.xml").write_text("<manifest/>")

        with self.assertRaisesRegex(BundleError, "partition_file_inventory_mismatch"):
            validate_manifest(self.manifest_path)

    def test_command_maps_captured_partitions_and_only_adds_kernel_on_request(self):
        root, manifest, _ = validate_manifest(self.manifest_path)
        metadata = build_command(root, manifest, "metadata")
        live = build_command(root, manifest, "live")

        self.assertIn("/system:/bundle/partitions/system", metadata)
        self.assertIn("/system_ext:/bundle/partitions/system_ext", metadata)
        self.assertIn("/product:/bundle/empty-product", metadata)
        self.assertNotIn("--kernel", metadata)
        self.assertEqual(live[-2:], ["--kernel", "5.10.43:/bundle/kernel/live.config"])


if __name__ == "__main__":
    unittest.main()
