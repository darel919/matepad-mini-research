# Read-only diagnostic workflow

Owner-authorized ADB only. These are queries, not flash instructions. Check that exactly the intended device is connected; keep device serials private. Commands below do not deliberately write to device partitions or change configuration. A connected session itself may produce ordinary system logs. Stop if an operation requests elevated permissions, device state changes or unexpected access. Save output locally and review before sharing.

## Already collected (E001)

`adb shell getprop`, `adb shell cat /proc/mounts`, `adb shell ls -l /dev/block/by-name/`, `adb shell uname -a`, `adb shell cat /proc/version`, `adb shell ls -R /vendor/etc/vintf/`, `adb shell cat /vendor/etc/vintf/manifest.xml`. The full getprop and mounts outputs contain private metadata; never publish raw. `/proc/cmdline`, `/proc/partitions` and direct `dmesg` reads were denied; do not retry those commands with an elevated shell. E089 records the owner's separate request to use the standard `adb bugreport` diagnostic service. Its raw archive remains private, and only filtered metadata was recorded.

## Executed after E001

On 2026-12-02, the owner authorized a read-only probe of the connected MLR-W09. `ro.boot.slot_suffix`, `ro.boot.slot`, `ro.virtual_ab.enabled`, `ro.virtual_ab.compression.enabled` and `ro.build.ab_update` returned empty strings; `ro.product.ab_ota_partitions` returned `system`. See [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) for sanitized output and provenance. Empty properties remain unknown, not false.

On 2026-12-04, the same owner-authorized read-only scope was used after an exact MLR-W09/HWMLR/firmware guard to read `ro.bootloader`. The property was nonempty, but none of the selected bootloader-related markers matched; the raw value and serial were not retained. See [E159](../evidence/2026-12-04-mlr-w09-ro-bootloader-property-screen.md). This does not identify the bootloader or establish U-Boot use.

The running kernel also exposed `/proc/config.gz` to ordinary ADB shell. A filtered read confirmed selected Android, Kirin F2FS, EROFS, dm-verity, dm-snapshot and DPU version flags also present in the candidate defconfig. See [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md); the full config was not saved.

A later filtered read confirmed matching Huawei THP and display flags in the live config and candidate defconfig. `/sys/class/input` listed input nodes, but ordinary ADB could not read their `name` attributes, so the physical touch controller remains unidentified. See [E011](../evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md). No alternate access path was tried.

The stock vendor compatibility matrix was readable and parsed in memory. Its VINTF 4.0 and vendor NDK 31 values match E001; it declares eight mandatory and three optional HIDL entries. HAL implementation directory counts are recorded in [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).

The Android 12 GSI source screen in [E012](../evidence/2026-12-02-mlr-w09-4.3.0.118/E012-aosp-gsi-vintf-screen.md) found all 7 mandatory FCM 4 package names in the tablet's vendor/ODM manifest XML. The reverse check found four E005 names absent from the AOSP GSI base framework manifest source. This is a static name comparison only; no complete VINTF object or GSI image was checked.

A later read-only `lshal` query in [E014](../evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) showed 8 of E005's entries with both `DC` and `FM` tags; the three without `FM` correspond to optional rows. The vendor AI service was listed as `hiaiserver`, not the optional `IAiEngineService/default` row. E100 later runs `checkvintf` against the separate aosp_arm64-exp app-testing image and reports `COMPATIBLE`; it does not check the currently running HarmonyOS framework.

The follow-up in [E018](../evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md) parsed 16 readable standard-partition VINTF XML files. The device manifest declares ConfigStore 1.2 and Huawei AI under `hiaiserver`. The three E014 framework-manifest absences are optional after the E005 correction. No `checkvintf` binary was found in the host PATH, checked SDK/source/repository roots, Spotlight's indexed home search or common device paths at that capture; E099 later finds a CI artifact, and E100 records the app-testing check.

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

