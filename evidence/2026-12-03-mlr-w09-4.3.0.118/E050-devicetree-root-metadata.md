# E050: Device-tree root metadata screen

**Capture date:** 2026-12-03

**Research question:** Do the live device-tree root `model` or `compatible` properties contain a known MLR-W09, Huawei, Kirin or candidate-source marker?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The guard required exactly one ready target and checked the expected model, device and firmware. Read only `/sys/firmware/devicetree/base/model` and `/sys/firmware/devicetree/base/compatible`. An initial value allowlist emitted no strings; a follow-up retained byte lengths, printable-string counts and booleans for known markers only. Raw property values were not printed or saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard matched MLR-W09 / HWMLR / firmware 4.3.0.118. Each path read exited 0 without stderr in both passes. `model` returned 60 bytes and one NUL-delimited item; `compatible` returned 65 bytes and one NUL-delimited item. At least 95% of the bytes in each value were ASCII-printable. Neither contained any of these searched markers: `huawei`, `hisilicon`, `kirin`, `mclaren`, `mlr-w09`, `mlr_w09`, `charlotte`, `9010b` or `csv2`.

**Inference:** The root properties do not directly match the known device and candidate-source labels in E001/E003. This does not establish that the live device tree lacks a useful board identity under another name.

**Unknown:** The property values themselves, the exact device-tree target, whether an overlay contributes board-specific data, and correspondence to the extracted source tree.

**Not tested:** Other device-tree paths, raw device-tree capture, privileged access or device changes.

## Reproduction notes

After the ADB target guard, the collector ran:

```sh
adb -s <target> exec-out cat /sys/firmware/devicetree/base/model
adb -s <target> exec-out cat /sys/firmware/devicetree/base/compatible
```

The host split NUL-delimited strings in memory and retained only lengths, printability and known-marker booleans. No raw property value or serial was retained.
