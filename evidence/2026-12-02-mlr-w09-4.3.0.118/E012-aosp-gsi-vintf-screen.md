# E012: Android 12 GSI VINTF source screen

**Capture date:** 2026-12-02

**Research question:** Do public Android 12 GSI VINTF sources satisfy the stock MLR-W09 vendor compatibility matrix at the HAL-package-name level?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready ADB target was present and identity properties matched before each device read. Serial was not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed selected framework, vendor and ODM VINTF XML in memory. Retrieved small XML/makefile source files from pinned public AOSP Android 12 GSI branches. No GSI image was downloaded, built, executed or installed. No raw device XML was retained.

**Tools:** ADB 1.0.41 (platform-tools 37.0.1-15733141), Python 3.14.4, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

### AOSP FCM 4 versus the device manifest

E001 reports device-manifest target FCM level 4. The Android 12 GSI branch's framework compatibility matrix level 4 has 7 unique mandatory HAL package names after honoring each `<hal optional="...">` attribute: `android.hardware.audio`, `android.hardware.audio.effect`, `android.hardware.gatekeeper`, `android.hardware.graphics.allocator`, `android.hardware.graphics.composer`, `android.hardware.graphics.mapper`, and `android.hardware.health`. All 7 package names appear in the combined vendor and ODM device manifests read from the tablet. `android.hardware.health` is in a vendor/ODM manifest fragment, which is why E001's main vendor manifest alone showed only 6/7 names. A first name-only pass mistakenly read `optional` only as a child element; the corrected pass uses the XML attribute. The preliminary result is **7/7 names present**, not a VINTF compatibility pass.

The comparison did not validate versions, interface names, instances, transports, conditional requirements, fragments loaded from APEX, or other VINTF constraints. It therefore supports only a limited name-presence observation.

### Huawei device matrix versus the AOSP GSI framework manifest source

E005 records 11 package entries in the vendor compatibility matrix: eight mandatory and three optional after the E100 correction. The pinned Android 12 GSI source file `system/libhidl/vintfdata/manifest.xml` is a framework manifest and contains 7 of those 11 names. It does not contain `android.frameworks.gpucommon`, `android.hardware.configstore`, `android.hidl.allocator`, or `vendor.huawei.hardware.ai`.

The reviewed GSI product makefiles inherit generic system, product and system_ext definitions and contain no explicit VINTF-manifest assignment. This does not prove the final GSI image lacks additional framework manifest fragments contributed by other packages.

### Stock framework XML visibility

The ordinary ADB scan parsed 7 `type="framework"` manifests under `/system/etc/vintf` and 1 under `/system_ext/etc/vintf`. Together they declare 8 of the 11 E005 package names. The three not found in these scanned manifests are `android.frameworks.gpucommon`, `android.hardware.configstore`, and `vendor.huawei.hardware.ai`.

`/product` exists, but `/product/etc/vintf` does not. Ordinary ADB returned `Permission denied` while listing VINTF XML under `/apex`; no elevated retry was made. AOSP runtime VINTF can aggregate product and APEX framework manifests, so the scan is incomplete. It does not establish that the stock firmware fails its own matrix.

**Inference (updated by E100):** The public AOSP GSI base framework manifest does not itself include every mandatory tuple because the allocator declaration is supplied by a separate module fragment. The other three entries absent from the base manifest are optional in E005. E100's formal result for the separate aosp_arm64-exp app-testing image is compatible, but does not establish the final signed compliance-GSI manifest.

**Follow-up:** [E014](E014-runtime-vintf-hidl-list.md) used the running device's `lshal` VINTF listing to compare exact declared instances. Its three framework-manifest gaps correspond to the optional E005 entries after the E100 correction. E100 provides a formal check for the separate app-testing image only.

**Not tested:** Full `checkvintf` matching, a built GSI framework VINTF object, VTS/CTS, HAL startup, bootability, or any device state change.

## Reproduction notes

