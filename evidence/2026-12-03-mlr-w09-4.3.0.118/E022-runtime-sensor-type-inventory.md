# E022: Runtime sensor type inventory

**Capture date:** 2026-12-03

**Research question:** Which standard sensor categories does the running Android SensorService advertise, and can this inventory identify the physical sensor parts?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before calling `dumpsys sensorservice`. It parsed only the sensor-list section in memory. Sensor names, vendor strings, handles, client details and raw output were not printed or saved. No elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected identity properties matched. `adb shell dumpsys sensorservice` exited 0 with no stderr. The filtered sensor list contained 25 entries. An in-memory allowlist mapped 22 entries to 10 standard categories; 3 type values were left unnamed:

| Sensor category | Entries |
|---|---:|
| Accelerometer | 2 |
| Gyroscope | 3 |
| Magnetic field | 2 |
| Proximity | 1 |
| Light | 1 |
| Gravity | 2 |
| Linear acceleration | 2 |
| Rotation vector | 6 |
| Orientation | 2 |
| Step or motion | 1 |
| Other or vendor-defined types, names withheld | 3 |

**Inference:** The framework advertises multiple standard motion and environmental sensor categories. The inventory can include virtual or fused sensors, so 25 entries do not mean 25 physical parts. The aggregate type counts do not identify the sensor vendor, model, exact physical inventory, or driver bindings.

**Unknown:** Sensor names and vendors, which entries are physical versus virtual, physical component models, sensor accuracy and whether each sensor returns valid readings.

**Not tested:** Sensor activation, event values, sampling, calibration, HAL behavior, power use or any device state change.

## Reproduction notes

Before the query, `adb devices` and these read-only identity checks were run. The serial was selected in memory and omitted from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell dumpsys sensorservice
```

The `dumpsys` output was parsed by a Python standard-library collector. It selected the sensor-list section, classified only allowlisted standard type labels and emitted aggregate counts. Names, handles, vendor strings and client information remained in memory and were discarded. The ADB command exited 0; the host collector's exit status was not captured separately.

**Execution note:** The first host filter returned zero records because its field pattern did not allow whitespace before the `type` colon. A schema-only pass exposed the field shape without printing values; the adjusted filter matched 25 type fields and produced the counts above. No raw sensor-service output was saved.
