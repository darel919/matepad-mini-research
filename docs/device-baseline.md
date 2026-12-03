# Device baseline

Source: [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md). Observations from a single retail global Wi-Fi unit, submitted 2026-12-02. Do not extrapolate to MLR-AL00/AL10.

| Property | Observed value |
|---|---|
| Board | MLR_W09_VA |
| Device ID | HWMLR |
| SoC / revision | Kirin9010B / Kirin9010B_csv2 |
| Graphics identifiers | `higpu.v200` / `hvgr_v200`; SurfaceFlinger reports Huawei Maleoon 910 and OpenGL ES 3.2, with a `B265` driver prefix matching the candidate Kbuild default ([E070](../evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md), [E071](../evidence/2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md)) |
| Graphics HAL filenames | `vulkan.hvgr_v200.so`, `gralloc.Kirin9010B.so`, `gralloc.default.so`, `hwcomposer.Kirin9010B.so` in both `/vendor/lib/hw` and `/vendor/lib64/hw`; E073's global counters do not identify the exact Vulkan file loaded ([E072](../evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md), [E073](../evidence/2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md)) |
| Vulkan declaration and telemetry | Android advertises Vulkan 1.1.0, hardware level 1, compute and a dEQP level dated 2021-03-01; global GPU stats report five system-driver Vulkan loads and zero failures. This declaration is not an independently run dEQP result; implementation and GSI behavior remain unknown ([E073](../evidence/2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md)) |
| Vulkan loader mapping | The Android 12 GSI product selects system `libvulkan`; its loader derives `vulkan.hvgr_v200.so` from the live Vulkan property. The stock runtime config and GSI generator search `/vendor/${LIB}/hw`, matching the listed vendor library directories; ordinary-shell Zygote map reads were denied, so actual load success and GSI compatibility remain unknown ([E074](../evidence/2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md), [E076](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md)) |
| Vulkan feature XML | Vendor permission XML declares Vulkan 1.1.0, hardware level 1, compute and dEQP 2021-03-01; system XML declares Vulkan 1.0.3 and hardware level 0. Pinned AOSP Android 12 code merges duplicate feature versions by maximum, but HarmonyOS/GSI runtime behavior was not tested ([E075](../evidence/2026-12-03-mlr-w09-4.3.0.118/E075-vulkan-feature-permission-metadata.md)) |
| ABI | arm64-v8a, with armeabi-v7a and armeabi |
| Zygote | zygote64_32 |
| Firmware | MLR-W09 4.3.0.118(C301E3R1P2) |
| Android compatibility | 12 / SDK 31 |
| Kernel | 5.10.43 SMP PREEMPT aarch64, built 2026-09-03 |
| Compiler | BiSheng Mobile CPU STD 202.0.0.B043, Clang/LLD 15.0.4 |
| Vendor ABI | VNDK 31 |
| VINTF | device manifest 4.0; target FCM 4; sepolicy 31.0. E100's formal offline check is compatible with the aosp_arm64-exp app-testing image; signed compliance-GSI compatibility remains unknown. |
| Security | AVB 1.2, green, locked, verity enforcing, SELinux enforcing, file-based encryption |
| Build | user; top-level release-keys, system/vendor dev-keys strings |

The dev-keys strings describe build metadata, not an unlocked bootloader or possession of signing keys. Android reports security patch 2021-10-05, Huawei reports 2026-09-01, vendor reports 2018-06-19. These are distinct reported metadata; actual patch coverage is unknown. FCM level 4 is not the framework Android version.

## Storage and interfaces

See [partition names](../evidence/2026-12-02-mlr-w09-4.3.0.118/partitions.tsv), [mounts](../evidence/2026-12-02-mlr-w09-4.3.0.118/mounts.tsv), and [HAL declarations](../evidence/2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv). The `super` partition and logical device-mapper targets corroborate the dynamic-partition property. System root and many vendor/custom partitions are EROFS; userdata F2FS and metadata ext4. Dedicated boot, ramdisk, recovery/eRecovery and vbmeta-related partitions exist. Their names are not evidence of contents or flashability. The A/B OTA property names system, but classic A/B and virtual A/B status remain unresolved. Do not infer a flash layout from these aliases.

