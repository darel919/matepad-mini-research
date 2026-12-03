# E014: Runtime VINTF and HIDL listing

**Capture date:** 2026-12-02

**Research question:** Does the running MLR-W09 expose the exact HIDL instances declared mandatory by its vendor compatibility matrix?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. Before each query, exactly one ADB target was ready and the model/device/build properties matched. Serial and process IDs were not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Ran the preinstalled `lshal` service listing and its VINTF-manifest listing mode. Output was filtered in memory for E005 package names and instances. No elevated query or device state change.

**Tools:** ADB 1.0.41 (platform-tools 37.0.1-15733141), Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

E005 records 11 framework-matrix entries: eight mandatory and three optional, as corrected in E100. In the ordinary `lshal` service listing, 8 corresponding package/interface/instance entries carried both `DC` and `FM` tags. Three did not show a matching framework-manifest entry:

| E005 matrix entry | Optional | Runtime `lshal` observation |
|---|---|---|
| `android.frameworks.displayservice@1.0::IDisplayService/default` | No | `DC,FM` |
| `android.frameworks.gpucommon@1.0::IGpuCommon/gpucommon` | Yes | No matching service/manifest row |
| `android.frameworks.schedulerservice@1.0::ISchedulingPolicyService/default` | No | `DC,FM` |
| `android.frameworks.sensorservice@1.0::ISensorManager/default` | No | `DC,FM` |
| `android.hardware.configstore@1.0::ISurfaceFlingerConfigs/default` | Yes | `DM,DC`; no `FM` tag |
| `android.hidl.allocator@1.0::IAllocator/ashmem` | No | `DC,FM` |
| `android.hidl.manager@1.0::IServiceManager/default` | No | `DC,FM` |
| `android.hidl.memory@1.0::IMapper/ashmem` | No | `DC,FM` |
| `android.hidl.token@1.0::ITokenManager/default` | No | `DC,FM` |
| `android.system.wifi.keystore@1.0::IKeystore/default` | No | `DC,FM` |
| `vendor.huawei.hardware.ai@1.0::IAiEngineService/default` | Yes | No exact instance; AI `hiaiserver` rows carry `DM` only |

`adb exec-out lshal --types=vintf` exited 0. The filtered manifest listing included 12 entries among E005 package names, including `vendor.huawei.hardware.ai@1.0`–`1.3::IAiEngineService/hiaiserver`, but no `IAiEngineService/default`. Android 12 GSI `lshal` source shows this mode enumerates HIDL instances from both device and framework manifests.

AOSP defines the four tags as `DM` device manifest, `DC` device compatibility matrix, `FM` framework manifest, and `FC` framework compatibility matrix. The tags identify which VINTF object declares an instance; they are not themselves a compatibility verdict.

**Inference (corrected by E100):** The three entries without `FM` tags are optional in the E005 device matrix, so their absence does not establish a VINTF incompatibility. The vendor manifest's ConfigStore 1.2 and Huawei AI `hiaiserver` declarations are vendor-side entries; they differ from the optional framework-side tuples. E100's formal `checkvintf` run passes for the separate Android 12 app-testing image with these vendor/ODM inputs. It does not validate the currently running HarmonyOS framework or runtime behavior.

At E014 capture, `checkvintf` was not found in the ordinary ADB shell PATH or host PATH. E100 later records the formal check against an app-testing image, not the currently running HarmonyOS framework. `lshal` emitted process-information warnings for some services under ordinary shell permissions; no elevation was attempted. The warnings do not negate the listed service names.

## Reproduction notes

Commands were run only after verifying the single target and its exact model/device/build properties:

```sh
adb shell command -v lshal
adb exec-out lshal
adb exec-out lshal --types=vintf
adb shell command -v checkvintf
```

Sanitized results:

```text
lshal path: /system/bin/lshal
lshal exit: 0
lshal --types=vintf exit: 0
vendor.huawei.hardware.ai@1.0::IAiEngineService/hiaiserver — listed
vendor.huawei.hardware.ai@1.1::IAiEngineService/hiaiserver — listed
vendor.huawei.hardware.ai@1.2::IAiEngineService/hiaiserver — listed
vendor.huawei.hardware.ai@1.3::IAiEngineService/hiaiserver — listed
vendor.huawei.hardware.ai@1.0::IAiEngineService/default — not listed
checkvintf — not found in PATH
```

No raw lshal output, process IDs, or full service inventory was saved.

An attempted combined `lshal --types=vintf --vintf` query returned a table of VINTF tags without parseable interface rows in the captured output; it was not used for the instance conclusion. The simpler `--types=vintf` listing and the default service listing provided the filtered instances.

## External references

- Android 12 GSI `lshal` source pinned to `platform/frameworks/native` commit `db54eb4ef04bff58617216e29f29b1325db31a28`: [ListCommand.cpp](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/cmds/lshal/ListCommand.cpp) enumerates device and framework manifest HIDL instances and documents the VINTF tags; [TableEntry.cpp](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/cmds/lshal/TableEntry.cpp) maps the tags.
- [AOSP VINTF matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules), accessed 2026-12-02, require both matrix/manifest pairs to match and treat required instances as separate requirements.
