# E020: Kernel module inventory

**Capture date:** 2026-12-02

**Research question:** Does the running MLR-W09 expose loadable kernel modules or standard module directories that identify peripheral driver families?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready ADB target and exact model/device/build properties were checked before the reads; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Read `/proc/modules`, filtered `/proc/mounts` in memory, and checked standard module directories. No module binaries were read or copied. No elevated access or state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** `adb exec-out cat /proc/modules` exited 0 with zero stdout and zero stderr bytes. It listed no loadable modules at the time of the query. E004 records `CONFIG_MODULES=y` in the active kernel configuration.

**Observed:** `/vendor_dlkm` exists as a directory but was not a mountpoint in `/proc/mounts`. The captured E001 partition-name inventory has no `vendor_dlkm` entry. `/vendor_dlkm` contained an `etc` directory; `/vendor_dlkm/lib` was absent. The standard paths `/vendor/lib/modules`, `/vendor_dlkm/lib/modules`, `/odm/lib/modules`, `/system/lib/modules` and `/vendor/etc/modules.load` were not found.

No module names were available to correlate with the extracted source tree. The empty `/proc/modules` snapshot does not show whether the working peripheral drivers are built into the kernel, loaded from another path or omitted from that interface.

**Inference:** The standard Android module locations checked here offer no evidence about the tablet's Wi-Fi, Bluetooth, audio, camera or sensor driver names. E004 confirms module support is enabled in the active kernel, but this snapshot does not show an active loadable module.

**Unknown:** Built-in versus separately loaded driver selection, whether module images exist outside the checked paths, and which exact peripheral parts are fitted.

**Not tested:** Module insertion, removal, loading, builds, peripheral operation or any device state change.

## Reproduction notes

Before each query, the single ready target and MLR-W09/HWMLR/build properties were checked. Serial omitted. Output was reduced in memory to row counts, path status and mountpoint/filesystem pairs.

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> exec-out cat /proc/modules
adb -s <serial> exec-out cat /proc/mounts
adb -s <serial> shell ls -ld /vendor_dlkm /vendor_dlkm/etc /vendor_dlkm/lib /vendor_dlkm/lib/modules
adb -s <serial> shell ls -ld /vendor/lib /vendor/lib/modules /vendor/etc/modules.load
adb -s <serial> shell ls -1 /odm/lib/modules /system/lib/modules
```

The module and mount data were parsed in memory. Only module names, relevant mountpoint/filesystem pairs and path-presence results were eligible for output; no raw `/proc` contents were saved.
