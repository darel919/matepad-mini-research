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
| Kernel source | Huawei download listing identified; archive contents unverified |
| GSI / custom ROM | untested; no working public port verified in initial search |

Treble and vendor separation are promising, not proof of GSI compatibility. Boot authorization is the principal known blocker. A stock-vendor GSI is a possible future milestone, not an install recommendation.

## Read the research

- [Research diary](journal/2026-12-02-initial-investigation.md) — first entry, including failed attempts.
- [Device baseline](docs/device-baseline.md) — technical findings and uncertainties.
- [Sources and prior art](docs/sources.md) — primary references and related work.
- [Roadmap](docs/roadmap.md) — milestones with evidence gates.
- [Evidence E001](evidence/2026-12-02-mlr-w09-4.3.0.118/README.md) — selected diagnostic artifacts.
- [Read-only probing](docs/probing.md) — reproducible baseline and proposed metadata checks.
- [Agent instructions](AGENTS.md) and [contributing](CONTRIBUTING.md) — safety, reproducibility and publication policy.

## Hard constraints

The owner has one working device and does not consent to disassembly or hardware modification. No test points, soldering, chip removal, voltage glitching, or other invasive methods. Default to read-only ADB and offline analysis of lawfully obtained files. Do not run a command that alters device state, risks data loss or bricking, or requires a recovery procedure without specific prior human approval and a validated recovery plan. No brute force or unverified flashing instructions. If a method requires hardware intervention, it is out of scope for this device.

This is an independent community research effort, not affiliated with Huawei, Google or LineageOS. No commercial unlock services or unverified binaries are endorsed. Original documentation and future code licensing are pending owner selection; third-party content retains its own license.
