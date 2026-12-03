# E057: Android 12 `gsi_arm64` product closure

**Capture date:** 2026-12-03

**Research question:** Does the Android 12 GSI compliance target select the allocator service module whose framework fragment matches one of E005's tuples missing from E043's base manifest?

**Target context:** AOSP guidance identifies `gsi_arm64` as the Android 12 GSI target for compliance testing on devices that launched with Android 12; `aosp_arm64` remains an app-developer target. The MLR-W09 baseline reports Android 12, but its original launch OS has not been established. E049 and E054 inspect `aosp_arm64`; this evidence traces the separate `gsi_arm64` target.

**Scope:** Read-only inspection of the `android12-gsi` product definition, its mapped product inheritance in `platform/build`, the allocator and ConfigStore modules, the allocator fragment, and repository-scoped Gitiles searches for `IGpuCommon` and `IAiEngineService`. Sources were pinned to the commits below. No image was downloaded or built. No VINTF assembly, compatibility check or device query was run.

**Tools:** `git ls-remote`, curl 8.7.1, Python 3.14.4, Gitiles `?format=TEXT` and `?format=JSON`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** AOSP's [GSI guidance](https://source.android.com/docs/core/tests/vts/gsi), accessed 2026-12-03, says Android 12 devices use `gsi_arm64` for compliance testing and describes `aosp_arm64` as the app-developer target. It documents the Android 12 `android12-gsi` branch and the `gsi_arm64-userdebug` build target.

**Observed:** The pinned [`device/generic/common/gsi_arm64.mk`](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/gsi_arm64.mk) inherits `generic_system.mk`, `gsi_system_ext.mk`, `gsi_product.mk`, `target/board/generic_arm64/device.mk` and `gsi_release.mk`. On the pinned Android 12 GSI build branch, `generic_system.mk` inherits `handheld_system.mk`, which inherits `media_system.mk`, which inherits `base_system.mk`. `base_system.mk` includes `android.hidl.allocator@1.0-service` in `PRODUCT_PACKAGES`.

**External:** At the pinned Android 12 GSI commit, the [`android.hidl.allocator@1.0-service` module](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/transport/allocator/1.0/default/Android.bp) declares the [`android.hidl.allocator@1.0-service.xml` fragment](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/transport/allocator/1.0/default/android.hidl.allocator%401.0-service.xml). The fragment is type `framework` and provides `android.hidl.allocator@1.0::IAllocator/ashmem`, matching E005's package, interface, instance and version.

