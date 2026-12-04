# E154: Exact-archive package-root license-marker screen

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, verify the package-root license/notice filename screen directly in the checksum-matched archive.

**Research question:** Does the official MLR-W09 source archive contain a root-level regular file whose basename suggests license/licence, copying, notice, copyright or patent material?

**Scope:** Rechecked the local source archive against E085's size and SHA-256, then streamed tar member metadata for direct children of `Code_Opensource/`. The scan counted regular files, directories, symlinks and other member types and matched six selected basename tokens. It did not read file contents, print member names, extract files or modify the archive.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) reviewer checked the aggregate results, claim boundaries and privacy wording without accessing the source archive. It requested naming the British spelling `licence` in the question; the wording was corrected. No remaining issue was reported. No human validation was recorded.

## Findings

**Observed:** The archive matched E085's size of 612,454,394 bytes and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. Its source root had three direct regular files and three direct directories, with no direct symlink or other member type. None of the three regular-file basenames contained `license`, `licence`, `copying`, `notice`, `copyright` or `patent`.

**Inference:** The exact-archive root-level filename screen agrees with E008's extracted-tree result that no root-level license/notice filename was present. This does not establish that the README files contain no licensing information or that the source subtrees lack applicable license terms.

**Unknown:** The contents of the three root-level files and the license/notice scope applicable to any component remain unreviewed.

**Limitations:** This was a basename-only screen of direct root files. It did not inspect contents, infer component boundaries, or assess legal or redistribution obligations.

**Not tested:** License interpretation, notice compliance, redistribution rights, build packaging or device operation.

**Sources:** [E154](2026-12-04-source-archive-root-license-marker-screen.md), [E008](2026-12-02-huawei-license-marker-inventory.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), and [E152](2026-12-04-non-kernel-license-marker-inventory.md).

**Next:** Keep component-level license and notice coverage unknown; the root-level filename scan found no additional review lead.
