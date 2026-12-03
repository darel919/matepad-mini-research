# E102: Minimum viable GSI architecture comparison

**Capture date:** 2026-12-03

**Goal:** G006, minimum viable GSI architecture.

**Research question:** Which Android system architecture is the most defensible future reference for the MLR-W09 while preserving the original Huawei kernel, vendor/ODM implementation and HAL providers?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android API 31, VNDK 31, ARM64.

**Scope:** Read-only comparison of existing MLR-W09 evidence and public AOSP, LineageOS, PHH/TrebleDroid and Andy Yan project sources. No image was downloaded in this screen, no source was built, and no device query or state change was performed. This is an architecture recommendation, not a bootability result.

**Tools and review:** Web source review, macOS 27.2.1. Primary researcher: Codex GPT-6-luna (max). A second GPT-6-luna (max) agent independently reviewed the architecture and source distinctions. No human review was recorded.

## Compatibility starting point

**Observed:** E001 reports Android 12 / API 31, VNDK 31, ARM64 and Treble HIDL support. E100 ran Android 12 `checkvintf` against the official `aosp_arm64-exp` app-testing system image plus captured MLR-W09 vendor/ODM VINTF inputs and returned `COMPATIBLE`. E100 does not cover the signed compliance GSI, GSI boot, VTS/CTS or runtime service behavior.

**External:** AOSP GSI guidance maps Android 12-launch devices to the signed `gsi_arm64-user` compliance target and says the `aosp_arm64` app-testing target is a separate product. AOSP's shared-system-image documentation describes the conceptual separation between AOSP system components and OEM `system_ext` components through the vendor interface. Both accessed 2026-12-03.

**Observed:** The signed compliance target and its final manifest were not present in the checked public status snapshot or routes (E058/E065/E099). E010/E013/E059 record that the stock device is locked, OEM unlock is disallowed, and no model-specific authorized unlock or verified recovery path has been established. E069 finds the current host does not meet AOSP's published full-build requirements.

## Architecture comparison

| Candidate | Evidence and fit | Main gap | Assessment |
|---|---|---|---|
| AOSP Android 12 GSI/system with stock Huawei kernel, vendor, ODM and standard HALs | Best version baseline for API 31/VNDK 31. The separate `aosp_arm64-exp` system image passes the formal VINTF check against captured vendor/ODM metadata (E100). | The signed `gsi_arm64-user` target remains unavailable in checked routes. No GSI boot, service-startup or VTS/CTS result exists. | Strongest reference architecture for offline work and future authorized testing; not evidence of bootability. |
| PHH/TrebleDroid Android 12 GSI with stock vendor components | Provides generic Treble adaptations and historical Huawei workarounds. E087 finds fingerprint, touchscreen, NFC, charger and property handling, plus older Kirin patches. | The screened Android 12 sources do not show Kirin 9010B or Maleoon 910 support. The overlay toggle does not replace vendor composer/gralloc, and no MLR-W09 compatibility result exists. | Useful secondary source of targeted patches after a concrete failure is known; not a validated MLR-W09 system. |
| LineageOS 19.1-based GSI with stock vendor components | LineageOS identifies 19.1 as Android 12L. Andy Yan's public GSI listing includes `lineage-19.1-20250606-UNOFFICIAL-arm64_bvN.img.gz`; its variant naming describes a 64-bit ARM, system-as-root, vanilla image without Superuser. | It is a community build, not an official LineageOS release. The listing provides no MLR-W09 result. The 19.1 artifact's last listed date is 2025-06-06; no checksum or VINTF check was collected for this image. | A secondary user-interface/product candidate only after the Android 12 compatibility baseline is understood; no extra hardware compatibility is established. |
| Newer Android framework or GSI | AOSP still assigns Android 12 compliance GSI testing to devices launched with Android 12. Newer community/system versions can be considered as separate upgrade research. | No newer framework image has been checked against the captured MLR-W09 inputs. More recent framework/vendor interactions, manifests and runtime behavior remain unknown. | Defer until the Android 12 baseline and required adaptations are established. |

