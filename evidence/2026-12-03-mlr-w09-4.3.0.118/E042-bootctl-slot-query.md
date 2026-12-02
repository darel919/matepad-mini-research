# E042: Boot-control slot query

**Capture date:** 2026-12-03

**Research question:** Can the ordinary boot-control HAL getters identify the MLR-W09's slot count and currently running slot after E002's OTA properties returned empty?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard confirmed one ready device and matched model, device and firmware; serial not retained.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Ran only `bootctl get-number-slots`, `bootctl get-current-slot` and a shell PATH lookup. No setter, root command, special boot mode or device change was used. The slot layout remains unknown.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The [AOSP `bootctl` source](https://android.googlesource.com/platform/system/extras/%2B/main/bootctl/bootctl.cpp), accessed 2026-12-03, describes `get-number-slots` and `get-current-slot` as getters that print HAL results; it lists setters as separate commands. The inspected file blob identifier is `1bf91815a2b7a130360ae579f4617c0023d0fdb5`. The Android 12 branch page could not be opened by the browser tool, so this source review establishes command semantics from current AOSP, not the exact device implementation.

**Observed:** The target guard matched MLR-W09 / HWMLR / firmware 4.3.0.118. Both getter commands returned exit 127 with no stdout and stderr present; the stderr text was not retained. A separate ordinary shell `command -v bootctl` returned exit 0 with no path. No alternate path or privilege method was tried.

**Inference:** The standard boot-control getters were not available through the device shell PATH during this capture. No slot count or current slot was obtained. This does not distinguish a missing binary from other reasons for the command failure.

**Unknown:** Classic A/B, virtual A/B or non-A/B layout; current slot; whether a boot-control service exists outside the unavailable command path.

**Not tested:** Alternate utilities or executable paths, raw partition reads, Fastboot/recovery modes, boot changes or writes.

## Reproduction

The host-side guard required exactly one ready ADB device and checked `ro.product.model`, `ro.product.device` and `ro.build.display.id` before running the normalized queries below. The serial was kept in memory only.

```sh
adb devices
adb -s <target> shell getprop ro.product.model
adb -s <target> shell getprop ro.product.device
adb -s <target> shell getprop ro.build.display.id
adb -s <target> shell bootctl get-number-slots
adb -s <target> shell bootctl get-current-slot
adb -s <target> shell sh -c 'command -v bootctl'
```

Sanitized output:

```text
target_guard=matched MLR-W09 / HWMLR / 4.3.0.118
adb_version=Android Debug Bridge version 1.0.41
get_number_slots_exit=127
get_number_slots_stdout=empty_or_non_numeric
get_number_slots_stderr_present=true
get_current_slot_exit=127
get_current_slot_stdout=empty_or_non_numeric
get_current_slot_stderr_present=true
bootctl_path=not_on_shell_PATH
path_lookup_exit=0
path_lookup_stderr_present=false
```
