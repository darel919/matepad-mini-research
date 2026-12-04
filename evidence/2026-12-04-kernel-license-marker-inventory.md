# E120: Kernel subtree SPDX marker inventory

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, measure license and notice markers in the exact official kernel archive before any redistribution review.

**Research question:** What SPDX header markers and license/notice filename candidates appear in the checksum-matched MLR-W09 kernel subtree when case-colliding archive paths remain distinct?

**Scope:** Queried Huawei's public MLR-W09 source listing and streamed the linked HarmonyOS 4.3.0 source archive into a private temporary file. The archive was opened only after its size and SHA-256 matched E085. The scan read kernel archive members without extracting or executing them. It did not query a device, inspect firmware images or assess legal compliance.

**Tools:** macOS 27.2.1, curl 8.7.1 with SecureTransport/LibreSSL 3.3.6, Python 3.14.4 standard library (`hashlib`, `tarfile`, `re`). Collector: Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The official listing returned one row named `MLR-W09_ HarmonyOS4.3.0`, with file version `HarmonyOS4.3.0`. Its archive response was HTTP 200 from `download-c1.huawei.com`; the file was 612,454,394 bytes with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, matching E085 and E117.

**Observed:** The verified archive had 169,147 members, 154,251 regular files, and 14,895 directories below its root. The scan found no unsafe paths, duplicate normalized paths, unsupported member types, read errors or files over 64 MiB. It counted 89,679 regular files and 7,981 directories below `kernel/`, totaling 1,257,926,916 regular-file bytes. Thirteen case-fold collision groups were present and scanned by their exact tar member paths.

**Observed:** Eighteen kernel files contained a NUL byte and were excluded from text-marker scanning. Of 89,661 non-NUL files, 57,965 contained an `SPDX-License-Identifier` line in the first 65,536 bytes. The other 31,696 had no such line in that header window. No SPDX expressions were normalized. Raw strings included `GPL-2.0`, `GPL-2.0-only`, `GPL-2.0-or-later`, `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, and combinations with `Linux-syscall-note`, `CDDL-1.0`, `Linux-OpenIB` and other identifiers.

**Observed:** The filename-only screen found 13 kernel paths whose basenames contain `license`, `licence`, `copying`, `notice`, `copyright` or `patents`. The counts were eight `license`, three `copying`, one `copyright` and one `licence` match:

- `kernel/COPYING`
- `kernel/Documentation/COPYING-logo`
- `kernel/Documentation/process/license-rules.rst`
- `kernel/Documentation/scsi/LICENSE.FlashPoint`
- `kernel/Documentation/translations/it_IT/process/license-rules.rst`
- `kernel/Documentation/translations/zh_CN/process/license-rules.rst`
- `kernel/drivers/atm/nicstarmac.copyright`
- `kernel/drivers/net/LICENSE.SRC`
- `kernel/drivers/net/wireless/marvell/libertas/LICENSE`
- `kernel/fs/jffs2/LICENCE`
- `kernel/include/linux/license.h`
- `kernel/lib/libc_sec/LICENSE`
- `kernel/tools/usb/usbip/COPYING`

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the count arithmetic, exact-path collision scope, and bounded marker interpretation. It found no claim that the scan establishes license coverage or redistribution rights. No human validation was recorded.

**Inference:** The 31,696 non-NUL files without an SPDX marker in the scanned header window need component or directory-level review to determine applicable terms. A filename match or SPDX line does not establish that every file is covered, that notices satisfy redistribution obligations, or that an expression is legally compatible with a future build.

**Unknown:** How the remaining files map to component-level license terms; whether directory-level license files cover files without SPDX headers; whether notices and source-offer obligations are satisfied; and why E008 counted 12 kernel filename matches while this exact archive has 13. E008 did not retain its full path list, so the difference cannot be assigned to a specific case collision.

**Not tested:** Full license-text interpretation, dependency/component attribution, notice compliance, redistribution rights, or any device operation. This is a marker inventory, not a legal or redistribution assessment.

## Reproduction

Repeat the Huawei listing request documented in [E019](2026-12-02-huawei-mlr-w09-source-listing.md), select the unique MLR-W09 HarmonyOS 4.3.0 row, and keep its download locator in memory. Save the archive outside the repository, require HTTP 200, 612,454,394 bytes and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, then open it with Python `tarfile` in streaming mode. Preserve each exact member path. For regular files under `Code_Opensource/kernel/`, read every byte to classify NUL-containing files and scan the first 65,536 bytes of other files for `SPDX-License-Identifier` lines. Count regular filenames containing the six tokens listed above. Do not extract archive members.

The first audit attempt used incorrectly escaped byte and SPDX patterns; its counts were discarded. The corrected run re-fetched the archive, verified the same E085 digest, and produced the results above. Both temporary downloads were removed after the scans. The scanner was an inline standard-library command and was not retained as a reusable script.

**Sources:** [E008](2026-12-02-huawei-license-marker-inventory.md), [E019](2026-12-02-huawei-mlr-w09-source-listing.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), and [E117](2026-12-04-g008-clean-rebuild.md).

**Status:** The complete archive kernel path set now has an SPDX and license/notice filename marker inventory. Component-level license coverage remains unverified before any redistribution.
