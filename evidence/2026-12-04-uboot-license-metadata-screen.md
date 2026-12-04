# E157: Exact-archive external/u-boot license metadata screen

**Capture date:** 2026-12-04

**Goal:** Phase 1 source inventory, inspect selected license and notice metadata in the large `external/u-boot/` source subtree.

**Research question:** What license and notice markers are present in this subtree, and do its root documents assign terms to every file or establish device use?

**Scope:** Rechecked the official source archive against E085's size and SHA-256. Streamed `external/u-boot/` archive members without extraction, counted first-65,536-byte SPDX markers, and read six filename-marker files plus the `Licenses/` catalog in memory. No binary was executed and no source text was copied into the repository.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`, `stat`, `re`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) reviewer confirmed the totals reconcile with E155 and the report does not claim device use or package boundaries; it requested no corrections. No human validation was recorded.

## Findings

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. Counts for `external/u-boot/` reconcile with E155: 14,844 regular files, 9,210 with an SPDX identifier line in the first 65,536 bytes, 5,634 without a match in that window, 34 header windows containing NUL, and six filename-marker files. The subtree contains 14 direct files and 22 direct directories, with no symlink or other member type.

**Observed:** The six basename-marker paths are `LICENSE`, `MODULE_LICENSE_GPL`, `NOTICE`, `cmd/license.c`, `fs/jffs2/LICENCE`, and `lib/lzma/license.txt`. `MODULE_LICENSE_GPL` is empty (0 bytes); `cmd/license.c` is source code with a `GPL-2.0+` header. `fs/jffs2/LICENCE` is 1,413 bytes and its text states GPL version 2 or later. `lib/lzma/license.txt` is 65 bytes and states that the LZMA SDK is placed in the public domain.

**Observed:** `LICENSE`, `NOTICE`, and `Licenses/README` are byte-identical 7,110-byte files with SHA-256 `7e354ab349b7c11f1fe93639c3096bfe2bb4591659caaa712e2ee101299cf1d4`. Each contains 13 `SPDX-License-Identifier` lines. Their text describes per-file exceptions and separately discusses standalone applications. The `Licenses/` directory contains 13 direct files, including named license texts and an `Exceptions` file.

**Observed:** The other selected marker files have these hashes: `MODULE_LICENSE_GPL`, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; `cmd/license.c`, SHA-256 `fbb94ec1c19dcd89c12fd3296938268eb41ee4e380be31c822f25ee16401937c`; `fs/jffs2/LICENCE`, SHA-256 `bf3c94946e93bf3def3106f0f5ef7e6ed86f82406edacaca1a20d445c6b00ffb`; and `lib/lzma/license.txt`, SHA-256 `69499fbc4f26431070088852195dc311093cbfcf885b6ea5d8e5b25f7ad9026f`.

**Inference:** The subtree has multiple license and notice signals, and its root text itself refers to per-file exceptions. Filename hits include an empty marker and a source file, so the six-name count is not six independent license documents. This screen does not assign terms to all 5,634 files without a detected SPDX line.

**Unknown:** Whether any `external/u-boot/` source is included in the MLR-W09 build or firmware, which package boundaries apply within the subtree, and which terms govern each unmarked file remain unknown.

**Limitations:** The SPDX count is a bounded header scan; expressions were not normalized or interpreted. Only selected license and marker files were read. No build-inclusion graph, device bootloader identity, compatibility or redistribution assessment was established.

**Not tested:** Whether the tablet uses U-Boot, license compliance, redistribution, packaging or device operation.

**Sources:** [E157](2026-12-04-uboot-license-metadata-screen.md), [E155](2026-12-04-source-component-license-marker-map.md), [E156](2026-12-04-kernel-license-text-and-guide-screen.md), and [E085](2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Treat `external/u-boot/` as a source-review lead only. Do not infer that it is built into or used by the MLR-W09.
