# 2026-12-06 — Fastboot probe (owner-authorized)

**Research question:** Does the MLR-W09 respond to fastboot commands when the bootloader is locked, and can any unlock ability be queried read-only?

**Device/build:** MLR-W09 / HWMLR / `MLR-W09 4.3.0.118(C301E3R1P2)`. Confirmed via `adb devices -l` before and after the probe. Serial not retained.

**Authorization and scope:** Owner confirmed authorization for a read-only fastboot probe. Steps: `adb reboot bootloader`, `fastboot devices`, `fastboot oem get-unlock-ability`, `fastboot oem device-info`, `fastboot getvar unlocked`, `fastboot getvar all`, `fastboot reboot`. No unlock command, no flashing, no erasure, no root, no remount, no security-setting change, no eRecovery/EDL entry.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141 (`adb` and `fastboot`).

## What happened

1. `adb devices -l` confirmed the target (product MLR-W09, model MLR_W09, device HWMLR).
2. `adb reboot bootloader` exited 0; device rebooted into bootloader mode.
3. `fastboot devices` listed the device in fastboot mode — the interface is present and reachable.
4. `fastboot oem get-unlock-ability` → `FAILED (remote: 'Command not allowed')`.
5. `fastboot oem device-info` → `FAILED (remote: 'Command not allowed')`.
6. `fastboot getvar unlocked` → `FAILED (remote: 'Command not allowed')`.
7. `fastboot getvar all` → `FAILED (remote: 'Command not allowed')`.
8. `fastboot reboot` → `Rebooting OKAY`; device returned to system mode.
9. `adb devices -l` confirmed the device back in ADB mode.

## Result

**Observed:** Huawei's fastboot implementation on this Kirin 9010B / HarmonyOS 4.3 build blocks all commands — including read-only `getvar` — when the bootloader is locked. Only `fastboot devices` works. No unlock-ability information can be obtained through fastboot.

**Inference:** The bootloader is locked and Huawei's fastboot protocol restricts command access in that state. No software-only unlock path is available through fastboot on this build.

**Verification:** Device returned to system/ADB mode successfully. No data wiped, no partitions written, no security settings changed.

## Evidence

Recorded as [E189](../evidence/2026-12-06-fastboot-probe-results.md). E188 updated to reference E189 and reflect that fastboot was tested.

## Next

No further device state change is authorized or planned. Boot authorization remains blocked at roadmap Phase 4. Resume only if the owner obtains exact-model authorized unlock instructions and a validated recovery plan.
