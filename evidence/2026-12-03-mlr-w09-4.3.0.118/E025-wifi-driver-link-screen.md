# E025: Wi-Fi driver-link screen

**Capture date:** 2026-12-03

**Research question:** Does ordinary sysfs metadata expose the driver link for the tablet's WLAN interfaces?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before listing `/sys/class/net` and checking WLAN driver links. Interface names, addresses, full sysfs paths and raw output were omitted. No network data, elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected identity properties matched. `/sys/class/net` contained two interface names matching the `wlan` plus digits pattern. A `phy80211` link was detected for each. Ordinary shell did not detect either `<wlan-interface>/device/driver` or `<phy80211>/device/driver` as an existing driver path or symlink. No driver basename was returned. The WLAN interfaces' MAC addresses and network state were not queried.

**Inference:** This sysfs screen does not identify the running Wi-Fi driver. E021 shows `CONFIG_HI1102_WIFI=m` in both the active config and candidate defconfig, while E020's `/proc/modules` snapshot listed no loaded modules. Neither establishes whether HI1102 supplies the running WLAN interfaces.

**Unknown:** The driver bound to either WLAN interface, whether the checked paths are absent or restricted, the underlying connectivity hardware and Wi-Fi operation.

**Not tested:** Network connectivity, interface state, MAC addresses, Wi-Fi scans, association, traffic, module loading or device changes.

## Reproduction notes

After `adb devices` and read-only identity checks, the collector ran:

```sh
adb -s <serial> shell ls -1 /sys/class/net
adb -s <serial> shell readlink -f /sys/class/net/<wlan-interface>/device/driver
adb -s <serial> shell test -e /sys/class/net/<wlan-interface>/device/driver
adb -s <serial> shell test -L /sys/class/net/<wlan-interface>/device/driver
adb -s <serial> shell readlink -f /sys/class/net/<wlan-interface>/phy80211
adb -s <serial> shell test -e /sys/class/ieee80211/<phy>/device/driver
adb -s <serial> shell test -L /sys/class/ieee80211/<phy>/device/driver
```

The serial, interface names and resolved paths were handled in memory and omitted. The shell checks did not detect driver links under the tested paths. A negative `test -e`/`test -L` result does not distinguish absence from access restriction. No alternate privilege or access path was attempted.
