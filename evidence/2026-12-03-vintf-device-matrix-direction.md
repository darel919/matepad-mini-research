# E063: VINTF device-matrix matching direction

**Capture date:** 2026-12-03

**Research question:** Does the `type="device"` matrix captured from the MLR-W09 vendor partition constrain the Android framework manifest, as assumed by the GSI tuple comparison in E043?

**Scope:** Cross-checked E005's matrix classification against AOSP VINTF documentation and `libvintf` source pinned to the Android 12 release head recorded in E043. No device query, product build, manifest assembly or compatibility check was run.

**Tools:** Browser-backed AOSP documentation review, curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** E005 records `/vendor/etc/vintf/compatibility_matrix.xml` with root type `device`. Its 11 HIDL entries—eight mandatory and three optional after the E100 correction—are therefore entries in the device compatibility matrix used for the vendor image.

**External:** AOSP's VINTF overview says the device compatibility matrix lists services required by the vendor image from the framework. AOSP's matching rules explicitly pair the framework manifest with the device compatibility matrix, and the device manifest with the framework compatibility matrix. The Android 12 `libvintf` implementation at commit `9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4` rejects a manifest and matrix of the same type; `VintfObject::checkCompatibility` calls `getFrameworkHalManifest()->checkCompatibility(*getDeviceCompatibilityMatrix())` after checking the opposite pair.

**Inference:** E043 compares the pinned GSI framework base manifest with E005's device compatibility matrix in the correct direction. Its tuple-presence counts remain a partial source comparison, not a complete compatibility verdict. E100 later records a formal compatible result for the aosp_arm64-exp app-testing image against the captured MLR-W09 vendor/ODM metadata; this does not cover the signed compliance GSI or the running HarmonyOS framework.

**Unknown:** Whether the signed compliance-GSI framework manifest is publicly available and whether its complete VINTF object passes `checkvintf`.

**Not tested:** Manifest assembly, `checkvintf`, product build, VTS/CTS, runtime behavior or device changes.

## Sources and retrieval

- [AOSP VINTF overview](https://source.android.com/docs/core/architecture/vintf), accessed 2026-12-03.
- [AOSP VINTF matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules), accessed 2026-12-03.
- [Android 12 `HalManifest.cpp`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/HalManifest.cpp#382), [Android 12 `VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/VintfObject.cpp#621), pinned commit recorded in E043.

The two source files were fetched through Gitiles `?format=TEXT`, decoded in memory and inspected at `HalManifest::checkCompatibility` and `VintfObject::checkCompatibility`. Python `urllib` first failed TLS certificate verification; retrieval with curl succeeded with exit status 0. No source copies were retained.
