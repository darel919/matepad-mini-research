# MatePad Mini Research

**An open, AI-assisted research diary toward custom ROM support for the Huawei MatePad Mini (Mclaren).**

> Status: Research only. No bootloader unlock, root, custom recovery, bootable GSI or custom ROM has been demonstrated by this project. Nothing here is a flashing guide.

## Why this exists

The MatePad Mini is compelling hardware limited by its software ecosystem. Our global Wi-Fi unit (MLR-W09) remains on HarmonyOS 4.3.0.118, with an Android 12 compatibility base, while newer Chinese HarmonyOS versions move away from the Android application stack. This project explores whether owners can eventually run an alternative operating system and extend the useful lifetime of their hardware. Our observed build is not a claim about every region's latest available update.

We are publishing the journey, including failures and inconclusive experiments, so other owners and developers can build on real evidence rather than repeat the same work. There is no guarantee that an unlock or a usable ROM will ever be possible.

## Who maintains this?

This project is intended to be maintained primarily by AI agents and large language models (LLMs), with a human device owner providing physical access, validating findings, reviewing changes and deciding what experiments are acceptable. AI-generated hypotheses are not hardware results. We welcome human expertise, corrections and independently reproduced findings.

## Starting point (2026-12-02)

| Item | Observed status |
|---|---|
| Device | MLR-W09 / HWMLR, Mclaren family |
| SoC | Kirin 9010B (`Kirin9010B_csv2`) |
| OS | HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 / API 31 |
| Kernel | Linux 5.10.43 aarch64 |
| Treble / VNDK | true / 31 |
| Dynamic partitions | enabled; `super` observed |
| Bootloader / AVB | locked / 1.2, green, enforcing |
| OEM unlock allowed | 0 |
| Kernel source | Owner-supplied tree aligns on selected config/platform markers; exact source revision unknown (E003/E004/E007) |
| Boot authorization | Blocked; no model-specific authorized unlock or verified recovery path documented (E010/E038) |
| GSI / custom ROM | untested; no working public port verified in initial search |

Treble and vendor separation are promising, not proof of GSI compatibility. Boot authorization is the principal known blocker. A stock-vendor GSI is a possible future milestone, not an install recommendation.

## Read the research

