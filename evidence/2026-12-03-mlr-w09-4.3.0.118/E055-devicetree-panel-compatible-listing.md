# E055: Device-tree panel compatible listing attempt

**Capture date:** 2026-12-03

**Research question:** Can ordinary read-only ADB enumerate live device-tree `compatible` properties and compare them in memory with the panel drivers in the supplied Huawei source tree?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The collector's identity guard matched the model, device and firmware and found exactly one ready target.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The query listed files named `compatible` under `/sys/firmware/devicetree/base`; the planned in-memory comparison with the candidate kernel panel-driver table did not run. Property values, serial and raw command output were not retained. No device state changed.

**Tools:** ADB command invoked through platform-tools; exact ADB/platform-tools version was not captured for this attempt. Source inspection used the extracted Huawei tree. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The source driver match table in `kernel/drivers/video/fbdev/dkmd/connector/panel/panel_drv.c` has 14 non-fake panel entries. The guarded device-tree enumeration command, `adb shell find /sys/firmware/devicetree/base -type f -name compatible`, exited 1 and had stderr. The collector retained only `devicetree_list_exit=1 stderr_present=True`; it discarded the stderr text and listed values. The comparison did not run.

**Unknown:** Why the listing command exited 1, whether it was a permission denial, whether live properties match any source entry, and the fitted panel part number. The error cause cannot be reconstructed from the retained output.

**Inference:** No live compatible value was read, so this attempt identifies no panel candidate. E017's panel part number remains unknown.

**Not tested:** Reading property values, retrying through another path, privileged access, display-status operations or any device change.

## Reproduction

The only device command run for this experiment was:

```sh
adb shell find /sys/firmware/devicetree/base -type f -name compatible
```

The target identity guard passed before this command. Its sanitized result was `devicetree_list_exit=1 stderr_present=True`. The stderr contents were not retained. The property-reading stage was not run.
