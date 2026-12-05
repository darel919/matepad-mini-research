# 2026-12-06 — Bootloader unlock workaround research

**Research question:** Is there any known software-only bootloader-unlock workaround for the global MLR-W09 (HWMLR) on HarmonyOS 4.3.0.118(C301E3R1P2), Kirin 9010B?

**Device/build:** One ADB-visible target matching MLR-W09 / HWMLR / `MLR-W09 4.3.0.118(C301E3R1P2)` confirmed via read-only `adb devices -l`. Serial not retained. Stock state per E001: AVB 1.2, green, LOCKED, verity enforcing, OEM unlock disallowed.

**Authorization and scope:** Owner-authorized ADB connectivity check only (`adb devices -l`). Offline source/firmware metadata analysis and public-source review. No device query beyond the connectivity check; no fastboot or special-boot-mode entry; no unlock command; no flashing, erasure, root, remount, security-setting change, or reboot into special mode. The device serial was not recorded.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141 (read-only connectivity check); public web sources accessed 2026-12-06.

## Findings

**Official Huawei position:** Huawei's public bootloader unlock-code service ended in 2018 (applications stopped 2018-07-25; code generation ended ~2018-05-24 for newly launched devices). A Huawei Service reply in the official community thread (2023-01-10) states the service ended, code-generation tools are gone, and applications are no longer accepted. Huawei's Italy support page states Huawei does not provide bootloader unlocking methods and advises against unauthorized methods. These are general statements, not MLR-W09-specific.

**Model-specific search:** Read-only searches of Huawei consumer/developer domains for MLR-W09 bootloader unlock, MatePad Mini bootloader, and MLR-W09 eRecovery/HiSuite restore returned no model-specific unlock or recovery instructions.

**Community methods reviewed:** Legacy 16-digit code requires a valid device-specific code (service closed, none held). PotatoNV supports Kirin 960 and older only and requires a prohibited hardware test point; not applicable to Kirin 9010B. DBY-W09 Snapdragon EDL unlock is a different chipset and firmware lineage. fblock/RDLOCK requires an Huawei RSA signature on OEMINFO (factory/authorized service only). Paid services (DC-Unlocker, NCK, HCU, Chimera, Octoplus, SigmaKey) top out around Kirin 970 and fail on Kirin 980+/HarmonyOS devices. Brute-force/nvme code reading applies only to very old Kirin devices and needs root.

**Not tested:** Fastboot behavior, `fastboot oem unlock`, `adb reboot bootloader`, `adb reboot edl`, eRecovery/EDL entry, flashing, erasure, root, remount, security changes, special-mode reboot. `adb reboot bootloader` is a state-changing special-boot-mode entry and was deliberately not attempted; it requires explicit owner approval.

## Result

**Observed:** No known working software-only bootloader-unlock method exists for MLR-W09 / Kirin 9010B / HarmonyOS 4.3.0.118 in reviewed public sources. Every community workaround targets older Kirin generations, a different chipset, a Huawei factory RSA signature, prohibited hardware test-point work, or firmware states this device has already passed.

**Inference:** The locked bootloader remains the blocker for Phase 4 (Boot authorization) and Phase 5 (First alternative OS boot). HarmonyOS 4.2+ Kirin 980+ devices are described in reviewed secondary sources as having no known bypass.

**Unknown:** Whether Huawei or an authorized service provider offers a model- or region-specific unlock/recovery path for this exact build; whether any reversible recovery path exists; exact bootloader family; fastboot protocol support (not tested).

## Evidence

Recorded as [E188](../evidence/2026-12-06-huawei-bootloader-unlock-research.md).

**Next:** No device state change is authorized or planned. Resume boot-path research only if the owner obtains exact-model authorized unlock instructions and a validated recovery plan. Continue offline compatibility work meanwhile.
