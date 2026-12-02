# Read-only diagnostic workflow

Owner-authorized ADB only. These are queries, not flash instructions. Check that exactly the intended device is connected; keep device serials private. Commands below do not deliberately write to device partitions or change configuration. A connected session itself may produce ordinary system logs. Stop if an operation requests elevated permissions, device state changes or unexpected access. Save output locally and review before sharing.

## Already collected (E001)

`adb shell getprop`, `adb shell cat /proc/mounts`, `adb shell ls -l /dev/block/by-name/`, `adb shell uname -a`, `adb shell cat /proc/version`, `adb shell ls -R /vendor/etc/vintf/`, `adb shell cat /vendor/etc/vintf/manifest.xml`. The full getprop and mounts outputs contain private metadata; never publish raw. `/proc/cmdline`, `/proc/partitions` and `dmesg` denied; do not retry with elevated privileges.

## Proposed, not yet executed

```sh
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.slot
adb shell getprop ro.virtual_ab.enabled
adb shell getprop ro.virtual_ab.compression.enabled
adb shell getprop ro.build.ab_update
adb shell getprop ro.product.ab_ota_partitions
adb shell cat /proc/filesystems
adb shell ls -l /sys/class/block/
adb shell cat /vendor/etc/vintf/compatibility_matrix.xml
adb shell ls -l /vendor/lib64/hw /vendor/bin/hw
```

An empty property is unknown, not false. Treat HAL directory contents as inventory only. Record permission errors. For partition sizing, only query readable sysfs metadata; no raw block reads or dumps without a separate approved plan. Do not guess the A/B scheme.

## Offline source package

Download via official portal in browser, keep archive outside repository. Use `file`, `shasum -a 256`, and `unzip -l` or `tar -tf` depending on actual format. Inspect archive paths and size before extracting in an isolated directory; do not execute scripts. Inventory Makefile/Kconfig, DTS/DTSI, defconfig, build configs and device-related filenames. Check archive licenses before distributing any file. No claim of buildability until tested offline.

## Journal format

Date, research question, model/build, tool versions, consent/scope, commands, evidence location, result, uncertainty, next step. Explicitly mark commands that were only proposed. Review privacy before committing.