Before each ADB read, `adb devices` showed exactly one ready target and `getprop` confirmed `ro.product.model=MLR-W09`, `ro.product.device=HWMLR`, and `ro.build.display.id=MLR-W09 4.3.0.118(C301E3R1P2)`. The following paths were parsed with Python's standard-library `xml.etree.ElementTree`; only counts and selected HAL package names were printed:

```sh
adb exec-out cat /vendor/etc/vintf/compatibility_matrix.xml
adb shell "find /vendor/etc/vintf -type f -name '*.xml'"
adb shell "find /odm/etc/vintf -type f -name '*.xml'"
adb shell "find /system/etc/vintf -type f -name '*.xml'"
adb shell "find /system_ext/etc/vintf -type f -name '*.xml'"
adb shell "find /product/etc/vintf -type f -name '*.xml'"
adb shell "find /apex -type f -path '*/etc/vintf/*.xml'"
```

The AOSP Android 12 GSI references were fetched as text/XML only. Branches were pinned to these commits:

| AOSP project | Branch commit | File | SHA-256 of decoded file |
|---|---|---|---|
| `platform/system/libhidl` | `7f947ef822519090512dfa0873241e30872fd85a` | `vintfdata/manifest.xml` | `1ca6a12db61ac9f03f2fb2fe4eeee3167a15d47dd078fe90625a06b7b5ff570f` |
| `platform/hardware/interfaces` | `5e6ff99ba25f0cab939d9a66f47f0507355de083` | `compatibility_matrices/compatibility_matrix.4.xml` | `240607d8806d90674ffd8b976d9a1bac67956ebf11a5fa65158907c41fe8cb1f` |
| `device/generic/common` | `aaf7eee017a557e1af46651f7237cf0746724544` | `gsi_arm64.mk` | `9b18780d709d4c55c0b41931a87d8cce5a10852fbcb2542b26904c9c4e5a84dc` |
| `device/generic/common` | `aaf7eee017a557e1af46651f7237cf0746724544` | `gsi_product.mk` | `8bf9d49be05ef861de445ecc51a9e772328d56d56c9f79d37d7394f1c9b7bca3` |
| `device/generic/common` | `aaf7eee017a557e1af46651f7237cf0746724544` | `gsi_system_ext.mk` | `32247e5d9475187b7e7d0f997be2ee6ec470bc077f62627e67ae0b0ca3223749` |

The AOSP Android 12 GSI base manifest and level-4 matrix hashes are recorded above. The matrix was parsed for mandatory HAL package names; no source file was modified.

## Limitations and execution notes

- This is a static, name-level screen. A complete VINTF match requires both matrix/manifest pairs and their composed fragments.
- A direct Gitiles web-reader request was unavailable; direct HTTPS text retrieval with `curl` succeeded. Python `urllib` initially rejected the host certificate chain, so it was not used for retrieval.
- The first ADB build guard omitted the `MLR-W09` prefix in `ro.build.display.id` and stopped before reading the manifest. The observed property was checked and the guard corrected before the successful query.
- An unquoted wildcard in one early `find` attempt expanded on the tablet shell and produced a bad-argument error. The corrected quoted command found `/apex` but ordinary shell access was denied.
- An initial matrix parser ignored the `optional` attribute and overcounted mandatory HALs. The corrected comparison uses the attribute and reports 7 mandatory names for FCM 4.

## External references

- AOSP VINTF overview and matching model, accessed 2026-12-02: [VINTF objects](https://source.android.com/docs/core/architecture/vintf), [matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules), and [manifest assembly resources](https://source.android.com/docs/core/architecture/vintf/resources).
- Pinned [Android 12 GSI framework manifest](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/vintfdata/manifest.xml), [FCM 4 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/5e6ff99ba25f0cab939d9a66f47f0507355de083/compatibility_matrices/compatibility_matrix.4.xml), and [GSI arm64 product definition](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/gsi_arm64.mk), accessed 2026-12-02.