**External:** The pinned [`android.hardware.configstore@1.1-service` module](https://android.googlesource.com/platform/hardware/interfaces/+/5e6ff99ba25f0cab939d9a66f47f0507355de083/configstore/1.1/default/Android.mk) sets `LOCAL_VENDOR_MODULE := true`, installs under the vendor `hw` directory and uses a vendor init RC file. The [RC file](https://android.googlesource.com/platform/hardware/interfaces/+/5e6ff99ba25f0cab939d9a66f47f0507355de083/configstore/1.1/default/android.hardware.configstore%401.1-service.rc) launches it from `/vendor/bin/hw` and registers `ISurfaceFlingerConfigs/default` at 1.0 and 1.1. The inspected module definition contains no framework VINTF fragment declaration.

**Observed:** A mapped recursive screen fetched 24 product-inheritance makefiles from the pinned `device/generic/common`, `platform/build` and `platform/frameworks/base` trees with zero retrieval or decode errors. Among the searched E005 tuple tokens, only `android.hidl.allocator@1.0-service` appeared in that set. Eleven external, vendor/Google or WebView inheritance paths fell outside the mapped trees, so their package declarations and dependencies remain unverified.

**Observed:** Gitiles exact-token searches for `IGpuCommon` and `IAiEngineService` returned no matches in all 11 pinned Android 12 GSI repositories listed under Reproduction. These searches do not cover generated output or prebuilt manifests.

**Inference:** The `gsi_arm64` product inputs select a module with the exact framework VINTF fragment for E005's mandatory allocator requirement. This makes the allocator an eighth mandatory tuple beyond E043's seven base-manifest entries. The three other absent E005 entries are optional. The inspected ConfigStore service is vendor-side and contributes no module-provided framework fragment; the source searches identify no `IGpuCommon` or Huawei AI implementation in the 11 pinned repositories. E100's formal pass is for the separate aosp_arm64-exp app-testing image, not this compliance product.

**Unknown:** Whether the complete signed target build retains and assembles the allocator fragment, whether the signed compliance image is publicly available, runtime compatibility, and whether this compliance target is the appropriate profile based on the device's original launch OS.

**Not tested at this capture:** Full product dependency resolution, compliance-GSI build or download, signed manifest assembly, compliance-target `checkvintf`, VTS/CTS, HAL startup, bootability or device changes. E100 later runs `checkvintf` only against the app-testing image.

## Reproduction

The `android12-gsi` branch heads were pinned on 2026-12-03 with `git ls-remote`. Gitiles exact-token searches used `+grep/<commit>/?s=IGpuCommon` and `+grep/<commit>/?s=IAiEngineService`; both returned `No matches.` for each repository:

| Repository | Pinned commit |
|---|---|
| [`platform/frameworks/native`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/) | `db54eb4ef04bff58617216e29f29b1325db31a28` |
| [`platform/hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/5e6ff99ba25f0cab939d9a66f47f0507355de083/) | `5e6ff99ba25f0cab939d9a66f47f0507355de083` |
| [`platform/frameworks/base`](https://android.googlesource.com/platform/frameworks/base/+/0094beef9e19dfb673a94a6b94a125efb225214d/) | `0094beef9e19dfb673a94a6b94a125efb225214d` |
| [`platform/frameworks/av`](https://android.googlesource.com/platform/frameworks/av/+/40d3aeea11af7ee82ca65436651f5931aa061d6f/) | `40d3aeea11af7ee82ca65436651f5931aa061d6f` |
| [`platform/system/libhidl`](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/) | `7f947ef822519090512dfa0873241e30872fd85a` |
| [`platform/hardware/google/interfaces`](https://android.googlesource.com/platform/hardware/google/interfaces/+/7edbceaa98fb74be5cf082db16d71145bbe7c25e/) | `7edbceaa98fb74be5cf082db16d71145bbe7c25e` |
| [`platform/system/core`](https://android.googlesource.com/platform/system/core/+/35285bfbf02f01d87aa56f3fbf96d95454caf040/) | `35285bfbf02f01d87aa56f3fbf96d95454caf040` |
| [`platform/build`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/) | `2de240b4f5a795f8f9de14888826c5044d2b9e46` |
| [`device/generic/goldfish`](https://android.googlesource.com/device/generic/goldfish/+/260e05d375061f3866c7d88f2c03e4da84036755/) | `260e05d375061f3866c7d88f2c03e4da84036755` |
| [`device/generic/common`](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/) | `aaf7eee017a557e1af46651f7237cf0746724544` |
| [`device/generic/goldfish-opengl`](https://android.googlesource.com/device/generic/goldfish-opengl/+/ef1fcb806a5ff67184847ad01db691db7f34d944/) | `ef1fcb806a5ff67184847ad01db691db7f34d944` |

The product inheritance screen started at `device/generic/common/gsi_arm64.mk` and followed literal `inherit-product` paths in memory. It searched for the allocator service, ConfigStore service names, `gpucommon`/`IGpuCommon` and Huawei AI HAL tokens. An initial collector mishandled the nested `$(SRC_TARGET_DIR)` make variable and attempted one invalid path; a corrected parser fetched 24 files with no retrieval errors. The invalid request contributes no finding. Eleven paths outside the mapped repositories were counted but not fetched. All source text was decoded and inspected in memory; no copies were added to this repository.

## Target variant clarification

AOSP's compliance table identifies the signed Android 12 target as `gsi_arm64-user`. The same GSI guide also lists `gsi_arm64-userdebug` as a build variant and uses it in a source-build example; the userdebug variant is not the signed compliance target. E061 reports `ro.product.first_api_level=31` on a guarded MLR-W09 target, supporting the Android 12 profile. E058's status JSON lists neither variant, which does not establish prebuilt availability outside that response. The product inheritance traced above is the `gsi_arm64` product closure and does not establish a built image or final VINTF manifest.