The `signed` suffix in Andy Yan's file naming means signed with the maintainer's keys; the listed 2025 `arm64_bvN` variant is explicitly named `UNOFFICIAL` and does not claim LineageOS or Google signing.

## Defensible candidate architecture

**Inference:** The strongest candidate for future study is an Android 12 AOSP-derived system image paired with the original Huawei boot/kernel, vendor and ODM components and their standard HAL providers. Keep any `product` and `system_ext` treatment tied to a specific image's VINTF and partition layout. Add PHH/TrebleDroid or Huawei-specific compatibility changes only when source evidence identifies a concrete interface, property, policy or graphics failure.

The architecture follows four evidence gates:

1. Keep the Android 12/VNDK 31 vendor interface baseline while the formal app-testing result is the only full VINTF result.
2. Preserve the standard HAL contracts listed in E005; E100 shows the available app-testing image satisfies all eight mandatory matrix entries.
3. Resolve the Huawei framework callers and vendor service dependencies from G005 before implementing a custom compatibility shim. The present inventory identifies declared services, not their client graph.
4. Treat Huawei graphics integration as unresolved. Standard composer/allocator/mapper declarations, vendor graphics filenames, a stock renderer string and Vulkan load counters are recorded, but no candidate-framework graphics workload or successful GSI library load was tested. PHH's overlay switch does not replace the vendor composer or gralloc.

**Inference:** LineageOS 19.1/Android 12L and PHH/TrebleDroid are potential framework variants within the same broad Treble architecture; neither has stronger MLR-W09 hardware evidence than the Android 12 AOSP baseline. Newer Android versions add another compatibility variable before the current one is resolved.

## Blockers and limitations

**Unknown:** Availability and contents of the signed Android 12 compliance GSI; exact runtime VINTF composition for the stock HarmonyOS system; dependencies of the closed framework on proprietary Huawei HALs; GSI graphics, camera, radio and power behavior; and a model-specific boot authorization/recovery path.

**Not tested:** Downloading or executing the LineageOS 19.1 binary; building AOSP/PHH/LineageOS; VTS/CTS; booting any candidate; changing boot, system, vendor or user data; or installing any compatibility layer.

This candidate architecture is for research planning only. The bootloader and recovery blockers remain, and no install procedure is established for the owner's tablet.

## Sources

- [AOSP Generic System Images](https://source.android.com/docs/core/tests/vts/gsi), accessed 2026-12-03: Android-version compliance target, app-testing distinction and general prerequisites.
- [AOSP Shared System Image](https://source.android.com/docs/core/architecture/partitions/shared-system-image), accessed 2026-12-03: AOSP system and OEM `system_ext` separation through stable vendor interfaces.
- [LineageOS wiki version table](https://github.com/LineageOS/lineage_wiki/blob/main/pages/gapps.md), accessed 2026-12-03: LineageOS 19.1 corresponds to Android 12L.
- [Andy Yan's GSI listing for LineageOS 19.x](https://sourceforge.net/projects/andyyan-gsi/files/lineage-19.x/), accessed 2026-12-03: public 2025-06-06 `UNOFFICIAL` 64-bit ARM variants and their published naming rules.
- [Andy Yan's unified GSI build script](https://github.com/AndyCGYan/lineage_build_unified) and [patch collection](https://github.com/AndyCGYan/lineage_patches_unified), accessed 2026-12-03: maintainer describes a generic GSI build script and a patch set for PHH-Treble and device-specific LineageOS. These current repository pages do not prove the exact source revision used for the 2025 LineageOS 19.1 artifact.
- Existing evidence: [E010 boot authorization](2026-12-02-gsi-unlock-prerequisite.md), [E069 build-host feasibility](2026-12-03-aosp-build-host-feasibility.md), [E087 PHH/TrebleDroid source screen](2026-12-03-phh-android12-huawei-workaround-screen.md), [E100 VINTF result](2026-12-03-android12-checkvintf-offline-result.md), and [E101 Huawei dependency assessment](2026-12-03-huawei-framework-dependency-assessment.md).

**Privacy and safety:** No image binaries, private logs, serials or personal paths were added. No Huawei contact or device state change occurred.