Standard Android HAL declarations include audio, graphics, camera, Bluetooth, sensors, Wi-Fi and biometrics, plus many Huawei-specific interfaces. Retaining stock vendor binaries may reduce porting work; runtime compatibility, permissions, SELinux, hardware function and licensing remain untested. The presence of a manifest is not a VTS pass.

### Kernel-source assessment (E003)

**Observed:** The owner-supplied tree identifies Linux 5.10.43 and the `charlotte`/`csv2` platform. The device capture reports the same kernel base and `charlotte`/`Kirin9010B_csv2` markers.

**Inference:** The tree is a useful candidate for this platform family. Its README marks phone software version `2026-03-18`, while the tablet kernel build date is 2026-09-03; its config records Clang 12.0.7, while the tablet build reports Clang/LLD 15.0.4. These differences leave the exact source revision and device configuration unverified. See [E003](../evidence/2026-12-02-huawei-source-tree.md).

E050 found the live device-tree root `model` and `compatible` properties readable, but neither contained the searched MLR-W09, Huawei, Kirin, `charlotte` or `csv2` markers. Their raw values were not retained, and this does not identify the exact board or source DTS. See [E050](../evidence/2026-12-03-mlr-w09-4.3.0.118/E050-devicetree-root-metadata.md).

E051 compared those live strings in memory with all 8,273 DTS/DTSI files in the extracted tree; neither matched literally. Generated or preprocessed device-tree sources and other file types remain unchecked. See [E051](../evidence/2026-12-03-mlr-w09-4.3.0.118/E051-devicetree-source-string-match.md).

E052 extended the exact in-memory comparison to 132,407 source-like, configuration and documentation files; again, neither value matched literally and no file read failed. The fixed text-file allowlist excludes binary DTBs, generated inputs and other formats, so the exact source revision remains unknown. See [E052](../evidence/2026-12-03-mlr-w09-4.3.0.118/E052-devicetree-source-like-corpus-match.md).

E053 found no standalone DTB/DTBO/FIT suffixes and no file beginning with the standard FDT magic among 154,138 listed files. An embedded, compressed or generated DTB remains possible. See [E053](../evidence/2026-12-03-mlr-w09-4.3.0.118/E053-standalone-devicetree-artifact-screen.md).

E055's recursive compatible-file listing failed before returning values. A guarded retry in [E079](../evidence/2026-12-03-mlr-w09-4.3.0.118/E079-devicetree-compatible-listing-denial.md) classified 21,410 `Permission denied` occurrences and returned no paths. No elevated or alternate access was used; the panel part remains unknown.

Huawei's official portal now lists a source package named `MLR-W09_ HarmonyOS4.3.0` (E019). This matches the device model and major OS line. The listing omits `.118`, and the extracted tree has no retained archive identity, so it does not prove that this tree matches the portal package or the running firmware.

E062 found no `.git` entries in the extracted tree, so there is no embedded commit ID to identify its exact revision. Other package metadata and a match to the running firmware remain unverified. See [E062](../evidence/2026-12-03-huawei-source-git-metadata.md).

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

Two WLAN interfaces and two `phy80211` links were visible through ordinary sysfs, but neither the network-device nor phy path exposed a detectable driver link. E047's read-only `uevent` queries for both interfaces returned errors with stderr; the text was not retained. E021's configured `HI1102_WIFI=m` and E020's empty module list do not identify the running driver. MAC addresses and network state were not read. See [E025](../evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md) and [E047](../evidence/2026-12-03-mlr-w09-4.3.0.118/E047-wlan-device-uevent.md).

