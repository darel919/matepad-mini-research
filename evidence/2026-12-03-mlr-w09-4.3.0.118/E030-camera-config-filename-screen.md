# E030: Camera config filename screen

**Capture date:** 2026-12-03

**Research question:** Do filenames under the standard vendor camera-config directory identify camera sensor models?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before listing `/vendor/etc/camera`. It retained only entry/file counts and matches for common sensor-model filename patterns. No filenames, full paths, file contents or calibration data were printed or saved. No privilege escalation or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. The top-level directory listing returned 15 entries. A bounded `find` to depth 3 returned 105 file paths with exit 0 and no stderr. A filename-only filter for common sensor model prefixes (`IMX`, `OV`, `GC`, `HI`, `TCS`, `AK` and `S5K`) matched zero paths.

**Inference:** These filenames do not identify camera sensor models under the checked naming patterns. The result does not establish that the directory lacks sensor configuration; the data may be named generically or stored in file contents.

**Unknown:** Camera sensor models, the meaning of the listed files, logical-to-physical mapping and calibration/config contents.

**Not tested:** File contents, calibration data, camera HAL behavior, capture or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell ls -1 /vendor/etc/camera
adb -s <serial> shell find /vendor/etc/camera -maxdepth 3 -type f
```

The Python standard-library filter counted output lines and checked only the listed model-prefix patterns. Paths were discarded. No camera config contents were read. The `find` command exited 0; the completed host collector's exit status was not captured separately.
