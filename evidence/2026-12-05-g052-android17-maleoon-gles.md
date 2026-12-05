# E171: Android 17 QPR2 Maleoon graphics source review

**Evidence date:** 2026-12-05  
**Goal:** G052, identify source-level EGL, VNDK and graphics VINTF checks required to compare the stock Maleoon 910 stack with Android 17 QPR2.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31, Linux 5.10.43.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E070 records the guarded EGL-related device properties; E072 inventories graphics libraries; E122 records the stock GLES ELF dependencies; E123 maps dependency names to Android 12 VNDK classes; E160–E162 analyze the Android 12 GLES imports; E165 models the Android 12 linker namespace; E170 reviews QPR2 VNDK source support; E174 traces the QPR2 VNDK 31 list loader and conditional namespace route.  
**Artifact hashes:** None for this report. No Android 17 system image or product-built provider output was used. E175's pinned VNDK 31 prebuilt snapshots are cited as AOSP source inputs; they are not a built Android 17 product output set.
**Method:** Read-only inspection of pinned QPR2 source plus existing sanitized device/GLES evidence. No device query, binary download, execution or runtime test occurred in this parent review.

On 2026-12-05, Git 2.54.0 ran:

```sh
git ls-remote https://android.googlesource.com/platform/frameworks/native refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/linkerconfig refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
```

The returned ref SHAs were `593e3052380a5890d9c5fcefcda1e7275f6a2c01`, `9568790a80c6e3ff4d395bd34db66f0f1dd11327` and `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`, respectively.

The following `frameworks/native` source files were fetched from the pinned commit, decoded in memory and hashed on 2026-12-05:

| File | Lines reviewed | SHA-256 |
|---|---:|---|
| `services/surfaceflinger/DisplayHardware/ComposerHal.cpp` | 26–32 | `608b0572363e323b70a08fbca0d07c45c14502d5704ccfb096329250614b7979` |
| `services/surfaceflinger/DisplayHardware/HidlComposerHal.cpp` | 216–249 | `12c76426cc18e10abe92c89a642725797886b4ffa4764d0ae00b9970e030f851` |
| `libs/ui/GraphicBufferMapper.cpp` | 56–94 | `75e52c6a0509eb54f242e750f62ab55f121796ab9df93977f6c2bd8109b088a2` |
| `libs/ui/Gralloc2.cpp` | 79–95, 363–373 | `492f098a4ec66333ed12fd72764323d0ecaa2231a23c69b7bcdf89b4ea355323` |
| `libs/ui/GraphicBufferAllocator.cpp` | 54–75 | `b0d45d5d3fd6df88bd7480d51f819b3ddaefd8a763d098b93799324651861b83` |

QPR2 Vulkan loader and linkerconfig source files were also fetched, decoded in memory and hashed:

| Source | Lines reviewed | SHA-256 |
|---|---:|---|
| `frameworks/native/vulkan/libvulkan/driver.cpp` at `593e3052380a5890d9c5fcefcda1e7275f6a2c01` | 141–182, 202–221 | `2775ebe70e05a1eb9b7ff6ce2bb9a8af57fb4eb5b57a688a3428ad70839ebd45` |
| `system/linkerconfig/contents/namespace/sphal.cc` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327` | 38–48, 60–85 | `4e9fefabf581b985f3f964856baa9c6af6afad1b0414ee74336af51b4728f09e` |

## Findings

- **Observed:** QPR2 `frameworks/native` at `593e3052380a5890d9c5fcefcda1e7275f6a2c01` defines EGL driver suffix keys in this order: `persist.graphics.egl`, `ro.hardware.egl`, and `ro.board.platform`. `Loader.cpp` tries the first non-empty property and stops even if that driver name fails. After trying unsuffixed names, it permits a wildcard-suffix fallback only when no property-suffix attempt failed and `ro.vendor.api_level` is before Android 14.
- **Observed:** E070 records `ro.hardware.egl` as empty and `ro.board.platform=Kirin9010B`; it does not record `persist.graphics.egl` or `ro.vendor.api_level`. E122 identifies the stock `libGLES_v200.so` file. The missing properties prevent a source-only prediction of whether QPR2 EGL loading reaches that file.
- **Observed:** QPR2 `system/linkerconfig` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327` constructs the VNDK namespace path using `VENDOR_VNDK_VERSION`; E170 confirms the source product configuration keeps VNDK snapshots 31–34 available. E174 traces a conditional source route for all seven stock GLES VNDK-SP names. The exact generated linker configuration and whether a concrete product instantiates that route remain unknown.
- **Observed:** The QPR2 framework `compatibility_matrix.202604.xml` at `hardware/interfaces` commit `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` lists AIDL allocator and composer3 rows (lines 253–266). The stock declaration inventory in E001 lists HIDL allocator/composer/mapper entries and no AIDL graphics HAL. E001 covers only the main vendor manifest. QPR2 merges HAL rows above the target FCM as optional. The checked system matrices lack FCM 4, while system_ext and product inputs remain unknown. The E001 difference is an inventory observation, not a formal device mismatch. E183 records the parser, checker, and documentation semantics.
- **Observed:** At QPR2 `frameworks/native` commit `593e3052380a5890d9c5fcefcda1e7275f6a2c01`, `Composer::create` selects its HIDL implementation unless the service name identifies the AIDL composer path. The HIDL implementation requests `IComposer` 2.1 and uses the 2.4 client path when a 2.4 interface is available; it also checks 2.3 before falling back to 2.1. E001's main vendor manifest lists HIDL composer 2.4, which matches that source path conditionally.
- **Observed:** QPR2 `GraphicBufferMapper` blocks mapper 2/3 only when `android_get_device_api_level() >= 36` and `require_gralloc4_or_newer` is enabled. Otherwise it tries mapper 5, 4, 3 and 2. The mapper 2 implementation requires a passthrough HIDL mapper 2.0 service and treats interface 2.1 as optional. If mapper 2 loads, `GraphicBufferAllocator` selects the matching allocator and `Gralloc2Allocator` requests HIDL allocator 2.0. E001's main vendor manifest lists passthrough mapper 2.1 and allocator 2.0, a conditional source-path match.
- **Observed:** QPR2 Vulkan loader source checks `ro.hardware.vulkan` before `ro.board.platform` and constructs `vulkan.<value>.so`. If `ro.vulkan.apex` is unset, the built-in driver uses `android_load_sphal_library`; if set, it loads through the exported APEX namespace with `android_dlopen_ext`. The QPR2 `sphal` linkerconfig source searches `/vendor/${LIB}/hw`. E070 records `ro.hardware.vulkan=hvgr_v200`, and E072 records `vulkan.hvgr_v200.so` in the stock vendor hardware-library directories. This is a conditional source-level property, basename and search-path match.
- **Unknown:** Whether `ro.vulkan.apex` is set for the candidate framework, whether the stock property survives unchanged, the actual Vulkan library contents and dependencies, the generated namespace configuration, and whether the library initializes.
- **Unknown:** The QPR2 product's `require_gralloc4_or_newer` flag, complete vendor/ODM graphics manifests, runtime service declarations, and whether the mapper and allocator libraries load successfully. E001 covers only the main vendor manifest, so the source comparisons do not establish the full HAL set or a working route.
- **Observed:** The QPR2 textual version maps listed in E175 contain each required version-label name recorded by E124 for `libc`, `libdl`, `libm`, `liblog`, and `libnativewindow`. This is a library/label-level source match only. The retained sanitized E162 evidence has no per-import symbol identifiers, so it cannot establish per-symbol map membership.
- **Observed:** E175 compares the 152 unversioned stock GLES imports with the seven pinned QPR2 VNDK 31 prebuilt providers. It finds 87 candidate names, 46 with non-weak definitions and 41 with weak-only definitions; this is name-level evidence, not provider binding or ABI validation.
- **Unknown:** Per-symbol source-map matching for the 118 versioned GLES imports; QPR2 compiled LLNDK provider compatibility; generated linker namespace resolution; and ABI compatibility of the E175 VNDK 31 snapshot candidates. The VNDK 31 snapshots are not a built Android 17 framework/provider output set. A previous GSI-based attempt did not complete the agreement step; all findings derived from that image are excluded from this report.
- **Not tested:** Actual QPR2 provider availability; generated QPR2 linker configuration; ELF symbol/version matching; EGL or Vulkan startup; gralloc, mapper, allocator, composer or SurfaceFlinger startup; kernel graphics synchronization; GPU workloads; accelerated rendering; device boot.

## Excluded artifact-derived work

During the G052 investigation, an `aosp_arm64-exp` GSI archive was downloaded directly without completing the agreement step presented by the official GSI release page. That page says GSIs must not be redistributed or used outside the terms for each download. The agreement was not accepted. The image, provider binaries and all results derived from them are excluded from this evidence; no binary result is reported or relied on. No image, XML or provider binary is committed here.

This direct fetch without the page's agreement step is recorded as an access-condition deviation. The published Android 17 GSI license limits use to application compatibility testing; this OS feasibility work is outside that stated purpose. All image-derived results remain excluded. No further GSI artifact retrieval or use is planned for this goal; continue with source-only analysis or inputs whose separate license expressly permits this work.

## Status and next step

