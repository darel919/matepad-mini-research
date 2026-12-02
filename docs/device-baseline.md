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

## Known unknowns

Kernel configuration/source completeness, image formats, exact partition sizes, logical metadata and slot configuration, recovery behavior, fastboot protocol support, GSI runtime compatibility, and any supported unlock path. `/proc/cmdline`, `/proc/partitions` and `dmesg` were denied under ordinary ADB shell. No changes were attempted.
