# E021: Peripheral kernel configuration comparison

**Capture date:** 2026-12-02

**Research question:** Do selected active kernel configuration values for wireless, audio, camera and sensor-hub support match the owner-supplied Huawei defconfig?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required one ready target and checked the expected model, device and build properties before reading `/proc/config.gz`. The compressed config was parsed in memory; only 18 allowlisted symbols were printed. No full config, serial, property output or raw device output was saved. No elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected model, device and firmware properties matched. `/proc/config.gz` was read and decompressed successfully. All 18 selected symbols have the same value in the active config and `merge_charlotte_defconfig`:

```text
CONFIG_HISI_WIFI7_MLO=y
CONFIG_HW_WIFI=y
CONFIG_HI1102_WIFI=m
CONFIG_HI1102_WIFI_HMAC=y
CONFIG_HI1102_WIFI_WAL=y
CONFIG_HI1102_WIFI_MAIN=y
CONFIG_BT=n
CONFIG_HUAWEI_BTB_CHECK=y
CONFIG_SOUND=y
CONFIG_HUAWEI_AUDIO=y
CONFIG_AUDIOKIT=y
CONFIG_KERNEL_CAMERA=y
CONFIG_KERNEL_CAMERA_ISPV350=y
CONFIG_KERNEL_CAMERA_USE_HISP350=y
CONFIG_KERNEL_CAMERA_USE_CAMKIT=y
CONFIG_SENSORHUB_VERSION=y
CONFIG_INPUTHUB_SENSORHUB_IPC=n
CONFIG_HUAWEI_SENSORS_INPUT_INFO=y
```

**Inference:** This selected config agreement further supports E003's link between the extracted source tree and the tablet's kernel platform. Huawei Wi-Fi support is configured, with `HI1102_WIFI` set as a module; E020 found no loaded module records or standard module directories, so this does not identify the running Wi-Fi implementation. Generic Bluetooth support is unset while Huawei Bluetooth-related build support is enabled; that combination does not establish whether Bluetooth works or which controller is fitted. The audio and camera options identify enabled framework/driver families, not the tablet's exact codec, ISP-connected camera sensors or fitted hardware. Sensor-hub version support is enabled, while the named IPC debug channel is disabled; these flags do not identify physical sensors.

**Unknown:** Exact wireless and Bluetooth hardware/driver in use, audio codec and amplifier parts, camera sensor models, sensor inventory, and whether this defconfig is the exact source revision for firmware `.118`.

**Not tested:** Peripheral operation, module loading, camera capture, audio playback, sensor reads, Kconfig resolution, builds or device changes.

## Reproduction notes

The guarded read used these device commands, selecting the serial in memory and omitting it from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> exec-out cat /proc/config.gz
```

The final command's byte stream was consumed by a Python standard-library gzip/config parser. It emitted values only for the 18 symbols listed above. The candidate values were parsed offline from `kernel/arch/arm64/configs/merge_charlotte_defconfig`; no vendor scripts or binaries were executed. No raw config stream was retained. Exit status for the completed host collector was not captured separately.

Host tool versions were read with `adb version`, `python3 --version` and `sw_vers -productVersion`. The ADB output identified platform-tools `37.0.1-15733141`, Python `3.14.4` and macOS `27.2.1`.
