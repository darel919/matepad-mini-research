# E111: VINTF AIDL parser fixture

**Capture date:** 2026-12-03

**Goal:** G010, verify that the read-only collector preserves AIDL VINTF declarations.

**Research question:** Does the existing VINTF XML parser preserve root metadata and AIDL package, version, interface and instance fields from a namespaced manifest?

**Method:** Reviewed `parse_vintf` in [`scripts/collect_readonly.py`](../scripts/collect_readonly.py) and added a synthetic AIDL manifest fixture to [`scripts/test_collect_readonly.py`](../scripts/test_collect_readonly.py). The fixture uses a default XML namespace and asserts the normalized root and interface fields. No source archive or device was accessed.

**Observed:** The focused `test_collect_readonly.py` suite passed all six tests and the full `scripts` suite passed all 33 tests. `py_compile` and `git diff --check` exited 0. The new fixture confirms that the parser retains `type="device"`, root version `1.0`, target level `4`, AIDL package `android.hardware.example`, interface version `1`, interface `IExample` and instance `default`. This is synthetic parser coverage; it does not claim that the target's runtime manifests contain this AIDL service.

**Limitations:** E018 retained parsed summaries rather than raw VINTF XML, so no target manifest was available for offline re-parsing. The parser does not perform formal compatibility matching, assemble VINTF fragments or replace `checkvintf`. No production parser behavior changed.

**Status:** The existing collector parser now has HIDL and AIDL fixture coverage. Standalone offline VINTF comparison, firmware inventory and ELF dependency automation remain incomplete.

**Next:** Keep formal VINTF checks tied to complete manifests and the correct Android target. Firmware inventory and vendor ELF analysis remain blocked until matching public inputs are available.
