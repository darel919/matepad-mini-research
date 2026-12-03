# E079: Device-tree compatible listing permission denial

**Capture date:** 2026-12-03

**Research question:** What caused E055's guarded read-only attempt to enumerate live device-tree `compatible` files to fail?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The guard matched the model, device and both firmware markers and found exactly one ready ADB target.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Repeated only E055's recursive `find` listing with stderr captured in memory and classified. No property contents, file paths, serial or raw error text were retained. No elevated command or alternate access path was used.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** One ready device passed the identity guard. The exact E055 command, `adb shell find /sys/firmware/devicetree/base -type f -name compatible`, exited 1, returned zero compatible paths, and produced 21,410 occurrences of `Permission denied` in stderr. Other error categories had zero occurrences. Raw paths and errors were discarded.

**Inference:** Ordinary shell cannot recursively enumerate this device-tree tree. E050 could read the root `model` and `compatible` properties, but this recursive listing exposes no panel compatible values. The panel part remains unknown.

**Unknown:** Whether any individual device-tree nodes are readable through the permitted shell and whether their values match a source panel driver. This attempt did not inspect individual nodes.

**Not tested:** Elevated access, alternate proc/sys paths, a different reader, panel operations or device changes.

## Reproduction

The collector checked that `adb devices` contained exactly one row in state `device`, then read `ro.product.model`, `ro.product.device` and `ro.build.display.id` in memory. It required `MLR-W09`, `HWMLR`, `4.3.0.118` and `C301E3R1P2` before running:

```sh
adb shell find /sys/firmware/devicetree/base -type f -name compatible
```

The collector retained only the exit status, count of returned paths and counts of allowlisted stderr categories. `find_exit=1`, `compatible_paths=0`, `permission_denied=21410`; no other classified error category occurred. The identity queries exited successfully. No raw command output was saved.

**Next:** Keep the panel identity unknown. Do not retry through elevated or alternate access; continue with independent source-only work.