- [Research diary](journal/2026-12-02-initial-investigation.md) — first entry, including failed attempts.
- [Device baseline](docs/device-baseline.md) — technical findings and uncertainties.
- [Sources and prior art](docs/sources.md) — primary references and related work.
- [Roadmap](docs/roadmap.md) — milestones with evidence gates.
- [Evidence E001](evidence/2026-12-02-mlr-w09-4.3.0.118/README.md) — selected diagnostic artifacts.
- [Evidence E002](evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) — read-only OTA slot property probe.
- [Evidence E003](evidence/2026-12-02-huawei-source-tree.md) — offline inventory of the owner-supplied Huawei source tree.
- [Evidence E004](evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md) — filtered live config comparison with the Huawei defconfig.
- [Evidence E005](evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md) — stock vendor HAL requirements from the compatibility matrix.
- [Evidence E006](evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md) — read-only sysfs size-query permissions.
- [Evidence E007](evidence/2026-12-02-huawei-dpu700-selection.md) — DPU 700 source-selection match.
- [Evidence E008](evidence/2026-12-02-huawei-license-marker-inventory.md) — filename-only license/notice inventory.
- [Evidence E009](evidence/2026-12-02-huawei-package-build-notes.md) — generic, unverified package build notes.
- [Evidence E010](evidence/2026-12-02-gsi-unlock-prerequisite.md) — external GSI unlock requirements and current boot authorization blocker.
- [Evidence E011](evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md) — live touch and display flags; physical controller remains unidentified.
- [Evidence E012](evidence/2026-12-02-mlr-w09-4.3.0.118/E012-aosp-gsi-vintf-screen.md) — Android 12 GSI versus device VINTF package-name screen; complete compatibility remains untested.
- [Evidence E013](evidence/2026-12-02-boot-path-search.md) — targeted public search found no model-specific authorized unlock or recovery procedure.
- [Evidence E014](evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) — runtime HAL listing shows Huawei AI `hiaiserver`; E005 requires `default`.
- [Evidence E015](evidence/2026-12-02-mlr-w09-4.3.0.118/E015-huawei-source-tree-hal-search.md) — source search found no exact declarations for three E005 framework HALs; its only `hiaiserver` hit is in a kernel NPU driver.
- [Evidence E016](evidence/2026-12-02-huawei-recovery-guidance.md) — Huawei documents generic recovery features, but MLR-W09 support is unconfirmed.
- [Evidence E017](evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md) — live display modes and touch/pen endpoint names match candidate Huawei source; physical parts remain unknown.
- [Evidence E018](evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md) — 16 runtime VINTF XML files parsed; confirms E014's apparent framework-side gaps; no formal checker available.
- [Evidence E019](evidence/2026-12-02-huawei-mlr-w09-source-listing.md) — Huawei's portal lists an MLR-W09 HarmonyOS 4.3.0 source package; the local extracted tree's exact match remains unverified.
- [Evidence E020](evidence/2026-12-02-mlr-w09-4.3.0.118/E020-kernel-module-inventory.md) — `/proc/modules` is empty at capture and standard module directories were not found; exact peripheral drivers remain unknown.
- [Evidence E021](evidence/2026-12-02-mlr-w09-4.3.0.118/E021-peripheral-kernel-config.md) — 18 selected wireless, audio, camera and sensor-hub config flags match the supplied defconfig; fitted parts remain unidentified.
- [Evidence E022](evidence/2026-12-03-mlr-w09-4.3.0.118/E022-runtime-sensor-type-inventory.md) — SensorService advertises 25 entries across standard categories; aggregate metadata does not identify physical parts.
- [Evidence E023](evidence/2026-12-03-mlr-w09-4.3.0.118/E023-runtime-camera-inventory.md) — CameraService lists five devices by facing; the count does not establish physical module count or capture function.
- [Evidence E024](evidence/2026-12-03-mlr-w09-4.3.0.118/E024-audio-policy-screen.md) — the audio policy dump contains generic route tokens but the checked available-device sections were not found.
- [Evidence E025](evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md) — two WLAN interfaces and phy links are visible, but ordinary sysfs checks did not expose a driver link.
- [Evidence E026](evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md) — Android Bluetooth manager reports the adapter enabled and ON; radio operation remains untested.
- [Evidence E027](evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md) — 15 sensor-related options match the candidate defconfig; AK8789 is a candidate hall driver, not confirmed hardware.
- [Evidence E028](evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md) — one generic Hall label appears in SensorService; no exact AK8789 or color label was found.
- [Evidence E029](evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md) — active and candidate camera selection sets match, with no enabled named sensor option in that Kconfig namespace.
- [Evidence E030](evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md) — a bounded vendor camera-config filename scan found no common sensor-model prefixes; file contents were not read.
- [Evidence E031](evidence/2026-12-03-mlr-w09-4.3.0.118/E031-wifi-filename-screen.md) — bounded vendor filename searches did not identify the Wi-Fi chipset; several path errors remain unexplained.
- [Evidence E032](evidence/2026-12-03-mlr-w09-4.3.0.118/E032-sysfs-driver-registry-screen.md) — source identifies candidate sensor drivers, but sysfs link enumeration was inconclusive.
- [Evidence E033](evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md) — 15 Huawei/SoC audio options match the candidate defconfig; codec parts and active routes remain unknown.
- [Evidence E034](evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md) — three small vendor audio XML files contain none of the searched codec/amplifier tokens; active route remains unknown.
- [Evidence E035](evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md) — Wi-Fi service reports enabled and exposes driver-version labels, but the filtered result does not identify the driver.
- [Evidence E036](evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md) — two vendor `.omc` audio files have unrecognized binary headers; full contents were not read.
- [Evidence E037](evidence/2026-12-03-huawei-source-build-input-screen.md) — the extracted tree has a candidate kernel config but lacks the checked cross-toolchain and Android product/boot inputs for a reproducible MLR-W09 `.118` artifact.
- [Evidence E039](evidence/2026-12-03-huawei-arm64-image-targets.md) — the supplied defconfig selects the ARM64 `Image.lz4` default target; README image names do not consistently match the source rules.
- [Evidence E040](evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md) — the live and candidate configs both set `CONFIG_ARM64_LZ4=y`; this single-option match does not prove exact source or artifact identity.
- [Evidence E041](evidence/2026-12-03-huawei-packaging-reference-screen.md) — selected `vendor`/`external` build metadata contains no explicit reference linking those kernel image targets to boot-image packaging.
- [Evidence E042](evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md) — ordinary boot-control slot getters are not available on the shell PATH; the slot layout remains unknown.
- [Evidence E043](evidence/2026-12-03-android12-gsi-vintf-exact-interface-screen.md) — exact tuple parsing confirms seven required entries in the pinned GSI base manifest; this remains a partial, non-formal check.
- [Evidence E038](evidence/2026-12-03-huawei-model-specific-recovery-screen.md) — Huawei lists the MLR-W09 support page but its reviewed restore guidance is generic and does not verify model/firmware recovery.
- [Read-only probing](docs/probing.md) — reproducible baseline and proposed metadata checks.
- [Agent instructions](AGENTS.md) and [contributing](CONTRIBUTING.md) — safety, reproducibility and publication policy.

## Hard constraints

The owner has one working device and does not consent to disassembly or hardware modification. No test points, soldering, chip removal, voltage glitching, or other invasive methods. Default to read-only ADB and offline analysis of lawfully obtained files. Do not run a command that alters device state, risks data loss or bricking, or requires a recovery procedure without specific prior human approval and a validated recovery plan. No brute force or unverified flashing instructions. If a method requires hardware intervention, it is out of scope for this device.

This is an independent community research effort, not affiliated with Huawei, Google or LineageOS. No commercial unlock services or unverified binaries are endorsed. Original documentation and future code licensing are pending owner selection; third-party content retains its own license.
