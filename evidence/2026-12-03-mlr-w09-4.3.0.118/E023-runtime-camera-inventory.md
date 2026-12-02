# E023: Runtime camera service inventory

**Capture date:** 2026-12-03

**Research question:** How many cameras does the running Android CameraService enumerate, and what facing values does its inventory report?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before calling `dumpsys media.camera`. It parsed only the reported device count and facing fields. Camera IDs, metadata, client details and raw output were not printed or saved. No camera was opened and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected identity properties matched. `adb shell dumpsys media.camera` exited 0 with no stderr. CameraService reported five camera devices. The filtered facing fields counted two front-facing, three back-facing and zero external-facing entries.

**Inference:** HarmonyOS's Android camera service exposes five camera devices to framework clients at capture. This count is not a physical module count; logical or multi-camera devices may represent multiple sensors. The metadata inventory does not prove that preview or capture works.

**Unknown:** Camera IDs and sensor models, logical-to-physical camera mapping, camera HAL behavior, and whether all enumerated devices produce valid frames.

**Not tested:** Opening a camera, preview, still capture, video, flash, concurrent-camera behavior or any device state change.

## Reproduction notes

Before the query, `adb devices` and these read-only identity checks were run. The serial was selected in memory and omitted from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell dumpsys media.camera
```

The full service output was parsed by a Python standard-library collector. It retained only the count field and the aggregate `Facing` values; all other metadata was discarded. The ADB command exited 0. The host collector's exit status was not captured separately.
