import unittest

from model import (
    ElfAbi,
    LLNDK_NAMES,
    ModelError,
    Namespace,
    NamespaceLink,
    SymbolCandidate,
    VNDK_SP_NAMES,
    candidate_namespaces,
    capture_report,
    linked_admission,
    namespace_from_values,
    ordered_library_namespaces,
    parse_config,
    path_admission,
    resolve_symbol,
)


class LinkerNamespaceModelTests(unittest.TestCase):
    def test_assignment_append_order_is_preserved(self):
        values = parse_config(
            """[system]
namespace.sphal.search.paths = /odm/${LIB}:/vendor/${LIB}
namespace.sphal.search.paths += /vendor/${LIB}/egl
namespace.sphal.links = default,vndk
""",
            "system",
        )
        namespace = namespace_from_values(values, "sphal")
        self.assertEqual(
            namespace.search_paths,
            ("/odm/${LIB}", "/vendor/${LIB}", "/vendor/${LIB}/egl"),
        )
        self.assertEqual(tuple(link.target for link in namespace.links), ("default", "vndk"))

    def test_link_allowlist_uses_declared_order_and_blocks_other_names(self):
        profile = candidate_namespaces()
        sphal = profile["sphal"]
        self.assertEqual(
            ordered_library_namespaces(sphal, "libnativewindow.so"),
            ("default",),
        )
        self.assertEqual(
            linked_admission(sphal, profile["default"], "libnativewindow.so"),
            "name_allowed_by_namespace_link",
        )
        self.assertEqual(
            linked_admission(sphal, profile["default"], "libnot_exported.so"),
            "shared_library_filter_blocked",
        )

    def test_fallback_links_are_not_transitive(self):
        source = Namespace("sphal", True, True, (), (), (NamespaceLink("default", None),))
        self.assertEqual(ordered_library_namespaces(source, "libc.so"), ("default",))
        self.assertNotIn("vndk", ordered_library_namespaces(source, "libc.so"))

    def test_link_fallback_order_is_preserved(self):
        source = Namespace(
            "sphal",
            True,
            True,
            (),
            (),
            (NamespaceLink("rs", None), NamespaceLink("default", None)),
        )
        self.assertEqual(
            ordered_library_namespaces(source, "synthetic.so"),
            ("rs", "default"),
        )

    def test_search_and_permitted_paths_have_different_depth_rules(self):
        namespace = Namespace(
            "sphal",
            True,
            True,
            ("/vendor/${LIB}/egl",),
            ("/vendor/${LIB}",),
            (),
        )
        self.assertEqual(
            path_admission(namespace, "/vendor/lib64/egl/libGLES_v200.so"),
            "allowed_search_path",
        )
        self.assertEqual(
            path_admission(namespace, "/vendor/lib64/vndk-sp/libx.so"),
            "allowed_permitted_path",
        )
        self.assertEqual(
            path_admission(namespace, "/system/lib64/libc.so"),
            "blocked_by_isolation",
        )

    def test_candidate_symbol_order_version_and_architecture(self):
        arm64 = ElfAbi("ELF64", "little-endian", "AArch64")
        x86_64 = ElfAbi("ELF64", "little-endian", "Advanced Micro Devices X86-64")
        candidates = (
            SymbolCandidate("synthetic_fn", "first", "VER_A", 7, True, arm64),
            SymbolCandidate("synthetic_fn", "second", "VER_A", 7, True, arm64),
        )
        result = resolve_symbol(
            "synthetic_fn",
            "GLOBAL",
            candidates,
            "VER_A",
            7,
            arm64,
        )
        self.assertEqual(result, {"status": "resolved", "namespace": "first"})
        mismatch = resolve_symbol(
            "synthetic_fn",
            "GLOBAL",
            candidates,
            "VER_A",
            7,
            x86_64,
        )
        self.assertEqual(mismatch["status"], "unresolved_strong_error")
        wrong_hash = resolve_symbol("synthetic_fn", "GLOBAL", candidates, "VER_A", 8, arm64)
        self.assertEqual(wrong_hash["status"], "unresolved_strong_error")

    def test_unversioned_lookup_skips_nondefault_version(self):
        candidates = (
            SymbolCandidate("synthetic_fn", "hidden-version", "VER_OLD", 7, False),
            SymbolCandidate("synthetic_fn", "default-version", "VER_NEW", 8, True),
        )
        unversioned = resolve_symbol("synthetic_fn", "GLOBAL", candidates)
        self.assertEqual(unversioned, {"status": "resolved", "namespace": "default-version"})
        explicitly_versioned = resolve_symbol("synthetic_fn", "GLOBAL", candidates, "VER_OLD", 7)
        self.assertEqual(
            explicitly_versioned,
            {"status": "resolved", "namespace": "hidden-version"},
        )

    def test_unresolved_weak_symbol_is_zero_while_strong_fails(self):
        self.assertEqual(
            resolve_symbol("missing", "WEAK", ()),
            {"status": "unresolved_weak_allowed", "namespace": None},
        )
        self.assertEqual(
            resolve_symbol("missing", "GLOBAL", ()),
            {"status": "unresolved_strong_error", "namespace": None},
        )

    def test_invalid_boolean_is_rejected(self):
        with self.assertRaises(ModelError):
            namespace_from_values(
                {
                    "namespace.sphal.isolated": ["yes"],
                    "namespace.sphal.links": ["default"],
                },
                "sphal",
            )

    def test_filtered_capture_reports_namespace_eligibility_separately(self):
        settings = {
            "namespace.sphal.isolated": [{"operation": "set", "value": "true"}],
            "namespace.sphal.visible": [{"operation": "set", "value": "true"}],
            "namespace.sphal.search.paths": [
                {"operation": "set", "value": "/odm/${LIB}"},
                {"operation": "append", "value": "/vendor/${LIB}"},
                {"operation": "append", "value": "/vendor/${LIB}/egl"},
                {"operation": "append", "value": "/vendor/${LIB}/hw"},
            ],
            "namespace.sphal.permitted.paths": [
                {"operation": "set", "value": "/odm/${LIB}"},
                {"operation": "append", "value": "/vendor/${LIB}"},
                {"operation": "append", "value": "/system/vendor/${LIB}"},
            ],
            "namespace.sphal.links": [
                {"operation": "set", "value": "rs,default,vndk,com_android_neuralnetworks"}
            ],
            "namespace.sphal.link.default.shared_libs": [
                {"operation": "set", "value": ":".join(sorted(LLNDK_NAMES))}
            ],
            "namespace.sphal.link.vndk.shared_libs": [
                {"operation": "set", "value": ":".join(sorted(VNDK_SP_NAMES))}
            ],
            "namespace.default.search.paths": [
                {"operation": "set", "value": "/system/${LIB}"}
            ],
            "namespace.vndk.search.paths": [
                {
                    "operation": "set",
                    "value": "/odm/${LIB}/vndk-sp:/vendor/${LIB}/vndk-sp:/apex/com.android.vndk.v31/${LIB}:/odm/${LIB}:/vendor/${LIB}",
                }
            ],
        }
        report = capture_report(
            {
                "capture_date": "2026-01-01",
                "raw_sha256": "a" * 64,
                "section_names": ["system"],
                "selected_settings": {"system": settings},
                "status": "captured_filtered_metadata",
            }
        )
        edges = report["dependency_graph"]["direct_edges"]
        self.assertEqual(len(edges), 15)
        nativewindow = next(item for item in edges if item["soname"] == "libnativewindow.so")
        self.assertEqual(nativewindow["candidate_provider_path_observed"], "/system/lib64/libnativewindow.so")
        self.assertEqual(nativewindow["candidate_policy"], "allowed_by_namespace_link_and_target_path")
        self.assertTrue(
            all(
                item["candidate_policy"]
                in {
                    "name_allowed_by_namespace_link",
                    "allowed_by_namespace_link_and_target_path",
                    "allowed_search_path",
                }
                for item in edges
            )
        )
        self.assertEqual(
            nativewindow["aosp_app_testing_system_image_presence"],
            "observed_present_in_app_testing_image",
        )
        vendor_library = next(item for item in edges if item["soname"] == "libc_secshared.so")
        self.assertEqual(vendor_library["stock_target_file_presence"], "observed_present_on_target")


if __name__ == "__main__":
    unittest.main()
