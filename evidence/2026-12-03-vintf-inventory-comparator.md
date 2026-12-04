# E114: Standalone VINTF inventory comparator

**Capture date:** 2026-12-03

**Goal:** G010, provide a reusable offline comparison for VINTF HAL declaration inventories.

**Research question:** Can the existing read-only parser support a deterministic comparison of two complete VINTF manifest or matrix XML files without implying formal compatibility?

**Method:** Added [`scripts/compare_vintf.py`](../scripts/compare_vintf.py), reusing `parse_vintf` from the guarded collector. It compares sets of normalized package/version/format/interface/instance-kind/instance tuples, reports document root/type/version/level differences, accepts `manifest` and `compatibility-matrix` roots, reads no more than 16 MiB plus one byte per input, and does not include input paths in its JSON output. The shared parser and Markdown renderer now preserve each HAL's format, exact/regex instance kind, and document level. Added twelve synthetic-fixture tests across [`scripts/test_compare_vintf.py`](../scripts/test_compare_vintf.py) and [`scripts/test_collect_readonly.py`](../scripts/test_collect_readonly.py). No runtime target XML or device was used.

**Tools:** Python 3.14.4 standard library, Git 2.54.0 (Apple Git-157). Collector: Codex agent (GPT-6-luna, max). No human validation was recorded.

**Example command:** `python3 scripts/compare_vintf.py system_manifest.xml framework_matrix.xml`. Valid XML inputs return exit status 0 regardless of tuple differences. The JSON reports the diff; use `checkvintf` for a compatibility result.

**Observed:** The focused comparator suite passed all ten tests; the collector parser suite passed all eight tests; the full `scripts` suite passed all 54 tests. These checks establish order-independent tuple-set comparison, side-specific added/removed declarations, HIDL/AIDL format distinction, matrix-root and matrix-level handling, regex-instance distinction, root metadata reporting, collector Markdown output and inline-code safety, rejection of invalid XML and unsupported roots, oversized-input rejection, and CLI JSON output without input paths. `py_compile`, `git diff --check`, and all documentation checks exited 0. The local link validator checked 112 Markdown files with no broken supported links; the evidence-reference validator resolved all 105 visible IDs to 110 records; the privacy audit checked 119 public evidence text files and found no configured markers or private artifacts. The tracked checkout contains no raw VINTF XML to apply this tool to the exact MLR-W09 captures.

**Correction:** An early matrix fixture attempted to load its file after its temporary directory closed and correctly returned `input_unreadable`. The test now loads the file while the temporary directory is open; the final focused and full suites pass.

**Independent review:** A separate GPT-6-luna (max) review found that matrix roots and levels needed explicit handling, HAL format was absent from the tuple key, regex-instance selectors were not retained, repeated tuples were silently deduplicated, and untrusted Markdown fields needed inline-code escaping. The parser and tool now include format, root level, and instance kind; the Markdown renderer replaces backticks and newlines in dynamic fields; the tool accepts matrix roots; its unique-tuple scope documents duplicate collapse and omitted XML semantics. Follow-up review found no remaining issue. No human validation was recorded.

**Limitations:** The parser deduplicates repeated identical tuples and does not retain every XML attribute, including optionality, transport, version ranges, or kernel requirements. The tool compares the remaining unique tuples. It does not assemble fragments or evaluate `libvintf` rules. Run `checkvintf` to determine compatibility. The 16 MiB limit, parser redaction behavior and synthetic-only tests remain part of the tool's scope.

**Follow-up (2026-12-04, G017):** The shared parser and comparator now include the HAL `optional` attribute in each normalized tuple. The default is `false` when absent, and an explicit value is preserved without case-normalizing malformed input. Regression tests cover both the attribute and an optional-versus-required tuple difference. This follow-up corrects the optionality limitation above; fragment assembly and libvintf evaluation remain out of scope.

**Status:** The standalone G010 inventory-comparison utility is implemented and synthetically verified. Firmware inventory and vendor ELF dependency automation remain open pending suitable exact-model inputs.

**Next:** Apply the tool only to complete, provenance-recorded XML files when available; use the official `checkvintf` for formal compatibility evaluation.

**Sources:** [E111](2026-12-03-vintf-aidl-parser-fixture.md), [E112](2026-12-03-evidence-reference-validator.md), and [E100](2026-12-03-android12-checkvintf-offline-result.md).
