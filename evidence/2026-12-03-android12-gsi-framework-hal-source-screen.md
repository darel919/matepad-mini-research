# E056: Android 12 framework HAL source screen

**Capture date:** 2026-12-03

**Research question:** Do the targeted Android 12 AOSP ConfigStore and GPU service modules, or the owner-supplied Huawei source tree, identify implementations for the optional E005 framework-side HAL tuples?

**Scope:** Read-only inspection of the Android 12 `platform/hardware/interfaces` and `platform/frameworks/native` release heads, plus a Gitiles `IGpuCommon` repository search across 11 pinned AOSP Android 12 repositories and a literal-token search of the extracted Huawei source tree. Inspected only the ConfigStore 1.1 default module and `frameworks/native/services/gpuservice`; this is not a full AOSP source closure. No product build, VINTF assembly, compatibility check or device query was run.

**Tools:** `git ls-remote`, curl 8.7.1, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The Android 12 [`configstore/1.1/default/Android.mk`](https://android.googlesource.com/platform/hardware/interfaces/+/4a8246e3757732cb787327c3f8ad5cbacf910d1e/configstore/1.1/default/Android.mk) marks `android.hardware.configstore@1.1-service` as a vendor module installed under `hw` and associates an init RC file. Its [`service RC`](https://android.googlesource.com/platform/hardware/interfaces/+/4a8246e3757732cb787327c3f8ad5cbacf910d1e/configstore/1.1/default/android.hardware.configstore%401.1-service.rc) launches it from `/vendor/bin/hw` and declares `ISurfaceFlingerConfigs/default` at versions 1.0 and 1.1. This module's build definition does not declare a module-provided VINTF fragment.

**External:** Android 12 [`frameworks/native/services/gpuservice/Android.bp`](https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/services/gpuservice/Android.bp) builds a `gpuservice` binary linked with `libbinder`. Its [`GpuService.cpp`](https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/services/gpuservice/GpuService.cpp#49) names that service `gpu`. This is not the `android.frameworks.gpucommon@1.0::IGpuCommon/gpucommon` tuple from E005.

**Observed:** The pinned `frameworks/native/services` tree contains `gpuservice/` but no `gpucommon/` directory. This is limited to that subtree; other AOSP repositories were not searched.

**Observed:** Gitiles exact-token searches for `IGpuCommon` returned no matches in all 11 pinned Android 12 repositories listed under Reproduction. This repository search does not inspect generated product output or untracked/prebuilt manifest inputs.

**Observed:** A fixed-string search of the owner-supplied extracted Huawei source tree, excluding `.git`, found no searchable text files containing `android.frameworks.gpucommon`, `IGpuCommon`, `ISurfaceFlingerConfigs` or `IAiEngineService`. It found one `hiaiserver` occurrence, in `kernel/platform_source/ai/drivers/npu/nkd/power_manager/npu_pm_framework.c`, in a comment about NPU server shared state. The search did not inspect source semantics beyond that occurrence or extract binary files.

**Inference:** The standard AOSP ConfigStore module is vendor-side and does not, through its inspected module definition, establish a framework VINTF fragment for the optional E005 ConfigStore tuple. The selected AOSP native GPU service is a Binder service named gpu, not the optional HIDL IGpuCommon/gpucommon tuple. The supplied Huawei source text does not provide a literal source link to the optional Huawei AI framework tuple. E100 later returns COMPATIBLE for the app-testing image and the captured vendor/ODM inputs; this does not establish runtime dependencies.

**Unknown:** Whether another selected system module, generated file, APEX or prebuilt contributes any declaration to the signed compliance-GSI framework manifest; runtime dependencies and behavior.

**Not tested:** Full AOSP source search or dependency closure, product build, manifest assembly, `checkvintf`, VTS/CTS, HAL startup or device changes.

## Reproduction

The Android 12 branch heads were pinned on 2026-12-03 with `git ls-remote`. Gitiles `+grep/<commit>/?s=IGpuCommon` returned `No matches.` for each repository below:

| Repository | Pinned commit |
|---|---|
| [`platform/frameworks/native`](https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/) | `3e846409f064570d19769748a3050882c29fa999` |
| [`platform/hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/4a8246e3757732cb787327c3f8ad5cbacf910d1e/) | `4a8246e3757732cb787327c3f8ad5cbacf910d1e` |
| [`platform/frameworks/base`](https://android.googlesource.com/platform/frameworks/base/+/c53e71dc397de7486c9a8899f71598c3c3a18d44/) | `c53e71dc397de7486c9a8899f71598c3c3a18d44` |
| [`platform/frameworks/av`](https://android.googlesource.com/platform/frameworks/av/+/28c005633b2b3867d403ee0ceb8fded4b319e3ad/) | `28c005633b2b3867d403ee0ceb8fded4b319e3ad` |
| [`platform/system/libhidl`](https://android.googlesource.com/platform/system/libhidl/+/ef7cca7d56ab4763602de2185926ccff406a900a/) | `ef7cca7d56ab4763602de2185926ccff406a900a` |
| [`platform/hardware/google/interfaces`](https://android.googlesource.com/platform/hardware/google/interfaces/+/b958d9a6a22b32dd77c9746ec13b641f47ff3ffe/) | `b958d9a6a22b32dd77c9746ec13b641f47ff3ffe` |
| [`platform/system/core`](https://android.googlesource.com/platform/system/core/+/1d37c4499249b17f143df12cebc5ee9ea3600ce3/) | `1d37c4499249b17f143df12cebc5ee9ea3600ce3` |
| [`platform/build`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/) | `53d8aa9e906bf1ac5e7ca942a8965cbc48550960` |
| [`device/generic/goldfish`](https://android.googlesource.com/device/generic/goldfish/+/023d7295d2741749116c13ce483368367d5a4edc/) | `023d7295d2741749116c13ce483368367d5a4edc` |
| [`device/generic/common`](https://android.googlesource.com/device/generic/common/+/d8bfa6443bc4deb959fb4da506c38ea714b9bdf9/) | `d8bfa6443bc4deb959fb4da506c38ea714b9bdf9` |
| [`device/generic/goldfish-opengl`](https://android.googlesource.com/device/generic/goldfish-opengl/+/b3fa9ca2991d6003b2274a98c9bc28ed9180e0a0/) | `b3fa9ca2991d6003b2274a98c9bc28ed9180e0a0` |

The four source files linked above were read from their pinned commits through Gitiles `?format=TEXT` and inspected in memory. The `frameworks/native/services` entry list was read through Gitiles `?format=JSON`. An initial request for a presumed ConfigStore `Android.bp` returned HTTP 404; the directory listing showed that this branch uses `Android.mk`, which was then inspected. The browser reader also could not open the pinned Gitiles URLs; direct Gitiles retrieval succeeded. These failed retrieval attempts contribute no source-negative finding. The extracted-tree search used fixed-string `rg -l --hidden --no-ignore -g '!**/.git/**'` queries for the five tokens listed above; only match counts and the single `hiaiserver` source location were retained. No source copies were added to this repository.
