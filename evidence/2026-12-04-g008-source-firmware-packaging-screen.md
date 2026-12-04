# E118: official source archive firmware and packaging screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether Huawei's public source archive identifies firmware `.118` or the kernel image used for packaging.

**Research question:** Does the complete MLR-W09 HarmonyOS 4.3.0 archive contain a textual link to firmware `4.3.0.118(C301E3R1P2)` or to a non-kernel packaging input for the ARM64 candidate?

**Scope:** Re-read the unique MLR-W09 portal row and streamed its HTTPS archive through an in-memory tar reader. The archive was not written to disk or extracted. The scanner read text-like regular files and skipped files containing a NUL byte; no files exceeded the 64 MiB scan limit. No archive member was executed, no device was queried, and no device state changed.

**Tools:** macOS 27.2.1, curl 8.7.1 and Python 3.14.4 standard library (`gzip`, `hashlib`, `json`, `re`, `tarfile`, `urllib.parse`). No separate human review was recorded.

## Findings

**Observed:** Huawei's MLR-W09 query returned one row, `MLR-W09_ HarmonyOS4.3.0`, with file version `HarmonyOS4.3.0` and displayed size `584.08 MB`. Its linked archive streamed successfully and matched E085's 612,454,394-byte SHA-256: `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The archive had 154,251 regular files totaling 2,048,141,366 bytes.

**Observed:** The full archive scan examined 152,259 text-like regular files; 1,992 files contained a NUL byte and were skipped. No files exceeded the scan limit. Neither `4.3.0.118` nor `C301E3R1P2` appeared in any scanned text file.

**Observed:** A second pass over all non-kernel text files found no `Image.lz4` or `KBUILD_IMAGE` references outside the kernel tree, and no screened image-target references under `vendor`. It found generic substrings under `external` and the package README files:

| Search token | `vendor` files | `external` files | Other files | Notes |
|---|---:|---:|---:|---|
| `Image.lz4` | 0 | 0 | 0 | No non-kernel text reference found |
| `KBUILD_IMAGE` | 0 | 0 | 0 | No non-kernel text reference found |
| `Image.gz` | 0 | 44 | 1 | The other hit is `README_Kernel.txt`; external hits include unrelated image/test text |
| `zImage` | 0 | 140 | 1 | The other hit is `README_Version.txt`; external hits include unrelated kernel/test text |
| `mkbootimg` | 0 | 3 | 0 | All three hits are in external U-Boot documentation or headers |
| `bootimage` | 0 | 7 | 1 | The other hit is `README_Version.txt`; external hits do not identify Huawei packaging |

The search uses case-insensitive substring matches. Generic `Image.gz`, `zImage`, `mkbootimg`, and `bootimage` occurrences are not evidence of the MLR-W09 firmware build input. E037 records that the two package README files give conflicting output names, while E039 records the candidate kernel's `Image.lz4` target.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the archive counts against E085 and agreed that generic substring hits do not establish a packaging input. The reviewer found no privacy issue or overclaim. No human validation was recorded.

**Inference:** The archive's portal metadata identifies only the MLR-W09 model and HarmonyOS 4.3.0 line. The scanned text provides no link to firmware `.118`. The archive also provides no explicit non-kernel reference to `Image.lz4` or `KBUILD_IMAGE`; its generic external hits and conflicting README names do not identify the artifact consumed by Huawei's packaging.

**Unknown:** Whether this source archive matches firmware `4.3.0.118(C301E3R1P2)`, which kernel image Huawei packages, and whether the candidate can boot on any device.

**Not tested:** Binary strings or metadata, a distinct stock firmware package, boot-image assembly, bootability, or device operations. This scan does not rule out mappings in generated build systems, binary data, unavailable package infrastructure, or sources outside the archive.

## Reproduction

Use the Huawei MLR-W09 listing query in [E019](2026-12-02-huawei-mlr-w09-source-listing.md) and select its unique `MLR-W09_ HarmonyOS4.3.0` row. Keep the returned download locator in memory. Stream that HTTPS response into a Python `tarfile` reader without extracting members, and require the complete stream to match E085's SHA-256 and byte count before accepting scan results.

The firmware text expression was `4\.3\.0\.118|C301E3R1P2`, case-insensitive. The non-kernel text screen used the case-insensitive substrings `Image\.lz4`, `Image\.gz`, `zImage`, `KBUILD_IMAGE`, `mkbootimg`, and `bootimage`. It counted matching files by top-level `vendor`, `external`, and other package paths. NUL-containing files were skipped as binary; the 64 MiB per-file limit skipped no files. Both archive passes exited 0 after the raw archive size and digest matched E085.

The scanner was an inline read-only script and was not retained as a reusable tool. Exact portal request headers and query parameters are recorded in E019.

**Sources:** [E019](2026-12-02-huawei-mlr-w09-source-listing.md), [E037](2026-12-03-huawei-source-build-input-screen.md), [E039](2026-12-03-huawei-arm64-image-targets.md), [E041](2026-12-03-huawei-packaging-reference-screen.md), and [E085](2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Keep source-to-firmware mapping and packaging input unknown. Do not package or send the candidate to the tablet without distinct firmware and packaging evidence.