The guarded [E035 Wi-Fi service screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md) reported the service enabled and exposed driver-version field labels; values and network identifiers were discarded. E046's parser could not recover reliable values, and its journal entry says not to repeat the dump before inspecting an independent source. E077 shows AOSP's standard driver/firmware fields come from `WifiNative`, but does not explain the Huawei software-build labels or identify the active driver; no further Wi-Fi dump was selected.

The [E032 driver-registry screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E032-sysfs-driver-registry-screen.md) found candidate AK8789/color drivers in the source tree, but non-zero sysfs enumeration commands prevented collecting bound-device counts. No alternate access method was tried.

The guarded [E033 audio config comparison](../evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md) matched 15 selected Huawei/SoC audio flags. This confirms candidate software options only; audio route and physical codec remain unknown.

The [E034 audio XML screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md) found none of the candidate codec/amplifier tokens in three small XML files. It left two `.omc` files unread and does not resolve the active route.

The [E036 OMC header screen](../evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md) classified only the first 16 bytes of those files; both signatures were unrecognized. Full contents remain unread.

The guarded [E040 ARM64 image-config probe](../evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md) found `CONFIG_ARM64_LZ4=y` in both the live config and candidate defconfig. It filtered the config in memory and retained no raw output or serial. This single option does not identify the running source revision or packaged image.

The [E042 boot-control query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md) guarded the device and attempted only the read-only `bootctl get-number-slots` and `get-current-slot` queries. Both returned exit 127, and `bootctl` was not on the ordinary shell PATH. No alternate path or elevated command was tried; slot layout remains unknown.

The guarded [E061 launch API query](../evidence/2026-12-03-mlr-w09-launch-api-level.md) matched the connected target's MLR-W09 model and HWMLR device ID, then read only selected build properties with `getprop`. `ro.product.first_api_level` and current SDK both reported 31; `ro.board.first_api_level` was empty. An in-memory check found E001's exact firmware label in `ro.build.display.id`; the raw property and ADB serial were not retained. The first API property indicates an Android 12 launch profile under AOSP semantics, but the exact physical-unit correlation with E001 remains unknown.

The guarded [E070 graphics query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md) read selected GPU properties and filtered `/proc/config.gz` in memory. `ro.hardware.vulkan=hvgr_v200` and live `CONFIG_HVGR_V2XX=y` match the candidate tree's Kbuild selection. The full config was not saved; that query did not resolve the physical GPU IP or Vulkan capability. E071 later filters the SurfaceFlinger renderer line, and E073 records the advertised Vulkan features and telemetry.

The guarded [E071 SurfaceFlinger query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md) retained only the `GLES:` line from the in-memory service dump. It reports Huawei Maleoon 910, OpenGL ES 3.2 and a `B265` driver prefix that matches the candidate kernel Kbuild default. The hash-like suffix was omitted; physical GPU IP remains unknown. E073 records Android's Vulkan declaration and global load counters.

The guarded [E072 vendor-library listing](../evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md) found `vulkan.hvgr_v200.so`, `gralloc.Kirin9010B.so` and `hwcomposer.Kirin9010B.so` names in both vendor hardware-library directories. It read filenames and metadata only; E073 later records system-level Vulkan load counters, but does not identify the exact library path or establish GSI behavior.

The guarded [E073 Vulkan query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md) read the PackageManager Vulkan features and global GPU stats. Android reports Vulkan 1.1.0, hardware level 1, compute support and a dEQP feature date of 2021-03-01; the date is a platform declaration, not an independent test run. Global stats record five system-driver Vulkan load events with zero failures, but do not identify the time window or library paths, distinguish hardware acceleration from emulation, or prove GSI compatibility.

The guarded [E074 Vulkan loader query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md) found that the Android 12 GSI product selects system `libvulkan`; AOSP's loader derives the vendor library basename from `ro.hardware.vulkan` and passes it through the vendor namespace helper. Ordinary-shell access to the Zygote maps was denied; no privilege escalation or alternate proc path was attempted, so the actual loaded library remains unconfirmed and GSI compatibility is unresolved.

