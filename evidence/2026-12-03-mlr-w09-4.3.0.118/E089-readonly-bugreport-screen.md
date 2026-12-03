# E089: Read-only bugreport metadata screen

**Capture date:** 2026-12-03

**Research question:** Does Android's built-in bugreport contain additional display, HAL, kernel or peripheral metadata unavailable from selected ordinary shell reads?

**Device/build:** MLR-W09 / HWMLR, `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-requested, read-only `adb bugreport`, which uses Android's built-in privileged `dumpstate` service. The host required exactly one ready target and matched the model, device, display ID and incremental build property before collection. The report was saved outside the repository in private temporary storage. A host-side filter streamed text members and emitted only section-presence flags and an allowlisted hardware-token screen. It did not print raw report lines or save report contents in the repository. No device setting or state was changed, and no shell was elevated.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** `adb bugreport` exited 0. The private ZIP is 8,762,708 bytes with SHA-256 `15e21fe526fded48b6a8212e3429a4c0048ef60158dbe2c82037702346ae8e3c`. Its directory contains 10,854 entries, including 163 `.txt` or `.log` members.

**Observed:** The filtered report contains input, display, Wi-Fi, connectivity, camera, audio, battery and power service sections, one SurfaceFlinger section, and two kernel-log sections. The token screen found `Maleoon 910`, `hvgr_v200`, `hiaiserver` and `IAiEngineService`; it found no `gpucommon` token. These matches are strings in report text. They do not establish that a HAL is registered, which driver is bound, or that graphics works under a GSI.

**Inference:** The report repeats the known Maleoon 910/HVGR and Huawei AI service markers from E014/E071. The bounded filter produced no new panel, touch-controller, Wi-Fi, audio, battery or charger part identification. The report's `IAiEngineService` context was not resolved, so it does not change E005/E014's VINTF assessment.

**Unknown:** Whether any report-only property can identify the fitted peripheral parts; the exact meaning of the `IAiEngineService` strings; whether a GSI can use the vendor graphics stack.

**Not tested:** Full raw report review, report sharing, device toggles, `su` or root shell commands, GSI boot, formal `checkvintf` or device changes.

## Reproduction

After the identity guard, the host ran the standard ADB command with a private output path:

```sh
adb -s <private-serial> bugreport <private-temporary-file>.zip
```

Exit status was 0. The host streamed `.txt` and `.log` ZIP members through Python's standard-library `zipfile` module. The filter retained only section counts for the named services and presence/absence of `Maleoon 910`, `hvgr_v200`, `hiaiserver`, `IAiEngineService` and `gpucommon`. It did not emit raw member names, report lines, identifiers or user data. The report remains outside Git.

**Next:** Keep E014/E071 as the evidence for the known service and GPU markers. Do not use the report to claim VINTF closure or hardware binding.
