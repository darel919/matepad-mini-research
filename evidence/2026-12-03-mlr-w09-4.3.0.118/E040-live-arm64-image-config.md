# E040: Live ARM64 image configuration

**Capture date:** 2026-12-03

**Research question:** Does the running MLR-W09 config enable the same `CONFIG_ARM64_LZ4` option as the candidate `merge_charlotte_defconfig` used in E039?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard confirmed one ready device and matched model, device and firmware; serial not retained.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The guard queried model/device/build properties, then read `/proc/config.gz`. The host decompressed the config in memory and printed only the allowlisted `CONFIG_ARM64_LZ4` line and its candidate-config comparison. No raw config or serial was saved or printed. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The live config and candidate `merge_charlotte_defconfig` both report `CONFIG_ARM64_LZ4=y`; the filtered comparison returned `selected_config_match=true`. No stderr output appeared. The wrapper's exit status was not separately retained.

**Inference:** The running firmware and candidate config agree on this image-compression option. Together with E039, this is consistent with the candidate `Image.lz4` default target. One matching option does not establish that the candidate tree, full config or artifact produced the running kernel.

**Unknown:** Exact source revision, complete config identity, firmware build target and kernel artifact consumed by the vendor boot-image process.

**Not tested:** Kernel compilation, artifact inspection, image packaging, booting or device changes.

## Reproduction

The host-side guard required exactly one ready ADB device, checked `ro.product.model`, `ro.product.device` and `ro.build.display.id`, and stopped unless they matched the intended MLR-W09 / HWMLR / `4.3.0.118` target. The serial was kept in memory only. It then ran the following normalized ADB queries:

```sh
adb devices
adb -s <target> shell getprop ro.product.model
adb -s <target> shell getprop ro.product.device
adb -s <target> shell getprop ro.build.display.id
adb -s <target> exec-out cat /proc/config.gz
```

The config stream was decompressed and filtered in memory. Only the matching config line was printed; the full config was not saved.

Sanitized output:

```text
target_guard=matched MLR-W09 / HWMLR / 4.3.0.118
adb_version=Android Debug Bridge version 1.0.41
model_property=MLR-W09
live_CONFIG_ARM64_LZ4=y
candidate_CONFIG_ARM64_LZ4=y
selected_config_match=true
```
