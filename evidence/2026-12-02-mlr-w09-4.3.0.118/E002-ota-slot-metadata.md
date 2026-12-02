# E002 — Read-only OTA slot metadata

**Capture date:** 2026-12-02 (host date; device capture time was not separately logged)

**Device:** MLR-W09 / HWMLR, firmware 4.3.0.118(C301E3R1P2)

**Question:** Do the documented read-only OTA properties identify a classic A/B or virtual A/B slot layout?
**Scope:** Owner-authorized, read-only ADB metadata queries. No state-changing commands were run.

## Provenance

The connected device reported the expected model and build. `adb devices` returned one row with state `device` and no other rows. The serial was omitted.

Host tools:

| Tool | Version/result |
|---|---|
| Android Debug Bridge | 1.0.41 |
| Host OS (`sw_vers -productVersion`) | 27.2.1 |

Collector: Codex agent (GPT-6-luna). The owner authorized the live probe; no separate human review of this result was recorded.

## Commands and sanitized output

`adb version` returned `Android Debug Bridge version 1.0.41`. `sw_vers -productVersion` returned `27.2.1`. Both succeeded.

`adb devices` succeeded. Sanitized output: one device row, one ready device, zero rows in other states. Device serial omitted.

Each `adb shell getprop <property>` command below exited 0. No stderr was observed.

| Command | Output |
|---|---|
| `adb shell getprop ro.product.model` | `MLR-W09` |
| `adb shell getprop ro.product.device` | `HWMLR` |
| `adb shell getprop ro.product.board` | `MLR` |
| `adb shell getprop ro.build.display.id` | `MLR-W09 4.3.0.118(C301E3R1P2)` |
| `adb shell getprop ro.build.version.incremental` | `104.3.0.118C301` |
| `adb shell getprop ro.boot.slot_suffix` | empty |
| `adb shell getprop ro.boot.slot` | empty |
| `adb shell getprop ro.virtual_ab.enabled` | empty |
| `adb shell getprop ro.virtual_ab.compression.enabled` | empty |
| `adb shell getprop ro.build.ab_update` | empty |
| `adb shell getprop ro.product.ab_ota_partitions` | `system` |

## Result and limits

**Observed:** The five slot and virtual A/B properties returned empty strings with successful command status. `ro.product.ab_ota_partitions` returned `system`.

**Inference:** These property results do not identify the device's slot layout. An empty property is unknown, not false; the `system` OTA property alone does not establish classic A/B or virtual A/B.

**Unknown:** Whether this build uses classic A/B, virtual A/B, or neither. No boot, recovery, partition contents, or write behavior was tested. Existing E001 partition aliases are inventory only and do not resolve this question.
