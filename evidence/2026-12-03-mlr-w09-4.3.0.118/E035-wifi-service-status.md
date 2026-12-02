# E035: Wi-Fi service status

**Capture date:** 2026-12-03

**Research question:** Does Android's Wi-Fi service report a coarse adapter state or driver metadata that identifies the running chipset?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before calling `dumpsys wifi`. It emitted only the top-level adapter state, driver/firmware field labels and allowlisted chipset-token counts. SSIDs, BSSIDs, MACs, network details, driver-version values and raw output were not printed or saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. `adb shell dumpsys wifi` exited 0 with no stderr and returned about 2.15 MB. An anchored filter found the top-level Wi-Fi service state `enabled`. The dump contained labels for `DriverVersion`, `Chipsetinformation`, `currentSWbuild` and `previousSWbuild`; their values were withheld. The earlier in-memory scan found zero occurrences of `HI1102`, other `HI110x`/`HI11xx`, or `HISI...WIFI`/`WIFI...HISI` patterns.

**Inference:** Android reports the Wi-Fi service enabled and exposes driver/version metadata, but the filtered result does not identify the active driver or prove association/connectivity. E020, E025 and E031 also do not identify the driver.

**Unknown:** Driver-version value, chipset, driver binding, connection state and Wi-Fi function.

**Not tested:** Scanning, association, traffic, MAC addresses or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell dumpsys wifi
```

The Python standard-library parser retained only an anchored state enum, selected field labels and allowlisted chipset-token counts. It discarded the full output. The ADB command exited 0. The first host filter used an overly broad `enabled` pattern and collected unrelated booleans; those counts were discarded and a narrower anchored filter was applied. The corrected host parser emitted a Python deprecation warning for a positional `re.split` argument; the filtered output completed.
