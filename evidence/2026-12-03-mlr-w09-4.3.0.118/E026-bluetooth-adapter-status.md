# E026: Bluetooth adapter status

**Capture date:** 2026-12-03

**Research question:** Does the Android Bluetooth manager report an enabled adapter on the running tablet?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before calling `dumpsys bluetooth_manager`. It emitted only allowlisted enabled/state fields. Adapter addresses, device names, paired-device details and raw output were not printed or saved. No Bluetooth setting or device state was changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected identity properties matched. `adb shell dumpsys bluetooth_manager` exited 0 with no stderr. The filtered output contained `enabled=true` and adapter state `ON`.

**Inference:** Android's Bluetooth manager reported its adapter enabled and on at capture. This does not prove that the radio can scan, discover nearby devices, connect, or pass data. E021 records generic `CONFIG_BT=n` in the active kernel config; the manager status alone does not identify the controller, transport or driver and does not resolve how this HarmonyOS build provides Bluetooth.

**Unknown:** Controller hardware, transport/driver binding, Bluetooth HAL implementation, scan/connect behavior and whether any Bluetooth profile works.

**Not tested:** Scanning, pairing, connection, audio, file transfer, changing settings or device state.

## Reproduction notes

Before the query, `adb devices` and these read-only identity checks were run. The serial was selected in memory and omitted from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell dumpsys bluetooth_manager
```

The Python standard-library filter printed only exact enabled and adapter-state fields. The raw output was discarded. The ADB command exited 0; the host collector's exit status was not captured separately.
