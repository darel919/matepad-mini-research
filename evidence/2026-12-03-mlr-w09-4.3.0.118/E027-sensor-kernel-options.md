# E027: Sensor kernel options

**Capture date:** 2026-12-03

**Research question:** Which sensor-related options in the candidate Huawei defconfig also appear in the active kernel config, and do their source descriptions identify candidate sensor families?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before reading `/proc/config.gz`. It parsed the active config in memory and printed only 15 allowlisted symbols. No full config or raw device output was saved. Offline source inspection read selected Kconfig text only; no source scripts or binaries were executed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1, ripgrep 15.2.0. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed and `/proc/config.gz` was read successfully. All 15 selected symbols were `y` in both the active config and `kernel/arch/arm64/configs/merge_charlotte_defconfig`:

```text
CONFIG_HID_SENSOR_HUB=y
CONFIG_HID_SENSOR_CUSTOM_SENSOR=y
CONFIG_HUAWEI_HALL_INTERFACE=y
CONFIG_HUAWEI_HALL_INPUTHUB=y
CONFIG_HUAWEI_SENSORS_INPUT_INFO=y
CONFIG_SENSORS_COLOR_AP=y
CONFIG_INPUTHUB_MOCK_SENSOR=y
CONFIG_SENSORHUB_VERSION=y
CONFIG_SENSOR_DIRECT_CHANNEL=y
CONFIG_THERMAL_TSENSOR=y
CONFIG_THERMAL_PERIPHERAL_HIGHRESTEMP=y
CONFIG_HUAWEI_TEMP_CONTROL=y
CONFIG_HUAWEI_BATTERY_TEMP=y
CONFIG_HUAWEI_BATTERY_TEMP_FITTING=y
CONFIG_KERNEL_CAMERA_SENSORMOTOR=y
```

**Observed:** The candidate source's `drivers/huawei_platform/sensor/hall/Kconfig` describes `HUAWEI_HALL_INPUTHUB` as a light-hall AK8789 driver. `drivers/huawei_platform/sensor/color_sensor/Kconfig` labels `SENSORS_COLOR_AP` as an XYZ color sensor without naming an exact part. `drivers/hid/Kconfig` describes the HID sensor hub and custom-sensor framework. The input-hub Kconfig describes `INPUTHUB_MOCK_SENSOR` as mock-sensor feature support.

**Inference:** The running kernel config and candidate defconfig enable the same hall, color-sensor, HID sensor-hub, thermal and input-hub feature families. AK8789 is a candidate hall-driver identity in this source tree, not confirmation that the tablet contains that part. The `INPUTHUB_MOCK_SENSOR=y` option establishes configured support only; it does not show that mock readings are active. These matches strengthen selected-config correspondence but do not establish that the supplied tree is the exact `.118` source.

**Unknown:** Physical sensor parts, runtime driver bindings, whether mock-sensor support is used, and exact source revision correspondence.

**Not tested:** Sensor activation, event data, calibration, physical part identity, Kconfig resolution, builds or device changes.

## Reproduction notes

The guarded device commands were:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> exec-out cat /proc/config.gz
```

The config stream was decompressed and compared in a Python standard-library parser against only the 15 listed symbols in `kernel/arch/arm64/configs/merge_charlotte_defconfig`. Kconfig files were read as text. No raw config was retained. The completed host collector's exit status was not captured separately.