`dumpsys wifi` reported the service enabled and exposed driver-version/chipset field labels, but the E046 parser did not obtain reliable values. E048 found no direct implementation for the chipset or build labels in the extracted tree. E077 maps AOSP's standard driver/firmware fields to `WifiNative`, but not the Huawei-labelled software-build fields; generic `DriverVersion` matches do not identify this device's WLAN implementation. The filtered E035 dump contained no HI1102/HiSilicon Wi-Fi token. These results do not establish connectivity or identify the active driver. See [E035](../evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md), [E046](../journal/2026-12-02-initial-investigation.md), [E048](../evidence/2026-12-03-huawei-wifi-dump-field-search.md) and [E077](../evidence/2026-12-03-mlr-w09-4.3.0.118/E077-aosp-wifi-dump-source-screen.md).

The Bluetooth manager reported `enabled=true` and adapter state `ON` on 2026-12-03. This does not establish discovery, pairing, connectivity or the controller/driver path; E021's generic `CONFIG_BT=n` remains a separate kernel-config observation. Addresses and paired-device details were omitted. See [E026](../evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md).

E027 compared 15 sensor-related options in the active config and candidate defconfig; all matched. The source Kconfig describes an enabled Huawei hall-input-hub option as an AK8789 driver and an enabled color-sensor option generically. The enabled mock-sensor option records support only. These are candidate source/config matches, not physical component identification or evidence that mock readings are active. See [E027](../evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md).

E028 found one generic Hall label in the SensorService inventory, but no AK8789 or color label. This aligns with a Hall-category entry but does not confirm the AK8789 part or exclude components exposed under another name. Names remained withheld. See [E028](../evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md).

E029 compared all enabled `CONFIG_KERNEL_CAMERA_USE_*` options: three were enabled in both the active config and candidate defconfig, with identical names and values. None selected a named camera-sensor model in that namespace. E021 records HISP350 and CamKit support; this does not identify the camera modules or rule out product/board configuration elsewhere. See [E029](../evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md).

E030 counted 15 top-level entries and 105 files through depth 3 under `/vendor/etc/camera`; none of the filenames matched the checked common sensor-model prefixes. File contents, including possible calibration data, were not read. This bounded filename check does not identify or exclude camera sensors. See [E030](../evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md).

E033 compared 15 selected Huawei and SoC audio options; all matched the candidate defconfig, including codec-less Smartstar ASP support. `/vendor/etc/audio` contained five filenames, none matching the checked audio/codec terms. No contents were read. This candidate software configuration does not identify physical codec/amplifier parts or the active route. See [E033](../evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md).

E034 scanned three small XML files under `/vendor/etc/audio` for source-derived codec/amplifier terms; none matched. Two `.omc` files were left unread. This does not identify the physical codec or active route. See [E034](../evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md).

E036 read only the first 16 bytes of those two `.omc` files; both headers were unrecognized binary data. Their contents remain unread and their purpose is unknown. See [E036](../evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md).

The live and candidate configs also match on Huawei THP support, including enabled Synaptics, Goodix, Chipone and Raydium driver families; both leave generic `INPUT_TOUCHSCREEN`, `HUAWEI_TS_KIT` and `HUAWEI_TS_KIT_3_0` disabled. The DPU MIPI, panel and composer flags match as well. These are build options, not proof of which parts are fitted. Ordinary ADB could not read the input device `name` attributes. See [E011](../evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md).

The stock vendor compatibility matrix reports VINTF 4.0, vendor NDK 31 and 11 HIDL entries: eight mandatory and three optional. Its type=device classification means those entries are checked against a framework manifest; Android 12 libvintf confirms the pairing used by E043. See [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md) and [E063](../evidence/2026-12-03-vintf-device-matrix-direction.md).

### OTA and slot metadata (E002)

**Observed:** `ro.product.ab_ota_partitions` returned `system`. The queried `ro.boot.slot_suffix`, `ro.boot.slot`, `ro.virtual_ab.enabled`, `ro.virtual_ab.compression.enabled` and `ro.build.ab_update` properties were empty on the captured MLR-W09 build.

E042 tried the read-only `bootctl get-number-slots` and `get-current-slot` getters after a model/build guard. Both returned exit 127; `command -v bootctl` found no command on the ordinary shell PATH. No absolute path, elevated access or alternate utility was tried.

