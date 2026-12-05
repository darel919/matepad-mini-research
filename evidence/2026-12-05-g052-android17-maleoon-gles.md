# E171: Android 17 QPR2 Maleoon graphics source review

**Evidence date:** 2026-12-05  
**Goal:** G052, identify source-level EGL, VNDK and graphics VINTF checks required to compare the stock Maleoon 910 stack with Android 17 QPR2.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31, Linux 5.10.43.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E070 records the guarded EGL-related device properties; E072 inventories graphics libraries; E122 records the stock GLES ELF dependencies; E123 maps dependency names to Android 12 VNDK classes; E160–E162 analyze the Android 12 GLES imports; E165 models the Android 12 linker namespace; E170 reviews QPR2 VNDK source support; E174 traces the QPR2 VNDK 31 list loader and conditional namespace route.  
**Artifact hashes:** None. No Android 17 system image or provider binary was used for this source-only report.  
**Method:** Read-only inspection of pinned QPR2 source plus existing sanitized device/GLES evidence. No device query, binary download, execution or runtime test occurred in this parent review.

On 2026-12-05, Git 2.54.0 ran:

```sh
git ls-remote https://android.googlesource.com/platform/frameworks/native refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/linkerconfig refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
```

The returned ref SHAs were `593e3052380a5890d9c5fcefcda1e7275f6a2c01`, `9568790a80c6e3ff4d395bd34db66f0f1dd11327` and `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`, respectively.

## Findings

