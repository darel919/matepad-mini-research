# E086: Slot properties and ordinary-shell command-line screen

**Capture date:** 2026-12-03

**Research question:** Do world-readable boot properties or `/proc/cmdline` disclose the MLR-W09 slot suffix or A/B update layout?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The host required exactly one ready target and verified model, device and firmware before the metadata queries. It retained only allowlisted properties and an error classification; the ADB serial, raw command line and raw error text were not saved. After `/proc/cmdline` was denied, collection stopped. No fstab or input-device file was read, and no elevation or alternate access path was tried.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The identity guard matched the expected MLR-W09 / HWMLR / firmware. `getprop ro.boot.slot_suffix` and `getprop ro.build.ab_update` each exited 0 with an empty value. `getprop ro.boot.dynamic_partitions` exited 0 and returned `true`. Reading `/proc/cmdline` with ordinary `adb shell cat` exited 1; stderr contained `Permission denied`. No command-line value was read or retained.

**Inference:** The dynamic-partitions property corroborates the existing baseline, but the empty slot properties and denied command line do not resolve A/B slot layout.

**Unknown:** Slot suffix, A/B update status, relevant fstab entries, and readable touch/stylus input-device names.

**Not tested:** `/vendor/etc/fstab.*`, `/proc/bus/input/devices`, elevated access, alternate paths, bugreport, device toggles or any device-state change.

## Reproduction

After confirming exactly one ready target and verifying `ro.product.model=MLR-W09`, `ro.product.device=HWMLR` and both known build markers, the collector issued:

```sh
adb -s <private-serial> shell getprop ro.boot.slot_suffix
adb -s <private-serial> shell getprop ro.build.ab_update
adb -s <private-serial> shell getprop ro.boot.dynamic_partitions
adb -s <private-serial> shell cat /proc/cmdline
```

Sanitized output:

```text
ro.boot.slot_suffix=<empty>; exit=0
ro.build.ab_update=<empty>; exit=0
ro.boot.dynamic_partitions=true; exit=0
/proc/cmdline: permission denied; exit=1
```

**Next:** Keep the slot layout unknown. Do not retry the denied command-line read through another privilege or access path.
