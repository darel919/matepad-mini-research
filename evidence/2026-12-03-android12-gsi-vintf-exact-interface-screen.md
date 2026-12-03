# E043: Android 12 GSI VINTF exact-interface screen

**Capture date:** 2026-12-03

**Research question:** Does the pinned Android 12 GSI base framework manifest contain the exact interface/instance tuples required by the stock MLR-W09 device compatibility matrix?

**Scope:** Re-fetched the pinned AOSP XML as text, decoded it in memory, verified its SHA-256 against E012, and compared only the 11 E005 interface/instance tuples. No GSI image or device XML was downloaded or saved. No device command was run.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The source was AOSP Android 12 GSI's pinned [`system/libhidl/vintfdata/manifest.xml`](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/vintfdata/manifest.xml), already identified in E012. The decoded file SHA-256 matched E012: `1ca6a12db61ac9f03f2fb2fe4eeee3167a15d47dd078fe90625a06b7b5ff570f`.

**Observed:** Seven of E005's eleven interface/instance tuples occur in this base manifest. E005 has eight mandatory and three optional entries after the E100 correction. The base manifest declares seven mandatory tuples; the mandatory allocator tuple is supplied by a separate product-selected fragment identified in E054/E057. It also omits the three optional tuples: `android.frameworks.gpucommon/IGpuCommon/gpucommon`, `android.hardware.configstore/ISurfaceFlingerConfigs/default`, and `vendor.huawei.hardware.ai/IAiEngineService/default`. `android.hidl.manager` declares the same `IServiceManager/default` tuple at version 1.2, while E005 requests version 1.0.

| E005 matrix entry | Optional | Base GSI manifest observation |
|---|---|---|
| `android.frameworks.displayservice@1.0::IDisplayService/default` | No | Exact interface/instance at 1.0 |
| `android.frameworks.gpucommon@1.0::IGpuCommon/gpucommon` | Yes | Not present in this manifest |
| `android.frameworks.schedulerservice@1.0::ISchedulingPolicyService/default` | No | Exact interface/instance at 1.0 |
| `android.frameworks.sensorservice@1.0::ISensorManager/default` | No | Exact interface/instance at 1.0 |
| `android.hardware.configstore@1.0::ISurfaceFlingerConfigs/default` | Yes | Not present in this manifest |
| `android.hidl.allocator@1.0::IAllocator/ashmem` | No | Not present in this manifest; added by selected fragment |
| `android.hidl.manager@1.0::IServiceManager/default` | No | Exact interface/instance at 1.2 |
| `android.hidl.memory@1.0::IMapper/ashmem` | No | Exact interface/instance at 1.0 |
| `android.hidl.token@1.0::ITokenManager/default` | No | Exact interface/instance at 1.0 |
| `android.system.wifi.keystore@1.0::IKeystore/default` | No | Exact interface/instance at 1.0 |
| `vendor.huawei.hardware.ai@1.0::IAiEngineService/default` | Yes | Not present in this manifest |

**External:** AOSP `platform/system/libvintf` Android 12 release head resolved to commit `9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4`. Its [`VersionRange::supportedBy`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/include/vintf/VersionRange.h#58) accepts a provided version when its major matches and its minor is at least the requirement's minimum. [`MatrixInstance::isSatisfiedBy`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/MatrixInstance.cpp#73) additionally requires the package, interface and instance to match. [`MatrixHal::isCompatible`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/MatrixHal.cpp#127) applies that rule to required matrix entries; [`HalManifest::checkIncompatibleHals`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/HalManifest.cpp#243) compares them with manifest-provided instances, and [`VintfObject::checkCompatibility`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/VintfObject.cpp#613) checks the framework manifest against the device compatibility matrix. Thus, for the identical `android.hidl.manager::IServiceManager/default` tuple, the base-manifest 1.2 declaration satisfies E005's 1.0 requirement under this Android 12 libvintf rule.

**Inference:** Seven mandatory tuples occur in this base framework manifest. The manager's 1.2 declaration is compatible with the matrix's 1.0 requirement under the pinned Android 12 libvintf semantics; the version difference alone is not a mismatch. The allocator mandatory tuple is added by a selected module fragment. The three other omissions are optional in E005. E100 formally checks a separate aosp_arm64-exp app-testing image and returns compatible, but does not provide a result for the signed compliance GSI.

**Unknown:** Whether the signed compliance GSI is publicly available and its final assembled manifest; runtime compatibility or bootability.

**Not tested:** Full VINTF composition, `checkvintf`, GSI build, VTS/CTS, HAL startup or device changes.

## Retrieval notes

The browser reader could not open the pinned Gitiles file URL, as previously seen in E012. Direct HTTPS retrieval through Gitiles `?format=TEXT` succeeded; the base64 response was decoded and parsed in memory. Its SHA-256 matched E012's recorded value. The libvintf release head was pinned with `git ls-remote`; source files were streamed from Gitiles `?format=TEXT` and inspected without retaining copies. No raw XML was retained. The Android 12 GSI base manifest is a partial source input, not the final framework VINTF object.