**Unknown:** Classic A/B versus virtual A/B versus neither, and the current slot. Empty properties are not evidence that a feature is disabled, and the `system` OTA property does not establish a slot layout. The standard getters were unavailable in the ordinary shell. See [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) and [E042](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md).

## Known unknowns

Kernel configuration/source completeness and exact correspondence between the extracted source tree and firmware `.118` ([E003](../evidence/2026-12-02-huawei-source-tree.md), [E045](../evidence/2026-12-03-huawei-source-firmware-identifiers.md)), image formats, exact partition sizes, logical metadata and slot configuration, recovery behavior, fastboot protocol support, GSI runtime compatibility, and any supported unlock path. `/proc/cmdline`, `/proc/partitions`, `dmesg` and the E001-mapped sysfs size attributes were denied under ordinary ADB shell. See [E006](../evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md). No changes were attempted.

### Boot authorization (E010)

The stock state is locked. Current AOSP GSI guidance requires an unlocked device and includes system erasure and user-data wipe steps. The reviewed Huawei support statement says it does not provide bootloader unlock methods, but is general and Italy-localized. Huawei also documents generic HiSuite and eRecovery system restoration, warns that recovery may erase data, and says some devices do not support HiSuite restoration. Its global MatePad Mini support page lists MLR-W09, but the reviewed support pages do not confirm MLR-W09 compatibility with either restore method or provide a firmware-specific restore target. Huawei's current Mac HiSuite page lists backup/restore and file/media management, but not system recovery. See [E010](../evidence/2026-12-02-gsi-unlock-prerequisite.md), [E013](../evidence/2026-12-02-boot-path-search.md), [E016](../evidence/2026-12-02-huawei-recovery-guidance.md) and [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md). Fastboot behavior and special boot modes were not tested.

### Stock firmware distribution (G002; E098)

Huawei's global support page lists MLR-W09 under Downloads but publishes no firmware version, package hash, or standalone `.118` archive in its rendered content. Huawei's public tablet update guide directs users to the device's Software update screen. Its generic restoration guide says eligibility varies by device, the restore version cannot be selected, and eRecovery downloads the latest package information. These sources do not confirm that MLR-W09 supports either restore route or identify a restorable version. The official MLR-W09 HarmonyOS 4.3.0 source archive in E019/E085 is source code, not stock firmware. No complete, authenticated firmware package or model-specific restore target has been established. See [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md) and [E098](../evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md).

For offline compatibility analysis only, the observed Android 12 / SDK 31 and arm64 ABI map to an Android 12 gsi_arm64 test profile. E012 found all seven mandatory package names in AOSP Android 12 FCM 4 within the tablet’s vendor/ODM manifests; this was a name-only comparison. E014’s runtime lshal listing showed eight E005 entries with DC,FM tags; the three entries without FM are optional after the E100 correction. The vendor manifest declares ConfigStore 1.2 and Huawei AI under IAiEngineService/hiaiserver (E018). E100 ran formal checkvintf against the official aosp_arm64-exp app-testing image plus captured MLR-W09 vendor/ODM metadata and returned COMPATIBLE. All eight mandatory device-matrix entries are satisfied; the three optional framework entries are absent. This is not the signed gsi_arm64-user compliance image, which remains unavailable in the checked public snapshot, and the result does not establish runtime behavior or bootability. The E043 pinned base manifest contains seven mandatory tuples; a separate product-selected allocator fragment supplies the eighth. This profile is not an install recommendation.

E054 traced the pinned GSI product inheritance to base_system.mk, which selects android.hidl.allocator@1.0-service; that module attaches a framework VINTF fragment for E005's mandatory IAllocator/ashmem tuple. This is source-level evidence for the eighth mandatory tuple beyond E043's base-manifest count. E100 confirms all mandatory tuples in the separate app-testing image, but the signed compliance-GSI manifest remains unknown. The three optional E005 entries absent from E043's base manifest do not count as missing mandatory requirements. See [E054](../evidence/2026-12-03-android12-gsi-allocator-vintf-fragment.md).

