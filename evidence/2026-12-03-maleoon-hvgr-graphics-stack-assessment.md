# E103: Maleoon 910 and HVGR graphics-stack assessment

**Capture date:** 2026-12-03

**Goal:** G007, graphics-stack compatibility.

**Research question:** Do the available source, VINTF and runtime records support reuse of the stock Huawei graphics implementation under an Android 12 GSI, and which dependencies remain unverified?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android API 31, VNDK 31, ARM64.

**Scope:** Read-only synthesis of E003, E070-E076 and E087, a source-text review of the supplied Huawei kernel tree, one identity-guarded ADB listing of `/vendor/lib64/egl` and `/vendor/lib/egl`, and public Android/Khronos documentation. The ADB serial and unfiltered directory output were discarded. No graphics binary was read, downloaded or executed. No device state changed.

**Tools and review:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, Git 2.54.0, curl 8.7.1, macOS 27.2.1. Primary researcher: Codex GPT-6-luna (max). A second GPT-6-luna (max) agent independently audited the source and evidence. No human review was recorded.

## Kernel driver and platform evidence

**Observed:** E070 records `CONFIG_HVGR_V2XX=y`, `CONFIG_HVGR_PLATFORM_NAME="p0000301"` and `ro.hardware.vulkan=hvgr_v200` on the tablet. The candidate `merge_charlotte_defconfig` has the same selected values. In the supplied tree, `kernel/drivers/gpu/hisi/kmd/Kbuild` maps `CONFIG_HVGR_V2XX` to `HVGR_V200`, sets `CHIP_VER_DIR=hvgr_v200`, and builds the `hvgr_kmd_v2xx` composite object. The KMD build joins device-management, power-management, memory, scheduling, utility, diagnostics, platform and external-interface source groups.

The platform Kbuild selects SMC and FFA communication sources and platform map, reset, ECC, command-queue and memory sources for `p0000301`. The checked source text does not map this selector to MLR-W09 or to a named GPU IP. The KMD Kbuild sets `HVGR_RELEASE_NAME` to `B265` and labels it as the version string returned to userspace through an ioctl.

**Observed:** E071 records SurfaceFlinger's stock renderer string as `HUAWEI, Maleoon 910, OpenGL ES 3.2 B265…`. E070 records the live `hvgr_v200` property and active HVGR v2xx config. The candidate Kbuild's B265 value matches the visible renderer prefix.

**Inference:** The runtime driver selector, kernel configuration, source-selected v2xx family and B265 release string form a strong platform-family correlation. They do not identify the physical GPU IP, prove that the supplied source is the exact firmware `.118` revision, or prove a compatible userspace/kernel pair under another system.

**External:** Khronos's public conformance registry lists a Maleoon 910 entry with Vulkan CTS 1.3.4.1, product `Maleoon 910`, CPU `Kirin 9000S`, OS `HarmonyOS 4.0` and a 2024-02-28 submission date. This records conformance for that listed configuration. It does not establish the same driver, SoC variant, firmware or test result on this MLR-W09.

## Graphics component inventory

| Layer | Observed component or contract | Evidence and limit |
|---|---|---|
| Kernel GPU driver | HVGR v2xx selector; `hvgr_v200` chip directory; platform selector `p0000301`; B265 release string | E070/E071 and the candidate source Kbuild. The exact firmware source revision and GPU IP are unknown. |
| EGL/GLES | `libGLES_v200.so` appears in both `/vendor/lib64/egl` and `/vendor/lib/egl` | New guarded read-only `ls -1` queries on 2026-12-03. The collector retained matching basenames only; no binary content or load state was read. |
| Vulkan | `vulkan.hvgr_v200.so` appears in both `/vendor/lib64/hw` and `/vendor/lib/hw` | E072 records filenames and file sizes only. E074 traces the Android 12 loader's property-derived name and `sphal` loading path; ordinary-shell process-map reads were denied. |
| Gralloc | `gralloc.Kirin9010B.so` and `gralloc.default.so` | E072 records filenames in the vendor hardware-library directories. No module mapping or buffer operation was tested. |
| Hardware composer | `hwcomposer.Kirin9010B.so`; vendor VINTF declares `IComposer@2.4/default` | E001/E072 record declarations and names. No module-to-service mapping or composition operation was tested. |
| Huawei graphics extensions | VINTF declares `IHwcInterface@1.3/default` and other Huawei display services | E001/E101 show declarations, not whether AOSP SurfaceFlinger calls them or which features depend on them. |
| Allocator and mapper | Vendor VINTF declares `IAllocator@2.0/default` and passthrough `IMapper@2.1/default` | E001 records declarations. E100's pass covers VINTF metadata only and does not prove runtime buffer allocation. |

