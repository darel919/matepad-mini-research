# E028: Sensor name correlation screen

**Capture date:** 2026-12-03

**Research question:** Do sensor-service names expose an allowlisted Hall, AK8789 or color label that can be correlated with the candidate sensor config?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before reading `dumpsys sensorservice`. It searched only the 25 sensor-list records for three allowlisted terms and emitted counts. Sensor names, vendors, handles, client details and raw output were not printed or saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. `dumpsys sensorservice` exited 0 with no stderr and the filtered inventory contained 25 entries. One record matched the generic `hall` label; zero matched `AK8789`; zero matched `color`.

**Inference:** The generic Hall match is consistent with the enabled `HUAWEI_HALL_INPUTHUB` candidate in E027. It does not identify the AK8789 part named by that source Kconfig. The lack of an AK8789 or color label does not prove those components are absent; framework names may be generic or use other terms.

**Unknown:** The matched record's full name and vendor, exact Hall hardware, whether the source driver binds to it, and whether any color sensor appears under another name.

**Not tested:** Sensor events, physical component identity, activation, calibration or device changes.

## Reproduction notes

Before the query, `adb devices` and read-only model, device and build property checks were run. The serial was selected in memory and omitted from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell dumpsys sensorservice
```

The Python standard-library filter searched only sensor-list record lines for `hall`, `AK8789` and `color`. It discarded all lines after counting matches. The ADB command exited 0; the host collector's exit status was not captured separately.
