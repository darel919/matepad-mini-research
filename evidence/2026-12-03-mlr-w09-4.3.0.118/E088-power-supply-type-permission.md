# E088: Power-supply type attribute permission

**Capture date:** 2026-12-03

**Research question:** Can ordinary shell read a single power-supply attribute when the endpoint's `uevent` file is restricted?

**Device/build:** MLR-W09 / HWMLR, `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, read-only ADB. The host confirmed exactly one ready target and matched the model, device, display ID and incremental build property. It attempted only `/sys/class/power_supply/Battery/type`. After that read was denied, collection stopped. No alternate access path or elevated command was used.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** The identity guard passed. Reading `/sys/class/power_supply/Battery/type` through ordinary `adb shell cat` returned `Permission denied`. No attribute value was read or retained.

**Inference:** The individual-file approach did not expose this attribute on the connected build. E083's seven power-supply names remain the only accessible endpoint metadata; no battery or charger model was identified.

**Unknown:** Whether other power-supply attributes are readable; exact gauge and charger drivers; physical battery and charger parts.

**Not tested:** Other attribute paths, elevated reads, bugreport-derived power values, charging behavior or device changes.

## Reproduction

The guarded collector confirmed the expected device/build, then ran:

```sh
adb -s <private-serial> shell cat /sys/class/power_supply/Battery/type
```

Sanitized result: `permission denied; exit=1`. The serial and raw stderr were discarded. Collection stopped after this denial.

**Next:** Leave power-supply attributes and fitted parts unknown. Do not retry this denied path with elevated access.