**Observed:** The guarded EGL-directory query matched the connected MLR-W09 model, device and firmware before listing either directory. Both `ls` commands exited 0. The in-memory filter retained `libGLES_v200.so` in each directory. Other names and raw output were discarded. No EGL-named basename matched the filter; this does not mean the implementation lacks EGL entry points.

**External:** The pinned Android 12 `frameworks/native` EGL loader first tries GLES driver names derived from `ro.hardware.egl` and `ro.board.platform`, then unsuffixed names, and then its legacy suffixed-library search. The source describes the combined form `libGLES_<suffix>.so`. E070 records an empty `ro.hardware.egl` and `ro.board.platform=Kirin9010B`; `libGLES_v200.so` fits the loader's legacy combined-library pattern, but the loader's actual selection was not observed.

## Candidate Android 12 graphics path

```mermaid
flowchart LR
  Framework["Android 12 apps and SurfaceFlinger"]
  GL["System EGL/GLES loader"]
  GLES["Vendor libGLES_v200.so<br/>candidate SP-HAL"]
  VK["System libvulkan"]
  VKHAL["vulkan.hvgr_v200.so<br/>candidate SP-HAL"]
  GRALLOC["Allocator/mapper HALs<br/>gralloc.Kirin9010B.so candidate"]
  COMP["IComposer@2.4/default<br/>hwcomposer.Kirin9010B.so candidate"]
  PRIVATE["Huawei IHwcInterface and display extensions<br/>caller unknown"]
  KMD["HVGR v2xx kernel driver family<br/>p0000301 / hvgr_v200"]
  Framework --> GL
  GL -. "sphal load path; runtime load unknown" .-> GLES
  Framework --> VK
  VK -. "property name and search path match; load unknown" .-> VKHAL
  Framework --> GRALLOC
  Framework --> COMP
  COMP -. "private extension use unknown" .-> PRIVATE
  GLES -. "binary dependency and ioctl path unknown" .-> KMD
  VKHAL -. "binary dependency and ioctl path unknown" .-> KMD
```

**External:** AOSP places vendor EGL/GLES and Vulkan drivers in the `sphal` Same-Process HAL category. The approved SP-HAL names include `libGLES*`, `libEGL*` and `vulkan.*`; these drivers must depend on LL-NDK and VNDK-SP libraries. AOSP's Android 12 GSI Vulkan loader selects `libvulkan` and calls `android_load_sphal_library`. E076 records `/vendor/${LIB}/egl` and `/vendor/${LIB}/hw` in both the stock `sphal` linker settings and the pinned Android 12 GSI namespace generator.

**External:** AOSP's SurfaceFlinger/HWC contract uses the Composer HAL for display composition. The standard HWC path also relies on graphics buffers and gralloc allocator/mapper interfaces. E001 declares the standard composer, mapper and allocator endpoints; E100 reports a VINTF pass for the separate `aosp_arm64-exp` app-testing image against captured device metadata. That pass does not demonstrate service startup, vendor library loading, buffer-format compatibility or composition.

## ABI and compatibility assessment

**Observed:** The device vendor reports VNDK 31 and Android API 31. E074/E076 establish matching AOSP Android 12 loader names and vendor search directories for Vulkan. The `libGLES_v200.so` basename matches Android 12's documented legacy combined-GLES naming pattern. These are source and metadata matches, not runtime load results.

**Observed:** A bounded offline scan of the supplied source tree found zero `.so` files under its `vendor` directory. No matching proprietary graphics blob was available in the research checkout for static ELF inspection. No vendor ELF header, `DT_NEEDED` list, symbol-version requirement, exported symbol set or licensing metadata was collected.

**Inference:** Reusing the stock graphics implementation is technically plausible as an Android 12 research candidate. The device and system share the Android 12/VNDK 31 baseline, the standard interfaces are declared, and AOSP provides a `sphal` path whose filenames and directories fit the listed vendor GLES/Vulkan components. Hardware acceleration remains unproven because binary dependencies, driver load success, HWC/gralloc behavior and graphics workloads were not checked under an Android 12 GSI.

The stock standard HWC, allocator and mapper interfaces are the appropriate first compatibility boundary. The declared Huawei `IHwcInterface` and other display extensions remain unresolved. Current evidence does not support treating them as mandatory for AOSP boot or display, nor does it prove they are unused by important HarmonyOS features.

