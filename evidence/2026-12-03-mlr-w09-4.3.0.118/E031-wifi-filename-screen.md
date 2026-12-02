# E031: Wi-Fi filename screen

**Capture date:** 2026-12-03

**Research question:** Do bounded vendor Wi-Fi and firmware filenames identify the running Wi-Fi chipset or driver family?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before running filename-only searches to depth 2. It emitted file counts and allowlisted pattern counts only. Filenames and full paths from device output were not printed or saved. No file contents, network data, elevated access or device state changes.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. `find /vendor/etc/wifi -maxdepth 2 -type f` exited 0 and returned seven filenames. One filename matched a broad chipset-related pattern; a follow-up found zero matches for the more specific `HI1102`, other `HI110x`/`HI11xx`, `HISI...WIFI`/`WIFI...HISI`, or `WLAN...FW` patterns.

The searches of `/vendor/etc/firmware`, `/vendor/firmware`, `/vendor/firmware_mnt/image` and `/vendor/lib/firmware` exited 1 and emitted stderr. The stderr text was not retained, so the cause is unknown. One search returned two file paths before exiting; filenames were discarded. These results do not establish that the directories are absent or empty.

**Inference:** The filenames under `/vendor/etc/wifi` did not identify the HI1102 or another checked HiSilicon Wi-Fi family. The one broader match was not classified and is not treated as a chipset identification. This bounded inventory does not identify the active driver or show Wi-Fi operation.

**Unknown:** Meaning of the broad filename match, firmware locations, active Wi-Fi driver and connectivity hardware.

**Not tested:** File contents, firmware loading, Wi-Fi state, scans, association, traffic or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell find /vendor/etc/wifi -maxdepth 2 -type f
adb -s <serial> shell find /vendor/etc/firmware -maxdepth 2 -type f
adb -s <serial> shell find /vendor/firmware -maxdepth 2 -type f
adb -s <serial> shell find /vendor/firmware_mnt/image -maxdepth 2 -type f
adb -s <serial> shell find /vendor/lib/firmware -maxdepth 2 -type f
```

The Python standard-library filter checked only filename patterns and counts. No file content was read. Non-zero command stderr was summarized by byte count and its text was not retained. The completed host collector's exit status was not captured separately.
