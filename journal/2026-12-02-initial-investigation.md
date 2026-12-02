# 2026-12-02 — Entry 001: Establishing the baseline

**Research question:** Is there a credible software-only route to an alternative OS on the global MatePad Mini?

**Participants:** Device owner (provided diagnostic output and source portal screenshot); ChatGPT/LLM-assisted web research and analysis. Exact model versions and capture time not independently logged. No new device commands were executed by the documentation agent.

## What happened

1. Initial web searches for existing MatePad Mini ROMs, root, custom recovery and bootloader unlocks found no reproducible model-specific result. Related Snapdragon MatePad work was noted but is not transferable evidence.
2. The owner located official Huawei source listings for Mclaren, including global MLR-W09 4.3.0 and Chinese 5.x/6.x variants. Download attempts in the research environment failed; the contents were not inspected.
3. Owner supplied an ADB diagnostic transcript. [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md) records selected non-personal facts: ARM64, Android 12, Treble enabled, VNDK 31, Linux 5.10.43, dynamic partitions and VINTF declarations. This strengthened the software-side case for a GSI.
4. The same transcript reported locked bootloader, green verified boot, enforcing verity and OEM unlock disallowed. `/proc/cmdline`, `/proc/partitions` and kernel log access were denied; no workaround attempted.
5. Created the documentation baseline and defined software-only research constraints. No GSI, ROM, bootloader or recovery modifications were tested.

## Outcome

**Observed:** Android-compatible architecture, stock lock state, source listing, permission denials. **Inference:** stock-vendor GSI may be a reasonable future milestone if a legitimate boot path and safe recovery are established. **Unknown:** actual GSI compatibility, source completeness, whether an unlock will ever be available.

## Next session

Obtain official source archive locally, record SHA-256 and inventory; verify whether matching kernel sources/configuration exist. Gather only missing read-only metadata per [probe plan](../docs/probing.md). Do not repeat the full private property dump. No invasive hardware work. Record new evidence in a new dated entry.
