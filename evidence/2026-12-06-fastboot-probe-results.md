# E189: Fastboot probe results — locked bootloader blocks all commands

**Capture date:** 2026-12-06

**Research question:** Does the MLR-W09 respond to fastboot commands when the bootloader is locked, and can any unlock ability be queried read-only?

**Device/build:** One ADB-visible target matching MLR-W09 / HWMLR / `MLR-W09 4.3.0.118(C301E3R1P2)`. The device serial was not retained. Stock state per E001: AVB 1.2, green, LOCKED, verity enforcing, OEM unlock disallowed.

**Authorization and scope:** Owner-authorized fastboot probe. The probe included entering fastboot mode (`adb reboot bootloader`), read-only fastboot queries (`fastboot devices`, `fastboot oem get-unlock-ability`, `fastboot oem device-info`, `fastboot getvar unlocked`, `fastboot getvar all`), and rebooting back to system (`fastboot reboot`). No unlock command (`fastboot oem unlock`, `fastboot flashing unlock`) was run. No flashing, erasure, root, remount, security-setting change, or special-mode reboot beyond the fastboot probe itself.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141 (`adb` and `fastboot` binaries).

## Commands and results

| Step | Command | Result |
|---|---|---|
| 1 | `adb devices -l` | Device listed: product MLR-W09, model MLR_W09, device HWMLR |
| 2 | `adb reboot bootloader` | Exit 0; device rebooted into bootloader mode |
| 3 | `fastboot devices` | Device listed in fastboot mode |
| 4 | `fastboot oem get-unlock-ability` | `FAILED (remote: 'Command not allowed')` |
| 5 | `fastboot oem device-info` | `FAILED (remote: 'Command not allowed')` |
| 6 | `fastboot getvar unlocked` | `FAILED (remote: 'Command not allowed')` |
| 7 | `fastboot getvar all` | `FAILED (remote: 'Command not allowed')` |
| 8 | `fastboot reboot` | `Rebooting OKAY`; device returned to system/ADB mode |
| 9 | `adb devices -l` | Device confirmed back in ADB mode |

## Findings

**Observed:** The device successfully entered fastboot mode via `adb reboot bootloader` and responded to `fastboot devices`, confirming the fastboot interface is present and reachable. However, every other fastboot command — including read-only `getvar` queries — returned `FAILED (remote: 'Command not allowed')`. Huawei's fastboot implementation on this Kirin 9010B / HarmonyOS 4.3 build blocks all commands when the bootloader is locked, providing no unlock-ability or device-info readout.

**Inference:** The bootloader is locked and Huawei's fastboot protocol restricts command access in that state. No software-only unlock path is available through fastboot on this build. The `Command not allowed` response is consistent across all command types, so no distinction can be made between a "lock check" failure and a command-disabled state.

**Verification:** The device was returned to system mode via `fastboot reboot` and confirmed back in ADB mode (`adb devices -l` listed the device). No data was wiped, no partitions were written, and no security settings were changed.

**Not tested:** `fastboot oem unlock`, `fastboot flashing unlock`, `adb reboot edl`, eRecovery entry, HiSuite connection, any flashing or partition write, any root or remount, any security-setting change, any reboot into a special boot mode other than this read-only fastboot probe.

## Related evidence

- E001: Device baseline (stock locked state, AVB green)
- E159: MLR-W09 `ro.bootloader` property screen
- E188: Huawei bootloader unlock research and workaround assessment
