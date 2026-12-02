# E006: Sysfs partition-size queries

**Capture date:** 2026-12-02

**Research question:** Can ordinary ADB shell read sysfs size values for the principal E001 partition mappings?

**Device/build:** MLR-W09 / HWMLR, 4.3.0.118(C301E3R1P2).

**Authorization and scope:** Owner-authorized, read-only ADB. A sanitized device count and model/build check confirmed one ready target. Only `/proc/filesystems` and five sysfs `size` attributes were queried. No block contents were read, and no elevated access or alternate sysfs path was tried.

## Results

`/proc/filesystems` returned `ext4`, `f2fs` and `erofs` among its registered filesystems. The command exited 0.

Each sysfs `size` query exited 1 with `Permission denied`:

| E001 mapping | Sysfs path | Result |
|---|---|---|
| `super` | `/sys/class/block/sdd85/size` | Permission denied |
| `system` | `/sys/class/block/dm-0/size` | Permission denied |
| `vendor` | `/sys/class/block/dm-3/size` | Permission denied |
| `odm` | `/sys/class/block/dm-4/size` | Permission denied |
| `userdata` | `/sys/class/block/sdd88/size` | Permission denied |

**Observed:** Ordinary ADB shell cannot read these sysfs size attributes on this build.

**Unknown:** Partition sizes. No retry with elevated access, alternate paths or raw block reads was attempted.

## Commands

The connected-device check found one row in state `device`, no other rows, and matching model/build properties. Serial omitted.

```sh
adb shell cat /proc/filesystems
adb shell cat /sys/class/block/sdd85/size
adb shell cat /sys/class/block/dm-0/size
adb shell cat /sys/class/block/dm-3/size
adb shell cat /sys/class/block/dm-4/size
adb shell cat /sys/class/block/sdd88/size
```

Host: Android Debug Bridge 1.0.41 on macOS 27.2.1. No stderr accompanied the filesystem-list query. The five size-query permission errors are recorded above.
