# Device baseline

Source: [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md). Observations from a single retail global Wi-Fi unit, submitted 2026-12-02. Do not extrapolate to MLR-AL00/AL10.

| Property | Observed value |
|---|---|
| Board | MLR_W09_VA |
| Device ID | HWMLR |
| SoC / revision | Kirin9010B / Kirin9010B_csv2 |
| Graphics identifiers | higpu.v200 / hvgr_v200 |
| ABI | arm64-v8a, with armeabi-v7a and armeabi |
| Zygote | zygote64_32 |
| Firmware | MLR-W09 4.3.0.118(C301E3R1P2) |
| Android compatibility | 12 / SDK 31 |
| Kernel | 5.10.43 SMP PREEMPT aarch64, built 2026-09-03 |
| Compiler | BiSheng Mobile CPU STD 202.0.0.B043, Clang/LLD 15.0.4 |
| Vendor ABI | VNDK 31 |
| VINTF | device manifest 4.0; target FCM 4; sepolicy 31.0 |
| Security | AVB 1.2, green, locked, verity enforcing, SELinux enforcing, file-based encryption |
| Build | user; top-level release-keys, system/vendor dev-keys strings |

The dev-keys strings describe build metadata, not an unlocked bootloader or possession of signing keys. Android reports security patch 2021-10-05, Huawei reports 2026-09-01, vendor reports 2018-06-19. These are distinct reported metadata; actual patch coverage is unknown. FCM level 4 is not the framework Android version.

## Storage and interfaces

See [partition names](../evidence/2026-12-02-mlr-w09-4.3.0.118/partitions.tsv), [mounts](../evidence/2026-12-02-mlr-w09-4.3.0.118/mounts.tsv), and [HAL declarations](../evidence/2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv). The `super` partition and logical device-mapper targets corroborate the dynamic-partition property. System root and many vendor/custom partitions are EROFS; userdata F2FS and metadata ext4. Dedicated boot, ramdisk, recovery/eRecovery and vbmeta-related partitions exist. Their names are not evidence of contents or flashability. The A/B OTA property names system, but classic A/B and virtual A/B status remain unresolved. Do not infer a flash layout from these aliases.

Standard Android HAL declarations include audio, graphics, camera, Bluetooth, sensors, Wi-Fi and biometrics, plus many Huawei-specific interfaces. Retaining stock vendor binaries may reduce porting work; runtime compatibility, permissions, SELinux, hardware function and licensing remain untested. The presence of a manifest is not a VTS pass.

### Kernel-source assessment (E003)

**Observed:** The owner-supplied tree identifies Linux 5.10.43 and the `charlotte`/`csv2` platform. The device capture reports the same kernel base and `charlotte`/`Kirin9010B_csv2` markers.

**Inference:** The tree is a useful candidate for this platform family. Its README marks phone software version `2026-03-18`, while the tablet kernel build date is 2026-09-03; its config records Clang 12.0.7, while the tablet build reports Clang/LLD 15.0.4. These differences leave the exact source revision and device configuration unverified. See [E003](../evidence/2026-12-02-huawei-source-tree.md).

Huawei's official portal now lists a source package named `MLR-W09_ HarmonyOS4.3.0` (E019). This matches the device model and major OS line. The listing omits `.118`, and the extracted tree has no retained archive identity, so it does not prove that this tree matches the portal package or the running firmware.

The live config was readable at `/proc/config.gz` through ordinary ADB. Selected flags for Kirin F2FS, EROFS, dm-verity, dm-snapshot, Android Binder, SELinux and DPU version 700 match the candidate defconfig. Their matching values strengthen the platform link; the complete configs are not byte-identical. See [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md).

E037 checked the extracted package and host for a reproducible kernel/boot build path. The package contains the candidate defconfig, but the checked toolchain paths are absent; the host has Apple clang rather than the Linux-host compiler named by the package README. The README names both `Image.gz` and `zImage`, and a bounded package search found no Android product, boot-image or ramdisk inputs. No build was run. The tree remains a candidate source, not a verified build recipe for firmware `.118`. See [E037](../evidence/2026-12-03-huawei-source-build-input-screen.md).

E039 inspected the ARM64 make rules without executing them. The candidate defconfig enables `CONFIG_ARM64_LZ4`; the `all` target therefore adds `Image.lz4`, while `KBUILD_IMAGE` separately names `Image.gz`. The inspected ARM64 boot target list has no `zImage` target. This clarifies the source-side output declarations but does not prove which artifact Huawei packaged for firmware `.118`. See [E039](../evidence/2026-12-03-huawei-arm64-image-targets.md).

E040 found `CONFIG_ARM64_LZ4=y` in both the live kernel config and candidate defconfig. This single-symbol match is consistent with E039's `Image.lz4` selection, but does not prove full config or source identity, or which kernel image was packaged. See [E040](../evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md).

