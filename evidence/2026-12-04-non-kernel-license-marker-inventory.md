# E152: Official source archive non-kernel license-marker inventory

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, extend the exact-archive marker screen to the `external/` and `vendor/` source trees.

**Research question:** What SPDX header and license/notice filename markers appear in those two subtrees of the checksum-matched MLR-W09 source archive?

**Scope:** Rechecked the official source archive against E085's exact size and SHA-256, then streamed its `external/` and `vendor/` regular files without extracting them. For each file, the scan inspected at most its first 65,536 bytes for an SPDX identifier line and NUL bytes. Filename matches used the basename tokens `license`, `licence`, `copying`, `notice`, `copyright` and `patent`. The scan retained aggregate counts only; it did not interpret license terms or publish source paths.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`, `re`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) agent checked the count arithmetic, marker scope and claim boundaries from the report and aggregate outputs without accessing the source archive; no correction was requested. No human validation was recorded.

## Findings

**Observed:** The archive matched E085's size of 612,454,394 bytes and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. Its source root was `Code_Opensource/`. No files were extracted or changed.

**Observed:** In `external/`, the scan counted 53,098 regular files. It found an SPDX identifier line in the first 65,536 bytes of 12,512 files and no matching line in that window for 40,586 files. The scanned header window contained a NUL byte in 1,590 files. The filename screen found 270 regular files with a selected license/notice basename token. The subtree had 41 first-level directories; all 41 contained at least one filename match, while 10 contained at least one file with an SPDX line in the scanned header window.

**Observed:** In `vendor/`, the scan counted 11,471 regular files. It found an SPDX identifier line in the first 65,536 bytes of 67 files and no matching line in that window for 11,404 files. The scanned header window contained a NUL byte in 381 files. The filename screen found 29 regular files with a selected license/notice basename token. The subtree had one first-level directory, which contained both filename matches and files with an SPDX line in the scanned header window.

**Inference:** These counts extend E120's exact-archive kernel marker inventory to two additional source trees. They identify locations for a later component-level review but do not establish which files are covered by a directory license, whether all notices are present, or whether redistribution conditions are satisfied.

**Limitations:** SPDX matching is limited to the first 65,536 bytes and raw lines were not normalized or interpreted. The NUL count applies only to those scanned windows and can overlap the SPDX count. Filename tokens are a heuristic and do not establish legal scope. No component attribution, license compatibility analysis, notice review, source-offer assessment, or legal determination was performed.

**Not tested:** Redistribution, legal compliance, device operation, or build packaging.

**Sources:** [E008](2026-12-02-huawei-license-marker-inventory.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), and [E120](2026-12-04-kernel-license-marker-inventory.md).

**Next:** Keep the component/license coverage review open before redistribution. See [E120](2026-12-04-kernel-license-marker-inventory.md) for the kernel subtree.
