# E051: Device-tree source string match

**Capture date:** 2026-12-03

**Research question:** Do the live device-tree root `model` or `compatible` strings occur literally in the owner-supplied extracted Huawei source tree's DTS/DTSI files?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The guard required exactly one ready target and checked model, device and firmware. The host read only `/sys/firmware/devicetree/base/model` and `/sys/firmware/devicetree/base/compatible`, then compared their NUL-delimited byte strings in memory against every `.dts` and `.dtsi` file in the extracted tree. Property values were not printed, saved or passed to child processes. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard matched MLR-W09 / HWMLR / firmware 4.3.0.118. Both device-tree reads exited 0. Ripgrep listed 8,273 `.dts`/`.dtsi` files across the extracted tree; the host read all 8,273 without error. Neither live property string matched any file literally.

**Inference:** The extracted tree contains no literal source match for the live root `model` or `compatible` strings in its DTS/DTSI files. This weakens a direct source-to-device-tree link but does not rule out macros, generated sources, escaped representations, or definitions outside those file types.

**Unknown:** Whether a generated or preprocessed device tree in Huawei's build would correspond to the live tree; exact source revision and product overlay.

**Not tested:** Binary DTB files, other source-file types, a full device-tree build, raw device-tree capture or device changes.

## Reproduction notes

After `adb devices -l` and read-only identity checks, the collector ran:

```sh
adb -s <target> exec-out cat /sys/firmware/devicetree/base/model
adb -s <target> exec-out cat /sys/firmware/devicetree/base/compatible
rg --files --hidden --no-ignore --glob '!**/.git/**' --glob '*.dts' --glob '*.dtsi' .
```

Python compared the property bytes against each listed source file in memory and printed only file counts and match counts. It retained no property value or raw device output.