E041 found no `Image.lz4`/`KBUILD_IMAGE` reference in `external` text files and no kernel-image/bootimage token in the selected `vendor` build metadata file types. This bounded search does not establish that packaging logic is absent from the tree; it found no explicit target-to-boot-image link. See [E041](../evidence/2026-12-03-huawei-packaging-reference-screen.md).

### Kernel modules (E020)

`/proc/modules` was readable but empty at capture. The active config has `CONFIG_MODULES=y`, but the checked `/vendor/lib/modules`, `/vendor_dlkm/lib/modules`, `/odm/lib/modules` and `/system/lib/modules` paths were absent. `/vendor_dlkm` was not mounted and no `vendor_dlkm` partition name appeared in E001. This does not establish whether peripheral drivers are built into the kernel or loaded from another location. See [E020](../evidence/2026-12-02-mlr-w09-4.3.0.118/E020-kernel-module-inventory.md).

E021 compared 18 selected wireless, audio, camera and sensor-hub options from the active config with the supplied defconfig; all values matched. The candidate enables Huawei Wi-Fi and the HI1102 driver as a module, Huawei audio and Audio Kit, HISP350 camera support, and sensor-hub version support. The generic `CONFIG_BT` option is unset, while `CONFIG_HUAWEI_BTB_CHECK` is enabled. These values do not identify the exact parts fitted or establish peripheral operation. In particular, E020 found no loaded module records, so the configured HI1102 module is not confirmed as the running Wi-Fi driver. See [E021](../evidence/2026-12-02-mlr-w09-4.3.0.118/E021-peripheral-kernel-config.md).

On 2026-12-03, ordinary read-only `dumpsys sensorservice` exposed 25 sensor-list entries. Aggregate filtering mapped 22 entries to standard categories and left three vendor or other type values unnamed. The list can include virtual sensors and does not identify physical parts or verify readings. Sensor names, vendor strings, handles and client details were omitted. See [E022](../evidence/2026-12-03-mlr-w09-4.3.0.118/E022-runtime-sensor-type-inventory.md).

On the same date, `dumpsys media.camera` reported five CameraService devices: two front-facing and three back-facing. These may include logical cameras and do not establish five physical modules or successful capture. Camera IDs and other metadata were omitted. See [E023](../evidence/2026-12-03-mlr-w09-4.3.0.118/E023-runtime-camera-inventory.md).

Two WLAN interfaces and two `phy80211` links were visible through ordinary sysfs, but neither the network-device nor phy path exposed a detectable driver link. E021's configured `HI1102_WIFI=m` and E020's empty module list do not identify the running driver. MAC addresses and network state were not read. See [E025](../evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md).

`dumpsys wifi` reported the service enabled and exposed driver-version/chipset field labels, but their values were withheld. The filtered dump contained no HI1102/HiSilicon Wi-Fi token. This does not establish connectivity or identify the active driver. See [E035](../evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md).

The Bluetooth manager reported `enabled=true` and adapter state `ON` on 2026-12-03. This does not establish discovery, pairing, connectivity or the controller/driver path; E021's generic `CONFIG_BT=n` remains a separate kernel-config observation. Addresses and paired-device details were omitted. See [E026](../evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md).

E027 compared 15 sensor-related options in the active config and candidate defconfig; all matched. The source Kconfig describes an enabled Huawei hall-input-hub option as an AK8789 driver and an enabled color-sensor option generically. The enabled mock-sensor option records support only. These are candidate source/config matches, not physical component identification or evidence that mock readings are active. See [E027](../evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md).

E028 found one generic Hall label in the SensorService inventory, but no AK8789 or color label. This aligns with a Hall-category entry but does not confirm the AK8789 part or exclude components exposed under another name. Names remained withheld. See [E028](../evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md).

E029 compared all enabled `CONFIG_KERNEL_CAMERA_USE_*` options: three were enabled in both the active config and candidate defconfig, with identical names and values. None selected a named camera-sensor model in that namespace. E021 records HISP350 and CamKit support; this does not identify the camera modules or rule out product/board configuration elsewhere. See [E029](../evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md).

E030 counted 15 top-level entries and 105 files through depth 3 under `/vendor/etc/camera`; none of the filenames matched the checked common sensor-model prefixes. File contents, including possible calibration data, were not read. This bounded filename check does not identify or exclude camera sensors. See [E030](../evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md).

E033 compared 15 selected Huawei and SoC audio options; all matched the candidate defconfig, including codec-less Smartstar ASP support. `/vendor/etc/audio` contained five filenames, none matching the checked audio/codec terms. No contents were read. This candidate software configuration does not identify physical codec/amplifier parts or the active route. See [E033](../evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md).

E034 scanned three small XML files under `/vendor/etc/audio` for source-derived codec/amplifier terms; none matched. Two `.omc` files were left unread. This does not identify the physical codec or active route. See [E034](../evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md).

