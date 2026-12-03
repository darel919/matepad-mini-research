# E072: Vendor graphics library filenames

**Capture date:** 2026-12-03

**Research question:** Which graphics hardware-library filenames are present in the stock MLR-W09 vendor directories?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. The collector required exactly one ready device and checked model, device ID, SDK and firmware marker. It listed only `/vendor/lib64/hw` and `/vendor/lib/hw`, then retained basenames matching graphics-related terms. No library contents were read or executed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Both directory listings exited 0 with no stderr. Each contained the same four selected names:

```text
gralloc.Kirin9010B.so
gralloc.default.so
hwcomposer.Kirin9010B.so
vulkan.hvgr_v200.so
```

A targeted `ls -l` query reported `vulkan.hvgr_v200.so` as a regular file in both directories. `/vendor/lib/hw` reported 2,570,812 bytes; `/vendor/lib64/hw` reported 4,247,976 bytes. No library data was read.

**Inference:** The stock vendor directory contains a Vulkan HAL library whose basename matches the `ro.hardware.vulkan=hvgr_v200` property from E070. E073's global load counters do not identify whether these exact file paths supplied those loads.

**Unknown:** Library contents, hashes, mapping to the recorded loads, and behavior under a GSI.

**Not tested:** ELF inspection, Vulkan enumeration, graphics workloads, GSI boot or device changes.

## Reproduction

The collector guarded the two directory listings with the target checks recorded in E070. It ran `adb -s <private-serial> shell ls -1 <directory>` for `/vendor/lib64/hw` and `/vendor/lib/hw`, captured output in memory and retained only names matching `vulkan`, `egl`, `gles`, `gralloc`, `composer` or `gpu`.

It then ran `adb -s <private-serial> shell ls -l /vendor/lib64/hw/vulkan.hvgr_v200.so /vendor/lib/hw/vulkan.hvgr_v200.so` and retained only file modes, sizes and basenames.
