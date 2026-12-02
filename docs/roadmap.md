# Roadmap and evidence gates

| Phase | Status | Completion criterion |
|---|---|---|
| 0 — Baseline | Complete for initial capture | E001 and limitations documented |
| 1 — Source inventory | Blocked on archive retrieval | Official package hash, inventory, provenance and license review |
| 2 — Device metadata | In progress | Read-only slot, partition size and vendor compatibility evidence where accessible |
| 3 — Offline compatibility | Not started | Identify matching kernel/toolchain, framework/vendor dependencies, candidate GSI constraints without touching device |
| 4 — Boot authorization | Blocked | Verified, model-specific, owner-authorized software-only path and validated recovery plan |
| 5 — First alternative OS boot | Not started | Human-approved test on suitable hardware, reproducible boot log; no destructive tests on daily-use tablet without explicit approval |
| 6 — Hardware bring-up | Not started | Display, touch, GPU, audio, Wi-Fi, Bluetooth, power, suspend, charging, sensors, cameras and stylus validated individually |
| 7 — Community release | Not started | Reproducibility, recovery instructions, license audit, known limitations and independent validation |

A later phase is not authorization to execute it. If a safe boot path is unavailable, continue offline research or stop. The owner is not obligated to risk a functional device. A failed or inconclusive result is a useful research outcome.
