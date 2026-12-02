# E032: Sysfs driver registry screen

**Capture date:** 2026-12-03

**Research question:** Can ordinary sysfs driver registries connect the candidate Hall/color sensor drivers to bound tablet devices?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before listing platform, I²C and SPI driver registries. It filtered names in memory and attempted to count device symlinks only for candidate-family entries. Driver names, device symlink names, full paths and raw errors were not printed or saved. No elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. The parent registries listed 300 platform, 83 I²C and 2 SPI driver entries. Candidate-pattern filtering found directories to inspect, but `find` returned non-zero with stderr for 27 platform and one I²C directory. Those error messages were not retained; no bound-device counts or driver names were obtained.

**Observed:** Offline source inspection found that `drivers/huawei_platform/sensor/hall/Makefile` builds `ak8789.o` under `CONFIG_HUAWEI_HALL_INPUTHUB`; `ak8789.c` uses the driver name macro defined as `hall,sensor`. The color-sensor Makefile lists seven candidate I²C driver objects under `CONFIG_SENSORS_COLOR_AP`. E027 records these options enabled in the active and candidate configs.

**Inference:** The source/config combination identifies possible driver implementations, including an AK8789 hall driver, but this registry screen does not show which drivers registered or bound to physical devices. The non-zero errors do not establish that drivers or hardware are absent.

**Unknown:** Which candidate driver names are registered, bound-device links, exact physical Hall/color sensor parts, and whether the errors reflect access limits or another cause.

**Not tested:** Device binding through another access method, sensor operation, driver loading or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell ls -1 /sys/bus/platform/drivers
adb -s <serial> shell ls -1 /sys/bus/i2c/drivers
adb -s <serial> shell ls -1 /sys/bus/spi/drivers
adb -s <serial> shell find /sys/bus/<bus>/drivers/<candidate> -maxdepth 1 -type l
```

The Python standard-library filter matched broad candidate-family terms and counted returned symlink names only. Names and errors were discarded. After the non-zero directory results, no alternate access method or privilege level was tried. Source files were read offline as text; no scripts or binaries were executed. The completed host collector's exit status was not captured separately.
