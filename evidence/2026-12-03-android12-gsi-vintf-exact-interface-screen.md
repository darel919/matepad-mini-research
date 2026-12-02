# E043: Android 12 GSI VINTF exact-interface screen

**Capture date:** 2026-12-03

**Research question:** Does the pinned Android 12 GSI base framework manifest contain the exact interface/instance tuples required by the stock MLR-W09 device compatibility matrix?

**Scope:** Re-fetched the pinned AOSP XML as text, decoded it in memory, verified its SHA-256 against E012, and compared only the 11 E005 interface/instance tuples. No GSI image or device XML was downloaded or saved. No device command was run.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The source was AOSP Android 12 GSI's pinned [`system/libhidl/vintfdata/manifest.xml`](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/vintfdata/manifest.xml), already identified in E012. The decoded file SHA-256 matched E012: `1ca6a12db61ac9f03f2fb2fe4eeee3167a15d47dd078fe90625a06b7b5ff570f`.

**Observed:** Seven of E005's eleven required interface/instance tuples occur in this base manifest. Six declare the required HIDL version 1.0. `android.hidl.manager` declares the same `IServiceManager/default` tuple at version 1.2, while E005 requests version 1.0. The four absent tuples are `android.frameworks.gpucommon/IGpuCommon/gpucommon`, `android.hardware.configstore/ISurfaceFlingerConfigs/default`, `android.hidl.allocator/IAllocator/ashmem`, and `vendor.huawei.hardware.ai/IAiEngineService/default`.

| E005 requirement | Base GSI manifest observation |
|---|---|
| `android.frameworks.displayservice@1.0::IDisplayService/default` | Exact interface/instance at 1.0 |
| `android.frameworks.gpucommon@1.0::IGpuCommon/gpucommon` | Not present in this manifest |
| `android.frameworks.schedulerservice@1.0::ISchedulingPolicyService/default` | Exact interface/instance at 1.0 |
| `android.frameworks.sensorservice@1.0::ISensorManager/default` | Exact interface/instance at 1.0 |
| `android.hardware.configstore@1.0::ISurfaceFlingerConfigs/default` | Not present in this manifest |
| `android.hidl.allocator@1.0::IAllocator/ashmem` | Not present in this manifest |
| `android.hidl.manager@1.0::IServiceManager/default` | Exact interface/instance at 1.2 |
| `android.hidl.memory@1.0::IMapper/ashmem` | Exact interface/instance at 1.0 |
| `android.hidl.token@1.0::ITokenManager/default` | Exact interface/instance at 1.0 |
| `android.system.wifi.keystore@1.0::IKeystore/default` | Exact interface/instance at 1.0 |
| `vendor.huawei.hardware.ai@1.0::IAiEngineService/default` | Not present in this manifest |

**Inference:** The base framework manifest has seven exact interface/instance entries, with the HIDL manager version differing from the matrix's requested version. This is stronger than package-name presence alone, but it is not a compatibility verdict. Other system, system_ext, product, APEX or module-provided fragments may augment the assembled GSI manifest. A formal checker and the complete assembled inputs remain unavailable; E012/E018 document that ordinary access to the device's APEX VINTF directory was denied.

**Unknown:** Whether all required tuples exist in the final assembled GSI framework manifest; whether the 1.2 HIDL manager declaration satisfies the device matrix's 1.0 requirement under the exact Android 12 checker; formal `checkvintf` result; runtime compatibility or bootability.

**Not tested:** Full VINTF composition, `checkvintf`, GSI build, VTS/CTS, HAL startup or device changes.

## Retrieval notes

The browser reader could not open the pinned Gitiles file URL, as previously seen in E012. Direct HTTPS retrieval through Gitiles `?format=TEXT` succeeded; the base64 response was decoded and parsed in memory. Its SHA-256 matched E012's recorded value. No raw XML was retained. The Android 12 GSI base manifest is a partial source input, not the final framework VINTF object.
