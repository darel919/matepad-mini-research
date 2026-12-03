# E018: Runtime VINTF XML inventory

**Capture date:** 2026-12-02

**Research question:** Do the readable runtime VINTF XML files clarify the E014 framework-manifest gaps, and is a formal checker already available on the host or tablet?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready ADB target and the exact model/device/build properties were checked before reading files; the serial was not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Listed standard VINTF directories and read XML from `/vendor/etc/vintf`, `/odm/etc/vintf`, `/system/etc/vintf` and `/system_ext/etc/vintf`. XML was parsed in memory; no raw manifests were saved. `/product/etc/vintf` was not present. The earlier E014 `lshal --types=vintf` result remains the runtime-wide manifest listing. No elevated access, file writes, device state changes or tool installations.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The directory listing found 16 readable XML files in the four standard partition VINTF locations. All 16 parsed successfully. An initial `find` across several possible directories returned no paths and exit status 1; the follow-up listed each known directory separately. Its cause was not established.

**Observed:** The vendor device manifest declares `android.hardware.configstore@1.2::ISurfaceFlingerConfigs/default`. It declares Huawei AI as `vendor.huawei.hardware.ai@1.3::IAiEngineService/hiaiserver`, plus `vendor.huawei.hardware.ai@2.1` services `IAIService_hidl/hiaiserver_v2` and `IModelManagerService_hidl/hiaiserver_modelmanager`. It does not declare an `IAiEngineService/default` implementation; E005's device matrix expects that framework-side instance.

**Observed:** The framework manifest XML under `/system/etc/vintf` declares displayservice, schedulerservice, sensorservice, HIDL manager, HIDL memory, HIDL token and Wi-Fi keystore among the E005 names. The full E014 `lshal --types=vintf` listing independently reported the other relevant framework-manifest outcomes: no `gpucommon` row, and `configstore` and Huawei AI without an `FM` tag. E005 marks those three framework-side entries optional.

**Inference:** The XML inventory corroborates E014's absence of `gpucommon`, `configstore` and Huawei AI framework-manifest entries. AOSP pairs the framework manifest with the device compatibility matrix, but these three E005 entries are optional. The vendor's ConfigStore and `IAiEngineService/hiaiserver` declarations are device-side services; they are distinct from optional framework-side entries. E100 later records a formal pass for the separate Android 12 app-testing image with the captured vendor/ODM metadata; it does not validate the running HarmonyOS framework.

**Observed:** `checkvintf` was not found on the host PATH, in a bounded search of the Android SDK, extracted Huawei source tree and research repository, or Spotlight's indexed search of the user's home directory (zero matches). It was also absent from the tablet's ordinary shell PATH and the checked system, system_ext, vendor, ODM and product binary locations. Spotlight coverage depends on its index; no checker was installed or run.

**External:** [AOSP matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules) pair the framework manifest with the device compatibility matrix and the device manifest with the framework compatibility matrix.

**Unknown:** A formal compatibility result for the complete stock HarmonyOS VINTF object, whether HarmonyOS adds nonstandard handling, compatibility with the signed Android 12 compliance GSI, and which framework processes call the Huawei services. This pass did not enumerate APEX directories; E012 previously recorded that ordinary shell could not list `/apex`, while E014's `lshal` query covered its reported device/framework VINTF entries.

**Not tested:** HAL startup beyond E014's `lshal` listing, VTS/CTS, GSI boot, or any device state change.

## Reproduction notes

Before each ADB query, the one ready target was checked and its model, device and build properties matched the baseline. Serial omitted.

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell ls -1 /vendor/etc/vintf
adb -s <serial> shell ls -1 /vendor/etc/vintf/manifest
adb -s <serial> shell ls -1 /odm/etc/vintf
adb -s <serial> shell ls -1 /system/etc/vintf
adb -s <serial> shell ls -1 /system/etc/vintf/manifest
adb -s <serial> shell ls -1 /system_ext/etc/vintf
adb -s <serial> exec-out cat /vendor/etc/vintf/manifest.xml
adb -s <serial> exec-out cat /system/etc/vintf/manifest.xml
adb -s <serial> shell command -v checkvintf
mdfind -onlyin "$HOME" "kMDItemFSName == 'checkvintf'"
```

The XML contents were passed to Python's standard-library `xml.etree.ElementTree` parser in memory. Only root type/version/target-level and E005 HAL names, versions and instances were retained above. The tablet binary check also tested `/system/bin`, `/system_ext/bin`, `/vendor/bin`, `/vendor/bin/hw`, `/odm/bin` and `/product/bin` for an executable named `checkvintf`.

## External references

- [AOSP VINTF matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules), accessed 2026-12-02: the framework manifest is matched against the device compatibility matrix, and the device manifest against the framework compatibility matrix.
- [AOSP VINTF objects](https://source.android.com/docs/core/architecture/vintf/objects), accessed 2026-12-02: definitions of device and framework manifests and their types.
- [AOSP VINTF resources](https://source.android.com/docs/core/architecture/vintf/resources), accessed 2026-12-02: runtime framework VINTF composition.