E036 read only the first 16 bytes of those two `.omc` files; both headers were unrecognized binary data. Their contents remain unread and their purpose is unknown. See [E036](../evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md).

The live and candidate configs also match on Huawei THP support, including enabled Synaptics, Goodix, Chipone and Raydium driver families; both leave generic `INPUT_TOUCHSCREEN`, `HUAWEI_TS_KIT` and `HUAWEI_TS_KIT_3_0` disabled. The DPU MIPI, panel and composer flags match as well. These are build options, not proof of which parts are fitted. Ordinary ADB could not read the input device `name` attributes. See [E011](../evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md).

The stock vendor compatibility matrix reports VINTF 4.0, vendor NDK 31 and 11 mandatory HIDL requirements. Its version metadata matches the E001 baseline. See [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).

### OTA and slot metadata (E002)

**Observed:** `ro.product.ab_ota_partitions` returned `system`. The queried `ro.boot.slot_suffix`, `ro.boot.slot`, `ro.virtual_ab.enabled`, `ro.virtual_ab.compression.enabled` and `ro.build.ab_update` properties were empty on the captured MLR-W09 build.

E042 tried the read-only `bootctl get-number-slots` and `get-current-slot` getters after a model/build guard. Both returned exit 127; `command -v bootctl` found no command on the ordinary shell PATH. No absolute path, elevated access or alternate utility was tried.

**Unknown:** Classic A/B versus virtual A/B versus neither, and the current slot. Empty properties are not evidence that a feature is disabled, and the `system` OTA property does not establish a slot layout. The standard getters were unavailable in the ordinary shell. See [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) and [E042](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md).

## Known unknowns

Kernel configuration/source completeness, image formats, exact partition sizes, logical metadata and slot configuration, recovery behavior, fastboot protocol support, GSI runtime compatibility, and any supported unlock path. `/proc/cmdline`, `/proc/partitions`, `dmesg` and the E001-mapped sysfs size attributes were denied under ordinary ADB shell. See [E006](../evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md). No changes were attempted.

### Boot authorization (E010)

The stock state is locked. Current AOSP GSI guidance requires an unlocked device and includes system erasure and user-data wipe steps. The reviewed Huawei support statement says it does not provide bootloader unlock methods, but is general and Italy-localized. Huawei also documents generic HiSuite and eRecovery system restoration, warns that recovery may erase data, and says some devices do not support HiSuite restoration. Its global MatePad Mini support page lists MLR-W09, but the reviewed support pages do not confirm MLR-W09 compatibility with either restore method or provide a firmware-specific restore target. Huawei's current Mac HiSuite page lists backup/restore and file/media management, but not system recovery. See [E010](../evidence/2026-12-02-gsi-unlock-prerequisite.md), [E013](../evidence/2026-12-02-boot-path-search.md), [E016](../evidence/2026-12-02-huawei-recovery-guidance.md) and [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md). Fastboot behavior and special boot modes were not tested.

For offline compatibility analysis only, the observed Android 12 / SDK 31 and arm64 ABI map to an Android 12 `gsi_arm64` test profile. E012 found all 7 mandatory HAL package names in AOSP Android 12 FCM 4 within the tablet's vendor/ODM manifests, but this was a name-only comparison. [E014](../evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) shows only 8 of the 11 E005 requirements with a `DC,FM` pair; `gpucommon`, `configstore`, and Huawei AI did not show the required framework-manifest entry. [E018](../evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md) confirms the device manifest instead declares ConfigStore 1.2 and Huawei AI `IAiEngineService/hiaiserver`. AOSP's standard pairing rules therefore indicate an apparent mismatch, not a formal failure. E043 re-parsed the pinned Android 12 GSI base framework manifest and confirmed seven exact E005 interface/instance tuples; `android.hidl.manager` appears at 1.2 while E005 requests 1.0. The final GSI manifest can include additional fragments, and no complete `checkvintf` input set or formal result is available. Runtime compatibility and bootability remain unknown. This profile is not an install recommendation.

### Runtime display and input metadata (E017)

Ordinary ADB reports physical display dimensions of 1600x2560. The display service lists 60, 90 and 120 Hz modes, with mode 1 active at 60 Hz. Huawei publishes 2560x1600 for the global MatePad Mini, the same pixel dimensions with the axes rotated. The published flexible OLED specification does not identify the panel part fitted to this unit.

`getevent -lp` reports `input_mt_wrapper` with multitouch axes and `huawei,ts_pen` with touch and XY axes. The candidate Huawei THP/TS Kit source defines and assigns those names. The physical touch-controller silicon remains unknown. Ordinary ADB could not read the event nodes' bus/vendor/product/version attributes. See [E017](../evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md). The candidate source's exact match to this firmware remains unknown.
