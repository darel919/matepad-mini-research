# E029: Camera sensor config screen

**Capture date:** 2026-12-03

**Research question:** Does the active kernel config enable named camera-sensor options in the candidate source tree's `CONFIG_KERNEL_CAMERA_USE_*` namespace?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before reading `/proc/config.gz`. It compared only the enabled `CONFIG_KERNEL_CAMERA_USE_*` symbol sets in memory and printed aggregate counts; no full config or camera names from device output were saved. No elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed and `/proc/config.gz` was read successfully. The active config had three enabled `CONFIG_KERNEL_CAMERA_USE_*` options; the candidate defconfig also had three. All three names and values matched. In both configs, zero enabled options in this namespace identified a named camera-sensor model. E021 separately records the matched HISP350 and CamKit flags; the third enabled option is the generic misc-device option.

**Inference:** The live config matches the candidate's HISP350/CamKit camera framework selection within this namespace, but it provides no enabled sensor-model selection here. The exact camera modules may instead be described by omitted product configuration, board data, firmware metadata or another source path; this screen does not search those inputs or establish the fitted cameras.

**Unknown:** Camera sensor models, logical-to-physical mappings, omitted product/board configuration and exact source revision correspondence.

**Not tested:** Camera HAL behavior, opening cameras, image capture, Kconfig resolution, builds or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector read:

```sh
adb -s <serial> exec-out cat /proc/config.gz
```

The Python standard-library collector decompressed the stream in memory and compared enabled symbols with the same prefix against `kernel/arch/arm64/configs/merge_charlotte_defconfig`. It printed counts only; no full config or symbol names were retained from the active device stream. The completed host collector's exit status was not captured separately.
