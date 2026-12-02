# Read-only diagnostic workflow

Owner-authorized ADB only. These are queries, not flash instructions. Check that exactly the intended device is connected; keep device serials private. Commands below do not deliberately write to device partitions or change configuration. A connected session itself may produce ordinary system logs. Stop if an operation requests elevated permissions, device state changes or unexpected access. Save output locally and review before sharing.

## Already collected (E001)

`adb shell getprop`, `adb shell cat /proc/mounts`, `adb shell ls -l /dev/block/by-name/`, `adb shell uname -a`, `adb shell cat /proc/version`, `adb shell ls -R /vendor/etc/vintf/`, `adb shell cat /vendor/etc/vintf/manifest.xml`. The full getprop and mounts outputs contain private metadata; never publish raw. `/proc/cmdline`, `/proc/partitions` and `dmesg` denied; do not retry with elevated privileges.

## Executed after E001

On 2026-12-02, the owner authorized a read-only probe of the connected MLR-W09. `ro.boot.slot_suffix`, `ro.boot.slot`, `ro.virtual_ab.enabled`, `ro.virtual_ab.compression.enabled` and `ro.build.ab_update` returned empty strings; `ro.product.ab_ota_partitions` returned `system`. See [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) for sanitized output and provenance. Empty properties remain unknown, not false.

The running kernel also exposed `/proc/config.gz` to ordinary ADB shell. A filtered read confirmed selected Android, Kirin F2FS, EROFS, dm-verity, dm-snapshot and DPU version flags also present in the candidate defconfig. See [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md); the full config was not saved.

A later filtered read confirmed matching Huawei THP and display flags in the live config and candidate defconfig. `/sys/class/input` listed input nodes, but ordinary ADB could not read their `name` attributes, so the physical touch controller remains unidentified. See [E011](../evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md). No alternate access path was tried.

The stock vendor compatibility matrix was readable and parsed in memory. Its VINTF 4.0 and vendor NDK 31 values match E001; it declares 11 mandatory HIDL requirements. HAL implementation directory counts are recorded in [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).

The Android 12 GSI source screen in [E012](../evidence/2026-12-02-mlr-w09-4.3.0.118/E012-aosp-gsi-vintf-screen.md) found all 7 mandatory FCM 4 package names in the tablet's vendor/ODM manifest XML. The reverse check found four E005 names absent from the AOSP GSI base framework manifest source. This is a static name comparison only; no complete VINTF object or GSI image was checked.

A later read-only `lshal` query in [E014](../evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) showed only 8 of E005's 11 required entries with both `DC` and `FM` tags. The Huawei AI service was listed as `hiaiserver`, not the required `IAiEngineService/default`. `checkvintf` was not available in the host or ordinary shell PATH, so no formal match result exists.

The follow-up in [E018](../evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md) parsed 16 readable standard-partition VINTF XML files. The device manifest declares ConfigStore 1.2 and Huawei AI under `hiaiserver`; the framework-side gaps reported by E014 remain. No `checkvintf` binary was found in the host PATH, checked SDK/source/repository roots, Spotlight's indexed home search or common device paths, so the AOSP pairing discrepancy remains an inference rather than a formal result.

The follow-up [E043 exact-interface screen](../evidence/2026-12-03-android12-gsi-vintf-exact-interface-screen.md) re-fetched the E012-pinned GSI base manifest, verified its recorded SHA-256 and compared exact interface/instance tuples against E005. Seven of eleven tuples were present in that one base manifest; the result does not include all framework fragments or replace `checkvintf`.

A follow-up in [E017](../evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md) used `getevent -lp`, `wm size`, `wm density` and `dumpsys display` to record input capabilities and display modes. The event sysfs ID attributes remained permission-denied under ordinary shell; no event stream or elevated access was used.

The read-only [E020 module query](../evidence/2026-12-02-mlr-w09-4.3.0.118/E020-kernel-module-inventory.md) found no loaded module records in `/proc/modules`. The common vendor, vendor_dlkm, ODM and system module directories were absent. E004 still reports `CONFIG_MODULES=y`; no active module names were available to identify peripheral drivers.

The guarded [E021 config comparison](../evidence/2026-12-02-mlr-w09-4.3.0.118/E021-peripheral-kernel-config.md) found matching values for 18 selected wireless, audio, camera and sensor-hub options. It confirms candidate driver-family settings, not fitted components or function. `CONFIG_HI1102_WIFI=m` is not correlated with a loaded module in E020, and `CONFIG_BT=n` does not by itself establish the tablet's Bluetooth implementation.

