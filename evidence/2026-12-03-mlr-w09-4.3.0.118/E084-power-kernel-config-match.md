# E084: Power kernel-config match

**Capture date:** 2026-12-03

**Research question:** Do the power-related symbols in the owner-supplied Charlotte defconfig match the running MLR-W09 kernel configuration?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, read-only ADB. The host confirmed exactly one ready target and checked the model, device and build before reading `/proc/config.gz`. A host-side Python collector decompressed the config in memory and retained only power-related symbols matching `^CONFIG_[A-Z0-9_]*(?:CHARGER|BATTERY|COUL|FUEL|GAUGE|POWER_SUPPLY)[A-Z0-9_]*$` and their values. It compared them with `merge_charlotte_defconfig`. The full live config and serial were not saved. No device state changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. All 118 screened power-related symbols matched the candidate defconfig exactly: 118 matches, zero differing values and zero missing symbols. Both configs enable these fuel-gauge options: `CONFIG_RT9426_FUEL_GAUGE=y`, `CONFIG_CW2217_FUEL_GAUGE=y` and `CONFIG_BQ40Z50_FUEL_GAUGE=y`. Both enable `CONFIG_BQ2560X_CHARGER=y`, `CONFIG_RT9471_CHARGER=y` and the `SCHARGER_V300`, `SCHARGER_V600` and `SCHARGER_V700` options. See [E084 reproduction](#reproduction).

**Inference:** The live kernel and candidate defconfig agree on a broad set of power-support options, including several gauge and charger implementations. These config selections show built-in driver support, not which driver binds to the running hardware. E083's denied `uevent` reads leave runtime bindings unavailable, and E003 leaves exact source-to-firmware correspondence unknown.

**Unknown:** Which enabled fuel-gauge and charger drivers are bound, the physical ICs, the exact source revision and charging behavior under another OS.

**Not tested:** Hardware identification, driver binding, charging, thermal response, suspend/resume, compilation, booting or any device change.

## Reproduction

Set `ADB_SERIAL` in the local shell from the sole ready target, then verify its model, device and firmware as in E004 and E083. Do not record the serial:

```sh
adb devices -l
adb -s "$ADB_SERIAL" shell getprop ro.product.model
adb -s "$ADB_SERIAL" shell getprop ro.product.device
adb -s "$ADB_SERIAL" shell getprop ro.build.display.id
adb -s "$ADB_SERIAL" shell cat /proc/config.gz
```

From the extracted source-tree root, compare the decompressed live config with `kernel/arch/arm64/configs/merge_charlotte_defconfig`, retaining only entries whose names match `^CONFIG_[A-Z0-9_]*(?:CHARGER|BATTERY|COUL|FUEL|GAUGE|POWER_SUPPLY)[A-Z0-9_]*$` and parsing both enabled values and `# CONFIG_... is not set` entries. The collector ran in memory and reported `candidate_symbols=118 live_symbols=118 exact_matches=118 differing=0 missing=0`. It did not save the complete config.

**Next:** Keep the gauge and charger options as source-supported candidates. Do not infer fitted ICs from enabled config symbols alone.