The guarded [E075 Vulkan permission-file query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E075-vulkan-feature-permission-metadata.md) parsed only allowlisted feature names and versions from stock system/vendor XML. Vendor declarations match PackageManager's Vulkan 1.1.0, level 1, compute and dEQP date; system XML also declares a 1.0.3 baseline. Pinned Android 12 AOSP `SystemConfig` merges duplicate feature versions by maximum; this HarmonyOS build and a GSI were not tested against that implementation.

The guarded [E076 linker-configuration query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md) found `/vendor/${LIB}/hw` in the stock `sphal` namespace search paths; the pinned Android 12 GSI namespace generator uses the same path. That agrees with the vendor Vulkan library listing and AOSP loader path, but the Zygote map read was denied and actual load success remains unknown.

The guarded [E083 power-supply query](../evidence/2026-12-03-mlr-w09-4.3.0.118/E083-power-supply-endpoint-inventory.md) listed seven class names, but ordinary-shell reads of all seven `uevent` files were denied. Source searches map `battery_gauge` and `hisi_bk_battery` to candidate Huawei code; exact firmware correspondence and runtime driver bindings remain unknown.

The guarded [E084 power-config comparison](../evidence/2026-12-03-mlr-w09-4.3.0.118/E084-power-kernel-config-match.md) matched 118 screened live power-related symbols against the candidate Charlotte defconfig. Several fuel-gauge and charger options are enabled, but config selection does not reveal which drivers bind to hardware.

`/proc/filesystems` listed ext4, F2FS and EROFS. Reads of the E001-mapped `super`, `system`, `vendor`, `odm` and `userdata` sysfs `size` attributes returned permission errors under ordinary ADB shell. See [E006](../evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md). No elevated retry or alternate path was used.

An empty property is unknown, not false. Treat HAL directory contents as inventory only. Record permission errors. For partition sizing, only query readable sysfs metadata; no raw block reads or dumps without a separate approved plan. Do not guess the A/B scheme.

## Offline source package

The owner-supplied extracted tree is inventoried in [E003](../evidence/2026-12-02-huawei-source-tree.md). Keep it outside Git and treat its contents as untrusted. The extracted tree is enough for offline source inspection; archive-level filename and checksum are optional provenance details. Do not execute source scripts or claim buildability without a separately reviewed plan.

Huawei's official open-source listing has an MLR-W09 HarmonyOS 4.3.0 package entry; see [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md). The listing does not establish that the extracted tree is that exact package or matches firmware `.118`.

## Sanitized collector

The cross-platform collector in `scripts/collect_readonly.py` has Bash and PowerShell launchers. It refuses multiple or non-ready ADB targets, verifies the expected model/device/build before collection, reads only allowlisted properties, `dumpsys display`, `getevent -lp` and fixed VINTF XML paths, then stops at permission denial. It records only parsed summaries and redacts common MAC, email, serial, account and user-ID patterns. It never writes raw ADB output or the device serial.

Choose a new evidence label and an output directory outside the repository. The defaults target the owner's MLR-W09 build; another model or firmware requires explicit expected identity values. E094 records a successful capture on the owner's build. Empty/not-present paths stay visible in the output and do not count as parsed manifests.

```sh
bash scripts/collect_readonly.sh --evidence E095 --output-dir "$TMPDIR/matepad-mini-capture"
```

```powershell
.\scripts\collect_readonly.ps1 --evidence E095 --output-dir "$env:TEMP\matepad-mini-capture"
```

The collector writes an E### Markdown and JSON pair. Review both artifacts before sharing; they contain selected build and HAL metadata, not raw logs. E097 records permission denial on the first suggested `/vendor/etc` pull; collection stopped before `/odm/etc`, `/vendor/lib64/hw` and `/vendor/firmware`.

## Journal format

Date, research question, model/build, tool versions, consent/scope, commands, evidence location, result, uncertainty, next step. Explicitly mark commands that were only proposed. Review privacy before committing.