The guarded [E022 sensor-service inventory](../evidence/2026-12-03-mlr-w09-4.3.0.118/E022-runtime-sensor-type-inventory.md) reports aggregate type counts from the framework sensor list. It omits names, vendor strings, handles and client details. The list may contain virtual sensors; event values and physical parts were not tested.

The guarded [E023 camera-service inventory](../evidence/2026-12-03-mlr-w09-4.3.0.118/E023-runtime-camera-inventory.md) reports five enumerated camera devices and facing counts only. Camera IDs, device metadata and client details were not retained; no camera was opened and no frame was captured.

The [E024 audio-policy screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E024-audio-policy-screen.md) found generic speaker, microphone, wired, USB and Bluetooth audio tokens, but not the exact available-device sections checked. Do not treat those token mentions as evidence of active or connected audio routes.

The guarded [E025 Wi-Fi driver-link screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md) found two WLAN-named interfaces and two `phy80211` links, but ordinary sysfs checks did not detect driver links. No MAC address or network state was queried; the driver remains unknown.

The guarded [E026 Bluetooth status query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md) found the manager reporting `enabled=true` and `ON`. No addresses or paired-device details were retained, and no scan or connection was attempted.

The guarded [E027 sensor config comparison](../evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md) matched 15 selected sensor-related flags to the candidate defconfig. Its AK8789 hall-driver description and mock-sensor option are source/config evidence only; neither identifies fitted hardware or active mock readings.

The [E028 sensor-name screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md) found one generic Hall label, with no AK8789 or color label among the framework sensor records. Exact names were suppressed, so this does not establish the part model.

The guarded [E029 camera config screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md) found the same three enabled `CONFIG_KERNEL_CAMERA_USE_*` options in active and candidate configs, with no named sensor model selected in that namespace. Product or board configuration elsewhere remains unexamined.

The bounded [E030 camera filename screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md) found no common sensor-model prefixes in names under `/vendor/etc/camera`. File contents and calibration data were not read.

The bounded [E031 Wi-Fi filename screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E031-wifi-filename-screen.md) found no specific HI1102/HiSilicon pattern under `/vendor/etc/wifi`. Other firmware paths returned errors whose text was not retained, so they are not treated as absent.

The guarded [E035 Wi-Fi service screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md) reported the service enabled and exposed driver-version field labels; values and network identifiers were discarded. It did not identify the driver or prove connectivity.

The [E032 driver-registry screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E032-sysfs-driver-registry-screen.md) found candidate AK8789/color drivers in the source tree, but non-zero sysfs enumeration commands prevented collecting bound-device counts. No alternate access method was tried.

The guarded [E033 audio config comparison](../evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md) matched 15 selected Huawei/SoC audio flags. This confirms candidate software options only; audio route and physical codec remain unknown.

The [E034 audio XML screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md) found none of the candidate codec/amplifier tokens in three small XML files. It left two `.omc` files unread and does not resolve the active route.

The [E036 OMC header screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md) classified only the first 16 bytes of those files; both signatures were unrecognized. Full contents remain unread.

The guarded [E040 ARM64 image-config probe](../evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md) found `CONFIG_ARM64_LZ4=y` in both the live config and candidate defconfig. It filtered the config in memory and retained no raw output or serial. This single option does not identify the running source revision or packaged image.

The [E042 boot-control query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md) guarded the device and attempted only the read-only `bootctl get-number-slots` and `get-current-slot` queries. Both returned exit 127, and `bootctl` was not on the ordinary shell PATH. No alternate path or elevated command was tried; slot layout remains unknown.

`/proc/filesystems` listed ext4, F2FS and EROFS. Reads of the E001-mapped `super`, `system`, `vendor`, `odm` and `userdata` sysfs `size` attributes returned permission errors under ordinary ADB shell. See [E006](../evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md). No elevated retry or alternate path was used.

An empty property is unknown, not false. Treat HAL directory contents as inventory only. Record permission errors. For partition sizing, only query readable sysfs metadata; no raw block reads or dumps without a separate approved plan. Do not guess the A/B scheme.

## Offline source package

The owner-supplied extracted tree is inventoried in [E003](../evidence/2026-12-02-huawei-source-tree.md). Keep it outside Git and treat its contents as untrusted. The extracted tree is enough for offline source inspection; archive-level filename and checksum are optional provenance details. Do not execute source scripts or claim buildability without a separately reviewed plan.

Huawei's official open-source listing has an MLR-W09 HarmonyOS 4.3.0 package entry; see [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md). The listing does not establish that the extracted tree is that exact package or matches firmware `.118`.

## Journal format

Date, research question, model/build, tool versions, consent/scope, commands, evidence location, result, uncertainty, next step. Explicitly mark commands that were only proposed. Review privacy before committing.