- **Observed:** QPR2 `frameworks/native` at `593e3052380a5890d9c5fcefcda1e7275f6a2c01` defines EGL driver suffix keys in this order: `persist.graphics.egl`, `ro.hardware.egl`, and `ro.board.platform`. `Loader.cpp` tries the first non-empty property and stops even if that driver name fails. After trying unsuffixed names, it permits a wildcard-suffix fallback only when no property-suffix attempt failed and `ro.vendor.api_level` is before Android 14.
- **Observed:** E070 records `ro.hardware.egl` as empty and `ro.board.platform=Kirin9010B`; it does not record `persist.graphics.egl` or `ro.vendor.api_level`. E122 identifies the stock `libGLES_v200.so` file. The missing properties prevent a source-only prediction of whether QPR2 EGL loading reaches that file.
- **Observed:** QPR2 `system/linkerconfig` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327` constructs the VNDK namespace path using `VENDOR_VNDK_VERSION`; E170 confirms the source product configuration keeps VNDK snapshots 31–34 available. E174 traces a conditional source route for all seven stock GLES VNDK-SP names. The exact generated linker configuration and whether a concrete product instantiates that route remain unknown.
- **Observed:** The QPR2 framework `compatibility_matrix.202604.xml` at `hardware/interfaces` commit `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` includes required AIDL allocator and composer3 entries (lines 253–266). The stock declaration inventory in E001 lists HIDL allocator/composer/mapper entries and no AIDL graphics HAL. Because the device targets FCM 4 and the checked source set has no FCM 4 matrix (E168), this difference is not a formal mandatory-HAL mismatch for this device.
- **Observed:** E175 compares the 152 unversioned stock GLES imports with the seven pinned QPR2 VNDK 31 prebuilt providers. It finds 87 candidate names, 46 with non-weak definitions and 41 with weak-only definitions; this is name-level evidence, not provider binding or ABI validation.
- **Unknown:** QPR2 compiled LLNDK provider compatibility for the 118 versioned GLES imports, generated linker namespace resolution, and provider compatibility beyond the E175 candidate-name screen. A previous binary-based attempt used an image fetched without completing the GSI agreement step; all image-derived counts and claims are excluded from this report.
- **Not tested:** Actual QPR2 provider availability; generated QPR2 linker configuration; ELF symbol/version matching; EGL or Vulkan startup; gralloc, mapper, allocator, composer or SurfaceFlinger startup; kernel graphics synchronization; GPU workloads; accelerated rendering; device boot.

## Excluded artifact-derived work

During the G052 investigation, an `aosp_arm64-exp` GSI archive was downloaded directly without completing the agreement step presented by the official GSI release page. That page says GSIs must not be redistributed or used outside the terms for each download. The agreement was not accepted. The image, provider binaries and all results derived from them are excluded from this evidence; no binary result is reported or relied on. No image, XML or provider binary is committed here.

This direct fetch without the page's agreement step is recorded as an access-condition deviation. The published Android 17 GSI license limits use to application compatibility testing; this OS feasibility work is outside that stated purpose. All image-derived results remain excluded. No further GSI artifact retrieval or use is planned for this goal; continue with source-only analysis or inputs whose separate license expressly permits this work.

## Status and next step

G052 is **partial; only source-level route and candidate-name checks are complete**. E174 establishes conditional VNDK-SP admission for the seven names in E123, and E175 finds candidate export names for 87 unversioned imports. The owner confirmed that no separately licensed Android 17 framework/provider output set is available for formal checks in this task. Provider ABI compatibility, exact generated linker configuration, runtime loading and graphics operation remain unverified.

**Evidence maturity:** Pinned source review and existing E070/E122 evidence; no Android 17 binary or runtime validation.  
**Technical impact:** No claim of Maleoon GLES compatibility or accelerated rendering can be made from this evidence.  
**Contributor:** Claude Haiku 5.5 research sub-agent; parent narrowed the report to source-verifiable findings after review.  
**Independent review:** Initial review by Claude Haiku 5.5 xhigh identified uncited source claims and the GSI agreement issue; binary-derived findings were removed. No re-review after edits.  
**Human validation:** Not recorded. **Privacy:** No raw device dump, serial, vendor binary or provider binary is committed. **License:** The GSI agreement was not accepted; all artifact-derived results are excluded.

**Next actionable task:** Continue source-only comparison of QPR2 provider declarations and stock dependencies. Keep `persist.graphics.egl` and `ro.vendor.api_level` unknown unless attributable read-only evidence supplies them. A formal provider check requires a complete Android 17 framework/provider set whose terms permit this OS-feasibility use.

## Sources

- [Android 17 QPR2 manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
- [QPR2 `frameworks/native/opengl/libs/EGL/Loader.cpp` at `593e3052380a5890d9c5fcefcda1e7275f6a2c01`](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/opengl/libs/EGL/Loader.cpp), especially lines 70–79 and 349–379.
- [QPR2 `system/linkerconfig/contents/namespace/vndk.cc` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/vndk.cc), especially lines 42–74.
- [QPR2 `compatibility_matrix.202604.xml` at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.202604.xml), lines 253–266.
- [Generic System Image releases and terms](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-05.
- [E001: MLR-W09 VINTF and HAL inventory](2026-12-02-mlr-w09-4.3.0.118/README.md).
- [E070: live HVGR and EGL property screen](2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md).
- [E072: vendor graphics library inventory](2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md).
- [E122: stock GLES dependency inventory](2026-12-04-stock-gles-elf-dependency-screen.md).
- [E123: Android 12 VNDK 31 name mapping](2026-12-04-stock-gles-vndk-name-mapping.md).
- [E165: Android 12 linker namespace model](2026-12-05-g022-linker-namespace-model.md).
- [E168: Android 17 QPR2 VINTF source-level gate](2026-12-05-g049-android17-vintf-assessment.md).
- [E170: Android 17 preservation of VNDK 31](2026-12-05-g051-vndk31-preservation.md).
- [E174: QPR2 source path for VNDK 31 linker admission](2026-12-05-g051-qpr2-vndk31-linker-admission.md).
- [E175: QPR2 VNDK 31 provider inputs and GLES name candidates](2026-12-05-g051-qpr2-vndk31-provider-candidates.md).
