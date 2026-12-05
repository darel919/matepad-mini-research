# E188: Huawei bootloader unlock research and workaround assessment

**Capture date:** 2026-12-06

**Research question:** Is there any known software-only bootloader-unlock workaround for the global MLR-W09 (HWMLR) on HarmonyOS 4.3.0.118(C301E3R1P2), Kirin 9010B, Android 12/SDK 31 base?

**Device/build:** One ADB-visible target matching MLR-W09 / HWMLR / `MLR-W09 4.3.0.118(C301E3R1P2)` confirmed via read-only `adb devices -l`. The tablet serial was not retained. Stock state per E001: AVB 1.2, green, LOCKED, verity enforcing, SELinux enforcing, file-based encryption, OEM unlock disallowed.

**Scope:** Offline source/firmware metadata analysis, public-source review, and one owner-authorized read-only fastboot probe. Read-only ADB connectivity check performed; no unlock command, no flashing, no erasure, no root, no remount, no security-setting change. The device serial was not recorded.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141 (`adb devices -l`, `adb reboot bootloader`, `fastboot devices`, `fastboot oem get-unlock-ability`, `fastboot oem device-info`, `fastboot getvar unlocked`, `fastboot getvar all`, `fastboot reboot`); public web sources accessed 2026-12-06.

## Findings

**External — official Huawei position:** Huawei's public bootloader unlock-code service ended in 2018. Huawei stopped accepting unlock-code applications on 2018-07-25 and ended code generation for newly launched devices around 2018-05-24. A Huawei Service reply in the official community thread (dated 2023-01-10) states the manufacturer ended the unlock-code service, no longer has the tools to generate codes, and stopped accepting applications. Huawei's Italy support page states "Huawei does not provide bootloader unlocking methods" and advises against unauthorized methods. These are general statements, not MLR-W09-specific. Existing repository evidence: E010, E059, E013.

**External — model-specific MLR-W09 search:** Read-only searches restricted to Huawei consumer/developer domains for MLR-W09 bootloader unlock, MatePad Mini bootloader, and MLR-W09 eRecovery/HiSuite restore returned no model-specific unlock or recovery instructions. The global MatePad Mini support page lists MLR-W09 but renders no model-specific unlock or restoration procedure. Existing evidence: E059, E098, E038.

**External — community/unofficial methods reviewed:**

| Method | Applicability to MLR-W09 / Kirin 9010B | Status |
|---|---|---|
| Legacy Huawei 16-digit unlock code + `fastboot oem unlock` | Requires a valid device-specific code; service ended 2018, no current public form | Not available; no code held |
| PotatoNV (open-source Kirin unlock) | Kirin 960 and older generations only; requires disassembly and shorting a model-specific test point to ground; newer Kirin generations explicitly unsupported | Not applicable (Kirin 9010B); hardware test-point work prohibited by research rules |
| DBY-W09 Snapdragon EDL unlock guide | Qualcomm Snapdragon 865 device; requires flashing a Huawei-signed unlock ABL via EDL and downgrading to HarmonyOS 2.x/3.x before 4.2 | Not applicable (different SoC, different firmware lineage) |
| fblock / RDLOCK (factory/research lock) | Requires an Huawei RSA signature on the OEMINFO partition; only available to authorized service centers/factory | Not available |
| Paid services (DC-Unlocker, NCK, HCU, Chimera, Octoplus, SigmaKey) | Claimed support tops out around Kirin 970; reported to fail on Kirin 980+ / EMUI 10+ / HarmonyOS devices | Not applicable (Kirin 9010B, HarmonyOS 4.3) |
| Brute-force code / read unlock code from nvme | Very old Kirin devices (Android 5 or lower); requires root shell | Not applicable |

**Observed — bootloader state:** E001 records the stock bootloader as LOCKED with AVB green. `ro.bootloader` was read once after an exact model/device/build guard; its nonempty value matched none of the selected bootloader-related markers and the raw value was not retained (E159). Bootloader identity and U-Boot use remain unknown.

**Fastboot probe (read-only):** `adb reboot bootloader` succeeded; the device appeared in fastboot mode and responded to `fastboot devices`. However, `fastboot oem get-unlock-ability`, `fastboot oem device-info`, `fastboot getvar unlocked`, and `fastboot getvar all` all returned `FAILED (remote: 'Command not allowed')`. Huawei's fastboot implementation blocks all commands — including read-only `getvar` — when the bootloader is locked. The device was rebooted back to system successfully via `fastboot reboot` and confirmed back in ADB mode. No unlock command was run. Full probe record: [E189](../evidence/2026-12-06-fastboot-probe-results.md).

## Inference

There is no known working software-only bootloader-unlock method for the MLR-W09 / Kirin 9010B on HarmonyOS 4.3.0.118(C301E3R1P2). The official Huawei code service is closed and no model-specific authorized path was found in reviewed public sources. Every community workaround identified targets older Kirin generations, a different (Snapdragon) chipset, a Huawei factory RSA signature, prohibited hardware test-point work, or firmware states this device has already passed. HarmonyOS 4.2+ Kirin 980+ devices are described in reviewed secondary sources as having no known bypass.

The locked bootloader state remains the blocker for Phase 4 (Boot authorization) and Phase 5 (First alternative OS boot) per the roadmap. No device state change was attempted, consistent with the project's read-only and no-hardware-probing rules.

## Unknown

- Whether Huawei or an authorized service provider offers a model- or region-specific authorized unlock or recovery path for MLR-W09 on firmware `.118(C301E3R1P2)`.
- Whether any reversible recovery path exists to restore this exact firmware after a future boot experiment.
- Exact bootloader family (U-Boot use unconfirmed; E159 markers did not match).
- fastboot protocol behavior on this build: device enters fastboot and responds to `fastboot devices` only; all other commands are blocked by the locked bootloader (E189).

## Not tested

`fastboot oem unlock`, `fastboot flashing unlock`, `adb reboot edl`, eRecovery entry, HiSuite connection, any flashing or partition write, any root or remount, any security-setting change, any reboot into a special boot mode other than the read-only fastboot probe (E189).

## Search record

The public-domain queries reviewed included Huawei official-domain filtering for `MLR-W09 bootloader unlock`, `MatePad Mini bootloader`, `MLR-W09 eRecovery HiSuite restore`, and general Kirin/Huawei bootloader-unlock method reviews (Kirin SoC unlock methods, PotatoNV, DBY-W09 EDL guide, paid unlock services, Nura Wiki unlocking bootloaders page, Huawei Italy support page, Huawei Community bootloader-code thread). New entries should record exact query, access date, device, evidence and limitations. Negative search findings are not proof of impossibility; private or unindexed communities and future work may differ.

## Related evidence

- E001: Device baseline (stock locked state, AVB green, Kirin 9010B, HarmonyOS 4.3.0.118)
- E010: GSI unlock prerequisite and manufacturer guidance
- E013: Targeted public boot-path search
- E016: Official Huawei recovery guidance
- E038: MatePad Mini model-specific recovery screen
- E059: Huawei bootloader unlock-code service status
- E098: Huawei stock firmware distribution screen
- E159: MLR-W09 `ro.bootloader` property screen
- E189: Fastboot probe results (locked bootloader blocks all commands)
