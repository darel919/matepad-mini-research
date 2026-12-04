# E153: G008 local model-marked ZIP prefix screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether the model-marked local ZIP from E151 has bounded metadata or file-prefix evidence of a kernel, boot image, DTB, or target firmware package.

**Research question:** Do bounded prefixes from the outer ZIP's regular entries match selected Android image signatures, and do the single nested ZIP's directory names or bounded prefixes identify selected firmware artifacts?

**Scope:** Reidentified the local candidate using E151's ZIP size, central-directory entry count, declared uncompressed total and a model-name marker. No local path, ZIP hash, raw member name or file content was published. The archive was treated as untrusted and potentially private. No file was extracted or executed; the tablet was not queried.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `stat`, `zipfile`, `zlib`, `io`, `re`). Collector: Codex agent (GPT-6). A separate GPT-6-Luna (max) agent recommended this bounded follow-up and reviewed the report's claim boundaries and privacy wording without accessing the candidate artifact. It requested separating outer-prefix findings from nested-name checks and specifying the size field and CRC scope; the wording was clarified. No remaining issue was found. No human validation was recorded.

## Findings

**Observed:** One local file matched E151's 8,762,708-byte size, 10,854 ZIP central-directory entries, 53,399,376 declared uncompressed bytes, and a member name containing `MLR-W09`. The metadata recheck found 10,854 entries and no directories, duplicate names, absolute, drive-relative or parent-traversal paths, backslash-containing names, symlink entries, or encrypted entries. E151's central-directory screen had already found none of its selected firmware-image or target-build name markers in the outer ZIP.

**Observed:** For prefix classification, the scan read at most 4,096 decompressed bytes from each outer entry. The one nested-ZIP outer entry was separately read in full within its declared-size cap so its directory could be inspected. A 40,354,900-byte entry initially exceeded a 16,000,000-byte per-entry screen cap; a separate capped pass read only its first 4,096 bytes. Its prefix did not match the selected signatures. Across the ZIP, one entry began with a nested-ZIP signature. The other 10,853 prefixes, including the large entry's prefix, did not match the selected signatures for Android boot/vendor-boot images, DTB, Android sparse images, AArch64 kernel `Image`, ELF, ZIP, gzip, XZ, bzip2, LZ4, PDF, PNG, JPEG, SQLite or ext filesystem data.

**Observed:** The nested ZIP's outer-entry declared uncompressed size fit the 8,000,000-byte cap. It was read fully into memory, and Python `zipfile` returned its declared bytes without a CRC error for that outer entry. Its central directory had four entries and 5,662,437 declared uncompressed bytes, with no duplicate names, unsafe paths, symlinks or encryption. None of the four member names matched the selected `UPDATE.APP`, boot, vendor-boot, DTB/DTBO, vbmeta, kernel-image or `C301E3R1P2` patterns. A maximum 4,096-byte prefix from each inner entry matched none of the selected Android image, kernel, ELF or ZIP signatures. Nested inspection stopped at depth one.

**Inference:** The inspected prefixes and nested member names provide no positive identification of this file as an MLR-W09 firmware package or as a kernel/boot image bundle. The candidate remains unattributed and its purpose is unknown.

**Unknown:** The ZIP's provenance, the format and contents beyond inspected prefixes, the contents of the 40,354,900-byte entry beyond its first 4,096 bytes, the contents of any deeper nested archive, and whether the file has any relationship to the exact `.118` build or E107's source.

**Limitations:** The outer ZIP's central directory was read, but most entries were not read to completion. Only the outer entry containing the nested ZIP was read through its declared uncompressed size; its CRC passed through Python `zipfile` without error. The other outer entries and the four inner entries were prefix-read only, so their CRCs were not verified. A signature screen can miss custom, wrapped, offset or compressed formats. The 40,354,900-byte entry was not fully read and deeper archives were not inspected. Absence of selected names or signatures does not prove the ZIP contains no firmware. No local candidate hash was calculated, and no private path was retained in public evidence.

**Not tested:** Full archive integrity, firmware authenticity, firmware-to-source mapping, bootability, packaging, device access, or redistribution.

**Sources:** [E151](2026-12-04-g008-local-firmware-candidate-screen.md), [E098](2026-12-03-huawei-stock-firmware-distribution-screen.md), and [E150](2026-12-04-g008-public-package-metadata-recheck.md).

**Next:** Keep the ZIP unattributed and the exact `.118` source mapping, Huawei packaging input and bootability unknown. Do not treat a signature screen as firmware verification. Resume this line only if verifiable provenance or a directly attributable package becomes available.
