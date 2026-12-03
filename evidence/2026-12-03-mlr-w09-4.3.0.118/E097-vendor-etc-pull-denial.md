# E097: Vendor configuration pull permission denial

**Capture date:** 2026-12-03

**Research question:** Can ordinary ADB pull the suggested MLR-W09 vendor configuration directory for offline string and library inspection?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS `4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`.

**Authorization and scope:** Owner-authorized, read-only ADB. The host checked for exactly one ready target and verified the expected model/device/build before issuing one pull. The sequence stopped on permission denial. No root, elevated shell, alternate path or state-changing command was used. Any partial transfer remains outside Git.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** The identity guard matched the expected MLR-W09 build. `adb pull /vendor/etc` exited 1 and returned a permission-denied response. The raw response was discarded; no serial or file content was retained in the repository.

**Observed:** The guarded sequence stopped immediately. `/odm/etc`, `/vendor/lib64/hw` and the `/vendor/firmware` listing were not queried.

**Inference:** This read-only pull did not expose files for offline hardware-string analysis. The exact camera, audio, Wi-Fi and other component identities remain unresolved by this route.

**Unknown:** Whether any individual file under `/vendor/etc` is readable, whether the other listed directories are accessible, and whether their contents identify fitted components.

**Not tested:** Elevated access, alternate paths, retrying the pull, binary string scans, `readelf` or device changes.

## Reproduction

The host first verified exactly one ready ADB target and checked `ro.product.model`, `ro.product.device`, `ro.build.display.id` and `ro.build.version.incremental` against the values above. The serial was held in memory only. It then issued the equivalent of:

```sh
adb -s "$SERIAL" pull /vendor/etc "$PRIVATE_DIR/vendor/etc"
```

The command exited 1 with permission denied. No further remote command was issued.

**Privacy:** No raw stderr, serial, local absolute path or partial file contents are included here.
