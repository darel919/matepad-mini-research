# E036: OMC header screen

**Capture date:** 2026-12-03

**Research question:** Can the two `.omc` files under `/vendor/etc/audio` be classified from a minimal header without reading their contents?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties. It read only the first 16 bytes of each `.omc` file and classified signatures in memory. File names, sizes, raw signatures and full contents were not printed or saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Two `.omc` files were found in the bounded `/vendor/etc/audio` inventory. Both 16-byte signatures were classified as unrecognized binary data; no read failed. The bytes and file sizes were discarded.

**Inference:** The header check does not identify the file format or whether either file contains audio model, calibration or other vendor data. It provides no evidence about the physical codec or active route.

**Unknown:** File format, purpose, contents and whether either file is needed for audio support.

**Not tested:** Full file parsing, execution, playback, recording or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell find /vendor/etc/audio -maxdepth 2 -type f
adb -s <serial> shell wc -c <omc-file>
adb -s <serial> exec-out dd if=<omc-file> bs=1 count=16
```

The Python standard-library filter classified signatures against common ZIP, ELF, gzip, PNG and text headers; it did not print hexadecimal bytes. The ADB header reads completed without stderr. No additional read was attempted after the signatures remained unrecognized.