E056 found the standard Android 12 ConfigStore 1.1 service module is installed as a vendor module and its inspected build definition does not attach a VINTF fragment. The selected AOSP native GPU service is a Binder service named `gpu`, not E005's HIDL `IGpuCommon/gpucommon`; 11 pinned Android 12 AOSP repository searches found no literal `IGpuCommon` match. Literal searches of the supplied Huawei source tree found no source-text references to the remaining E005 tuple names; its only `hiaiserver` hit is in an NPU driver comment. These bounded checks do not resolve the final GSI manifest or formal compatibility result. See [E056](../evidence/2026-12-03-android12-gsi-framework-hal-source-screen.md).

E049 and E054 trace the aosp_arm64 app-developer product. E061's guarded MLR-W09 query reports ro.product.first_api_level=31 and current SDK 31; AOSP defines the first property as the product's first commercial-launch API level, which points to Android 12 and supports the gsi_arm64 profile. The exact physical-unit correlation with E001 and an independent launch record remain unknown. E057 traces the android12-gsi gsi_arm64 product through base_system.mk and confirms that it also selects the allocator module with the exact framework fragment. Its ConfigStore module is vendor-side, and 11 pinned GSI-branch repository searches found no IGpuCommon or IAiEngineService source text. E100's formal result applies to the separate app-testing image; the signed compliance image and runtime compatibility remain unknown. See [E057](../evidence/2026-12-03-android12-gsi-arm64-product-closure.md) and [E061](../evidence/2026-12-03-mlr-w09-launch-api-level.md).

The public Android 12 GSI CI status response checked for E058 lists eight targets, but neither the signed `gsi_arm64-user` compliance target nor its `userdebug` variant appears in that snapshot. E099 records a standalone `checkvintf` artifact for `aosp_arm64-userdebug` build 17038929. E100 records a `COMPATIBLE` result for the separate `aosp_arm64-exp` app-testing image against captured MLR-W09 vendor/ODM metadata. The signed compliance image and manifest remain unavailable through the checked routes. See [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md), [E099](../evidence/2026-12-03-android12-checkvintf-ci-artifact.md) and [E100](../evidence/2026-12-03-android12-checkvintf-offline-result.md).

E060 enumerates E057's eleven optional product includes outside its mapped trees. Eight public font/hyphenation makefiles contain no searched E005 tuple or VINTF marker; the other three paths have no entries in the pinned default.xml project list, which contains no `<include>` elements. A separate local/vendor overlay remains unverified. See [E060](../evidence/2026-12-03-android12-gsi-external-product-includes.md).

E061 narrows the launch-profile question: the connected MLR-W09 reports first API level 31, which AOSP defines as the commercial-launch API level. Its build display ID contains E001's exact firmware label `4.3.0.118(C301E3R1P2)`. The raw display ID and serial were not retained, so the exact physical-unit correlation remains unknown. See [E061](../evidence/2026-12-03-mlr-w09-launch-api-level.md).

### Runtime display and input metadata (E017)

Ordinary ADB reports physical display dimensions of 1600x2560. The display service lists 60, 90 and 120 Hz modes, with mode 1 active at 60 Hz. Huawei publishes 2560x1600 for the global MatePad Mini, the same pixel dimensions with the axes rotated. The published flexible OLED specification does not identify the panel part fitted to this unit.

The extracted kernel tree has one DPU 700 panel profile with a matching 1600x2560 resolution: HX83121. Its 166x265 size fields are marked `FIXME`, and the setup chooses 120 or 60 Hz depending on DSC. E079 could not enumerate live panel compatibles, so this remains a source candidate rather than a panel identification. See [E080](../evidence/2026-12-03-huawei-panel-resolution-candidate.md).

`getevent -lp` reports `input_mt_wrapper` with multitouch axes and `huawei,ts_pen` with touch and XY axes. The candidate Huawei THP/TS Kit source defines and assigns those names. The physical touch-controller silicon remains unknown. Ordinary ADB could not read the event nodes' bus/vendor/product/version attributes. See [E017](../evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md). The candidate source's exact match to this firmware remains unknown.