**External:** A bounded first-party Mesa search found no source establishing a Maleoon/HVGR driver. The unauthenticated Mesa GitLab blob-search API returned HTTP 401 for `Maleoon`, `HVGR` and `hvgr_v200`. This search limit does not prove that Mesa lacks support. E087's pinned PHH/TrebleDroid screen likewise found no Kirin 9010B/Maleoon 910 adaptation in its inspected Android 12 files.

## Bring-up prerequisites and open questions

- Obtain a lawfully available, provenance-recorded graphics library set before static ELF inspection. Map each `DT_NEEDED` dependency and imported symbol to Android 12 LL-NDK/VNDK-SP surfaces and check ELF class, machine and SONAME without executing the blobs.
- Use an exact candidate system image and its complete VINTF inputs for `checkvintf`. E100 only covers `aosp_arm64-exp`; the signed compliance target remains unresolved.
- Confirm EGL/GLES and Vulkan library loading in the intended linker namespaces, then test the standard composer, allocator and mapper paths on suitable test hardware after a verified recovery plan and explicit authorization.
- Determine whether Huawei display extensions have AOSP framework callers or affect panel modes, color, refresh rate, protected buffers or power behavior. Available declarations do not answer those questions.
- Test buffer formats, synchronization fences, display composition, Vulkan API behavior and GLES workloads before making any hardware-acceleration claim.

**Unknown:** Physical GPU IP and microarchitecture; exact `.118` kernel source correspondence; proprietary userspace ELF dependencies and licenses; the loaded GLES/Vulkan paths; composer/gralloc startup and buffer behavior; Huawei private-extension callers; hardware acceleration on any Android 12 system; and Mesa support beyond the bounded search.

**Not tested:** ELF inspection, graphics library execution, Vulkan enumeration, GLES/Vulkan workload, dEQP, VTS/CTS, GSI boot, graphics service startup on a candidate system, or any device state change.

## Reproduction and sources

The new device query used `adb devices`, checked `ro.product.model`, `ro.product.device`, `ro.build.display.id` and `ro.build.version.incremental` against E070, then ran the following commands with the serial held in memory only:

```sh
adb -s <private-serial> shell ls -1 /vendor/lib64/egl
adb -s <private-serial> shell ls -1 /vendor/lib/egl
```

The collector retained only names matching EGL/GLES/Vulkan/GPU terms. Both queries returned exit 0; only `libGLES_v200.so` from each directory was retained in the report. The source-tree scan read Kbuild and defconfig text; it did not run build scripts or inspect binary contents. The GitLab blob-search requests returned HTTP 401 and were not retried with credentials.

- [AOSP graphics architecture](https://source.android.com/docs/core/graphics/architecture), accessed 2026-12-03.
- [AOSP Hardware Composer HAL](https://source.android.com/docs/core/graphics/implement-hwc), accessed 2026-12-03.
- [AOSP BufferQueue and gralloc](https://source.android.com/docs/core/graphics/arch-bq-gralloc), accessed 2026-12-03.
- [AOSP VNDK/SP-HAL](https://source.android.com/docs/core/architecture/vndk) and [linker namespaces](https://source.android.com/docs/core/architecture/vndk/linker-namespace), accessed 2026-12-03.
- [Android 12 EGL loader](https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/opengl/libs/EGL/Loader.cpp), pinned `android12-release` head, accessed 2026-12-03.
- Android 12 GSI [Vulkan loader](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/vulkan/libvulkan/driver.cpp) and [linker `sphal` generator](https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/sphal.cc), recorded in E074/E076.
- [Khronos conformant products](https://www.khronos.org/conformance/adopters/conformant-products), accessed 2026-12-03.
- Existing evidence: [E001 manifest inventory](2026-12-02-mlr-w09-4.3.0.118/README.md), [E003 source-tree inventory](2026-12-02-huawei-source-tree.md), [E070](2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md), [E071](2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md), [E072](2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md), [E073](2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md), [E074](2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md), [E076](2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md), [E087](2026-12-03-phh-android12-huawei-workaround-screen.md), [E100](2026-12-03-android12-checkvintf-offline-result.md) and [E101](2026-12-03-huawei-framework-dependency-assessment.md).

**Privacy and safety:** No serial, raw command output, binary, personal path or device data was added. No Huawei contact, source build, binary execution or device state change occurred.
