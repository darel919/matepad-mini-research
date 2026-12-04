# E156: Exact-archive kernel license text and guide screen

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, inspect the license pointer and file-level licensing guide for the kernel source used in G008.

**Research question:** What does the exact kernel subtree's `COPYING` file reference, and does the archive include the referenced license, exception and SPDX guidance files?

**Scope:** Rechecked the official source archive against E085's size and SHA-256. Read four exact kernel archive members in memory: `COPYING`, `LICENSES/preferred/GPL-2.0`, `LICENSES/exceptions/Linux-syscall-note`, and `Documentation/process/license-rules.rst`. No files were extracted, written to disk or copied into this repository. This was a source-text inventory, not a legal or redistribution assessment.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`, `re`, `stat`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) reviewer checked the claim boundaries, source pointers and limited keyword-screen wording; it flagged an article typo in a file-size phrase, which was corrected. It found no issue with the keyword-screen limitation and reported no remaining scope issue. No human validation was recorded.

## Findings

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`.

**Observed:** `kernel/COPYING` is a 496-byte file with SHA-256 `fb5a425bd3b3cd6071a3a9aff9909a859e7c1158d54d32e07658398cd67eb6a0`. It carries `GPL-2.0 WITH Linux-syscall-note`, identifies the kernel terms as version 2 only, points to `LICENSES/preferred/GPL-2.0`, `LICENSES/exceptions/Linux-syscall-note`, and `Documentation/process/license-rules.rst`, and says other licenses may also apply.

**Observed:** The referenced GPL text exists as an 18,729-byte file with SHA-256 `f6b78c087c3ebdf0f3c13415070dd480a3f35d8fc76f3d02180a407c1c812f79`; its text identifies the GNU General Public License, version 2, June 1991. The referenced exception file exists as a 1,258-byte file with SHA-256 `8e378ab93586eb55135d3bc119cce787f7324f48394777d00c34fa3d0be3303f` and carries the `Linux-syscall-note` exception identifier.

**Observed:** `Documentation/process/license-rules.rst` exists as an 18,024-byte file with SHA-256 `eabaa82f704625a0be40f248f0888b236d320121a951ce6880099d5491b5e0ec`. It contains 32 `SPDX-License-Identifier` references and documents file-header placement and SPDX expression syntax, including versioned `-only` and `-or-later` examples. A separate case-insensitive line screen for the literal terms `default`, `fallback`, `no SPDX`, `without SPDX`, `missing`, `not specified`, `licenseless` and `license tag` found no matching lines in the 485-line guide; this keyword result does not establish that the guide has no fallback rule.

**Inference:** The kernel archive includes the license materials and file-level tagging guide named by its `COPYING` pointer. Since that pointer also says other licenses may apply, its presence does not establish which terms apply to files without a detected SPDX header or satisfy notice and redistribution obligations.

**Unknown:** File-by-file license assignment, the scope of directory-level terms, notices for each included component, and any redistribution conditions remain unreviewed. E120's 31,696 non-NUL kernel files without an SPDX line in the scanned header window are not assigned a license by this screen.

**Limitations:** The inspection covered only four named source members. It did not interpret license obligations, map every kernel file to a term, inspect build outputs for corresponding notices, or assess compatibility or redistribution.

**Not tested:** Legal compliance, redistribution, packaging, device operation or bootability.

**Sources:** [E156](2026-12-04-kernel-license-text-and-guide-screen.md), [E120](2026-12-04-kernel-license-marker-inventory.md), and [E085](2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Keep file-level coverage and redistribution obligations unknown. Use the guide to plan a bounded file-to-license review before making any distribution claim.
