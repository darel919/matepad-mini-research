# E155: Exact-archive first-level license-marker map

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, map SPDX and license/notice filename markers by first-level directory in the exact `external/` and `vendor/` archive trees.

**Research question:** How do the E152 marker totals distribute across each first-level source directory, to guide later component review?

**Scope:** Rechecked E085's exact archive and streamed regular tar members under `Code_Opensource/external/` and `Code_Opensource/vendor/`. For each file, inspected at most the first 65,536 bytes for an SPDX identifier line and NUL byte, and matched the basename against `license`, `licence`, `copying`, `notice`, `copyright` and `patent`. Counts are grouped by the first path component below `external/` or `vendor/`; these directory names are not assumed to be complete package boundaries. No files were extracted, no source text was retained, and no deeper file paths were published.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`, `re`, `json`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) reviewer checked the TSV arithmetic, package-boundary wording and privacy limits against the report and table; it requested no corrections. No human validation was recorded.

## Findings

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The map includes 41 first-level `external/` directories and one `vendor/` directory. Per-directory totals reconcile exactly with E152: `external/` has 53,098 regular files, 12,512 files with an SPDX line in the scanned header window, 40,586 without a match there, 1,590 windows containing NUL, and 270 filename-marker files. `vendor/` has 11,471 regular files, 67 SPDX-marked files, 11,404 without a match in the window, 381 NUL-containing windows, and 29 filename-marker files.

**Observed:** Ten of the 41 first-level `external/` directories contain one or more files with an SPDX identifier line in the scanned window; the other 31 contain none in that window. All 41 have at least one filename-marker match. The single first-level `vendor/` directory has both SPDX and filename-marker matches. Exact counts by directory are in [the sanitized TSV](2026-12-04-source-component-license-marker-totals.tsv).

**Inference:** The map narrows where a later component-level license and notice review can start. First-level directories may contain nested or multiple projects; the marker counts do not define package boundaries or show which license applies to which file.

**Limitations:** SPDX matching covers only the first 65,536 bytes and expressions were not normalized or interpreted. NUL-window counts may overlap SPDX counts. Filename tokens are a heuristic. The TSV reports directory names and aggregate counts only; it contains no deeper paths or file contents.

**Not tested:** License compatibility, component attribution, notice or source-offer compliance, redistribution rights, build packaging, or device operation.

**Sources:** [E155](2026-12-04-source-component-license-marker-map.md), [E152](2026-12-04-non-kernel-license-marker-inventory.md), [E120](2026-12-04-kernel-license-marker-inventory.md), and [E085](2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Select a specific first-level directory and inspect its package boundaries and license/notice evidence before making any redistribution claim.