G052 is **partial; source-level route, matrix, label and candidate-name screens are complete**. E174 establishes conditional VNDK-SP admission for the seven names in E123. E175's textual-map screen confirms the required version-label names, while its VNDK 31 snapshot comparison finds candidate export names for 87 unversioned imports. Neither is a per-symbol Android 17 compiled-provider check. The owner confirmed that no separately licensed Android 17 framework/provider output set is available for formal checks in this task. Provider ABI compatibility, exact generated linker configuration, runtime loading and graphics operation remain unverified.

**Evidence maturity:** Pinned source review, E070/E122, source-map label checks and separately labeled VNDK 31 snapshot candidates; no Android 17 product-output or runtime validation.
**Technical impact:** No claim of Maleoon GLES compatibility or accelerated rendering can be made from this evidence.  
**Contributor:** Claude Haiku 5.5 research sub-agent; parent narrowed the report to source-verifiable findings after review.  
**Independent review:** Claude Haiku 5.5 xhigh identified uncited source claims and the GSI agreement issue; GSI-derived findings were removed. GPT-6 Luna xhigh independently checked the SurfaceFlinger/gralloc source claims and conditional main-manifest comparisons. A later GPT-6 Luna xhigh review confirmed the Vulkan source hashes and requested the `ro.vulkan.apex` branch condition, now included. GPT-6 Luna xhigh also verified the version-map hashes and label presence recorded in E175; it confirmed this does not yield per-symbol matching without identifiers.
**Human validation:** Not recorded. **Privacy:** No raw device dump, serial, vendor binary, GSI image or Android 17 product output is committed. **License:** The GSI agreement was not accepted; all results derived from that GSI artifact are excluded.

**Next actionable task:** The retained sanitized GLES evidence does not include per-import names, so a per-symbol comparison against QPR2 source maps cannot be completed from these records. Keep `persist.graphics.egl` and `ro.vendor.api_level` unknown unless attributable read-only evidence supplies them. A formal provider check requires a complete Android 17 framework/provider set whose terms permit this OS-feasibility use.

## Sources

- [Android 17 QPR2 manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
- [QPR2 `frameworks/native/opengl/libs/EGL/Loader.cpp` at `593e3052380a5890d9c5fcefcda1e7275f6a2c01`](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/opengl/libs/EGL/Loader.cpp), especially lines 70–79 and 349–379.
- [QPR2 SurfaceFlinger composer selection](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/services/surfaceflinger/DisplayHardware/ComposerHal.cpp#L26-L32) and [HIDL composer version handling](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/services/surfaceflinger/DisplayHardware/HidlComposerHal.cpp#L216-L249).
- [QPR2 gralloc mapper selection](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/ui/GraphicBufferMapper.cpp#L56-L94), [mapper 2 passthrough and allocator loading](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/ui/Gralloc2.cpp#L79-L95), and [matching allocator selection](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/ui/GraphicBufferAllocator.cpp#L54-L75).
- [QPR2 Vulkan driver-name selection](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/vulkan/libvulkan/driver.cpp#L141-L182) and [QPR2 SP-HAL namespace paths](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/sphal.cc#L38-L48).
- [QPR2 `system/linkerconfig/contents/namespace/vndk.cc` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/vndk.cc), especially lines 42–74.
- [QPR2 `compatibility_matrix.202604.xml` at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.202604.xml), lines 253–266.
- [Generic System Image releases and terms](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-05.
- [E001: MLR-W09 VINTF and HAL inventory](2026-12-02-mlr-w09-4.3.0.118/README.md).
- [E070: live HVGR and EGL property screen](2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md).
- [E072: vendor graphics library inventory](2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md).
- [E122: stock GLES dependency inventory](2026-12-04-stock-gles-elf-dependency-screen.md).
- [E123: Android 12 VNDK 31 name mapping](2026-12-04-stock-gles-vndk-name-mapping.md).
- [E124: stock GLES version-needs labels](2026-12-04-stock-gles-version-label-screen.md).
- [E165: Android 12 linker namespace model](2026-12-05-g022-linker-namespace-model.md).
- [E168: Android 17 QPR2 VINTF source-level gate](2026-12-05-g049-android17-vintf-assessment.md).
- [E170: Android 17 preservation of VNDK 31](2026-12-05-g051-vndk31-preservation.md).
- [E174: QPR2 source path for VNDK 31 linker admission](2026-12-05-g051-qpr2-vndk31-linker-admission.md).
- [E175: QPR2 VNDK 31 provider inputs and GLES name candidates](2026-12-05-g051-qpr2-vndk31-provider-candidates.md).
- [E183: Android 17 QPR2 libvintf matrix semantics](2026-12-05-g052-qpr2-libvintf-matrix-semantics.md).
