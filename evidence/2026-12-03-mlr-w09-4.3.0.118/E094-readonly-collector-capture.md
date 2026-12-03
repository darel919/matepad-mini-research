# E094: Guarded read-only collector capture

**Capture date:** 2026-12-03

**Research question:** Can the new cross-platform collector produce a sanitized, reproducible snapshot from the owner's MLR-W09 without reading raw dumps or changing device state?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`.

**Authorization and scope:** Owner-authorized read-only ADB. The collector found exactly one ready target and matched model, device, display ID and incremental build before querying. It read allowlisted properties, `dumpsys display`, `getevent -lp` and ten fixed top-level VINTF XML paths. The JSON and Markdown artifacts remain in private temporary storage outside the repository. No raw ADB output or serial was saved; no device setting or state changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** The collector completed with status `complete`. It parsed display modes at 1600×2560 and 60.000004, 90.0 and 120.00001 Hz. `getevent -lp` yielded seven event-node names: `soundtrigger_input_dev`, `input_mt_wrapper`, `huawei,ts_pen`, `fingerprint`, `hw_fingerprint_mouse`, `hisi_pmic_gpio_key` and `ponkey_on`.

**Observed:** Five fixed VINTF files parsed: `/vendor/etc/vintf/manifest.xml` (286 interface records), `/vendor/etc/vintf/compatibility_matrix.xml` (11), `/odm/etc/vintf/manifest.xml` (0), `/system/etc/vintf/manifest.xml` (16) and `/system_ext/etc/vintf/manifest.xml` (0). The ODM, system and system_ext compatibility matrices and both product VINTF paths returned `not_present`. No file was silently skipped.

**Observed:** The sanitized JSON and Markdown outputs each passed a pattern screen for MAC addresses, email addresses, serial-property names, account/user-ID assignments and absolute user-home paths. The collector stores no raw command output or ADB serial. Five synthetic parser tests passed with Python's built-in `unittest`.

**Inference:** The collector produced a useful summary on the target build and kept its artifact output outside the repository. The VINTF inventory is limited to ten fixed top-level paths. It is not the complete 16-file inventory from E018 and does not replace `checkvintf`.

**Unknown:** Whether the collector's parsers cover output variations on other HarmonyOS builds; whether a formal VINTF checker accepts the final GSI/device pair; physical touch and panel parts.

**Not tested:** Power-supply attributes, privileged shell, broad raw dump review, another device/firmware, PowerShell execution, GSI boot or device changes.

## Reproduction

The Bash launcher was run with evidence label `E094` and a private output directory outside the repository. The output path is not included here. The collector wrote paired `.json` and `.md` artifacts and returned exit status 0. The JSON records each query's status, including `not_present` paths. The files remain private and are not committed.

The parser fixtures were run with:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Result: five tests passed. The PowerShell launcher was not executed because `pwsh` was not installed on the host.

**Next:** Review generated metadata before sharing it. Keep device-specific VINTF compatibility and physical component identities unresolved.
