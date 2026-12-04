# E151: G008 bounded local firmware-candidate screen

**Capture date:** 2026-12-04

**Goal:** G008, check whether an exact-model firmware package is already present in known local research and download areas.

**Research question:** Do known local roots contain a filename-marked MLR-W09 firmware archive or a package whose bounded member metadata names the expected firmware images?

**Scope:** Read-only scan of Downloads, the research checkout, private temporary storage, and the user's cache directory. Search output contained only category counts and sanitized metadata; no path or filename was printed. No device was accessed. No archive was extracted or executed.

**Method:** Python 3.14.4 standard library walked each root without following symlink directories and de-duplicated files by device/inode. It searched path components and filenames for `MLR-W09`, `HWMLR`, `C301E3R1P2`, `4.3.0.118`, `MatePad Mini`, `UPDATE.APP`, `UPDATE_FULL`, `firmware`, and `OTA`. For the one model-marked ZIP in private temporary storage, only the ZIP central directory was read. A 612,454,394-byte `.archive` candidate was hashed as a stream and compared with E085. No member contents were read.

**Tools:** Python 3.14.4 standard library (`collections`, `hashlib`, `os`, `pathlib`, `tarfile`, `zipfile`); macOS 27.2.1. No repository dependency changed.

## Findings

**Observed:** The scan visited 154,472 files in Downloads, 586 in the checkout, 288,107 in private temporary storage, and 6,512 in the cache directory, with no traversal errors.

Downloads contained no model/build-marked filenames or paths. Five small archive-suffix files under paths containing only generic `firmware`/`OTA` markers totaled 1,094,841 bytes; none had an exact model/build marker. Their contents were not inspected. The checkout had 60 model/build-marked files, all Markdown, TSV, or text evidence; it had no marked archive candidate. The cache directory had no matching name or path.

Private temporary storage contained two files under model/build-marked paths. One 612,454,394-byte `.archive` matched E085's published source-archive SHA-256; it is the known Huawei source archive, not new firmware evidence. The other was an 8,762,708-byte ZIP. Its central directory has 10,854 ZIP central-directory entries and 53,399,376 uncompressed bytes, with no duplicate names, absolute paths, parent-traversal components, backslash-containing names, or symlink entries. Among the selected firmware member-name markers (`UPDATE.APP`, `boot.img`, `kernel`, `firmware`, `vbmeta`, `dtb`, and `C301E3R1P2`), none occurred; one entry name contained `MLR-W09`. The ZIP member contents were not read, so its purpose remains unknown.

**Inference:** No exact-model firmware package was identified in the bounded scan. The model-marked ZIP lacks conventional firmware-image names in its directory metadata, but this does not prove that its contents are unrelated firmware. The 612 MB archive is E085's source package, not a stock firmware package.

**Unknown:** Whether a firmware package exists under a generic or unrelated filename, outside the searched roots, or inside the uninspected ZIP; the exact firmware package/digest; firmware-to-source mapping; Huawei packaging input; and candidate bootability.

**Limitations and corrections:** This is a filename/path screen, not a search of every file's contents. The five generic Downloads archives were not opened or hashed. A first metadata reporter emitted an unbounded suffix histogram for the known E085 source archive, so the tool output was truncated; it printed no paths. Its magic-byte check also loaded that source archive into memory. The follow-up verified E085's digest with a streaming hash and reported only bounded counts. No files were changed, extracted, or executed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the claim boundaries and privacy handling but did not access candidate paths, verify hashes, or inspect ZIP metadata. It requested clarifying that 10,854 refers to ZIP central-directory entries and specifying the path forms screened; those wording changes were made. It found no remaining scope or privacy issue. No human validation has been recorded.

**Sources:** [E151](2026-12-04-g008-local-firmware-candidate-screen.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E098](2026-12-03-huawei-stock-firmware-distribution-screen.md), [E131](2026-12-04-g008-public-firmware-and-toolchain-search.md), and [E150](2026-12-04-g008-public-package-metadata-recheck.md).

**Next:** Keep the exact firmware package and source mapping unknown. Do not treat a model-marked temporary ZIP as a firmware package without provenance and integrity metadata; do not extract it or send a candidate to the tablet.
