# E140: G008 archive binary-marker and kernel helper screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether non-text archive members or the kernel image helper identify firmware `.118` or connect the candidate `Image.lz4` to Huawei packaging.

**Research question:** Do the official MLR-W09 HarmonyOS 4.3.0 source archive's member bytes contain the exact firmware/CUST identifiers or packaging markers, and does `kernel/tools/pack_kernerimage_cmd.sh` specify a kernel input?

**Scope:** Re-read the public Huawei MLR-W09 source listing, downloaded the linked archive to a temporary file, checked it against E085's full size and SHA-256, then scanned all regular member bytes in memory. A later scoped local search found three archive copies with the E085 size/hash and two helper copies with the same member hash; the helper and adjacent `mkbootimg` metadata were read from the verified archive. No archive member was extracted to a persistent path. No script or binary was executed, no device was queried, and the temporary download was removed.

**Tools:** curl 8.7.1; Python 3.14.4 standard library (`hashlib`, `json`, `re`, `tarfile`, `tempfile`, `urllib.parse`); macOS 27.2.1. No repository dependency changed.

## Findings

**Observed:** The official listing query returned one `MLR-W09_ HarmonyOS4.3.0` row. Its download resolved to `download-c1.huawei.com` and returned HTTP 200 with zero curl stderr bytes. The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`.

The scanner read 169,147 tar members, including all 154,251 regular files and 2,048,141,366 decompressed bytes. It found 1,992 members containing at least one NUL byte, matching E118's count. Matching was case-insensitive ASCII byte-substring search across member contents; the table counts each member once per token.

| Token | NUL-containing members | Members without NUL | Notes |
|---|---:|---:|---|
| `4.3.0.118` | 0 | 0 | Exact firmware marker absent from all scanned member bytes |
| `C301E3R1P2` | 0 | 0 | Exact CUST/build marker absent from all scanned member bytes |
| `Image.lz4` | 0 | 6 | No NUL-containing match; examples are kernel build files |
| `KBUILD_IMAGE` | 0 | 12 | No NUL-containing match; examples are kernel build files |
| `mkbootimg` | 1 | 4 | The NUL-containing member is `kernel/tools/mkbootimg` |
| `boot.img` | 0 | 102 | No NUL-containing match; examples are source/documentation files |
| `vendor_boot.img` | 0 | 0 | No matching member bytes found |
| `ramdisk` | 14 | 542 | NUL-containing examples include files under `external/syslinux` |

The archive's `Code_Opensource/kernel/tools/pack_kernerimage_cmd.sh` is 410 bytes, mode `0755`, SHA-256 `542882cc0c8afcd7b1b3da3bb2408cf9c8232e85c0cc752268ada4bad83bbeb4`. It invokes the adjacent `./mkbootimg` with boot header settings and `--output kernel.img`. The command has no `--kernel <file>` or `--ramdisk <file>` argument and does not name `Image.lz4`, `Image.gz`, `zImage`, `.118`, or `C301E3R1P2`. Its arguments include Android OS version 12 and patch level `2021-10-05`.

The adjacent `Code_Opensource/kernel/tools/mkbootimg` member is a 14,030,447-byte ELF file marked mode `0755`, SHA-256 `f5b8f4b7959f16591bdfc2c8b9d0c5a8302b9d80bde1cd641ed06236ef9040ca`. It was not executed.

A follow-up static scan of that hash-verified ELF searched printable ASCII sequences of at least four bytes case-insensitively for `--kernel`, `--ramdisk`, `--output`, `kernel.img`, `ramdisk.img`, and `Image`. It found no literal matches for the selected strings, yielding no option- or input-name clue. It does not establish whether the program accepts other arguments or uses defaults.

**Inference:** The archive contains a kernel-tools script and an `mkbootimg` ELF, but the script does not name an input image that can be tied to E107's `Image.lz4`. These members add no exact firmware `.118` mapping or verified Huawei packaging input. This extends E041's `vendor`/`external` search into the kernel tools directory without resolving the package path.

**Unknown:** Whether this HarmonyOS 4.3.0 source row corresponds to firmware `4.3.0.118(C301E3R1P2)`, how the helper is invoked, what input image the bundled tool consumes, and which artifact Huawei's firmware packaging uses.

**Limitations:** The archive scan searched literal ASCII strings in member bytes. It does not decompress nested archive members, interpret encoded strings, establish that any member is invoked by the firmware build, or prove source-to-firmware correspondence. The ELF follow-up searched only printable ASCII sequences of at least four bytes; absent strings do not establish the tool's full argument handling or defaults. The NUL-byte class is a screening category, not a complete binary-file classifier.

**Not tested:** Helper execution, `mkbootimg` execution, image assembly, firmware installation, bootability, or any device operation.

## Reproduction

Use E019's read-only portal GET and retain the unique row's `downloadUrl` only in memory. The successful archive request was equivalent to `curl -fsSL --max-time 600 -o <private-temp> <downloadUrl>`; it returned HTTP 200, exit status 0, and zero curl stderr bytes. Require the temporary file to be exactly 612,454,394 bytes with E085's SHA-256 before parsing it.

Open the verified archive with Python's standard-library `tarfile` in `r|gz` mode. For every regular member, read `extractfile(member)` in 1 MiB chunks, detect whether any chunk contains NUL, and search case-insensitive ASCII bytes for `4.3.0.118`, `C301E3R1P2`, `Image.lz4`, `KBUILD_IMAGE`, `mkbootimg`, `boot.img`, `vendor_boot.img`, and `ramdisk`. Carry an overlap of the longest token length minus one between chunks and count each marker once per member. The corrected scanner exited 0. Then read only `Code_Opensource/kernel/tools/pack_kernerimage_cmd.sh` and `Code_Opensource/kernel/tools/mkbootimg` from a local archive copy whose full size and SHA match E085. The ELF static follow-up searches printable ASCII sequences of at least four bytes case-insensitively for the option and image-name strings listed above. Do not execute either member or retain the archive URL or host paths.

**Sources:** [E019](2026-12-02-huawei-mlr-w09-source-listing.md), [E039](2026-12-03-huawei-arm64-image-targets.md), [E041](2026-12-03-huawei-packaging-reference-screen.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E107](2026-12-03-kernel-build-result.md), and [E118](2026-12-04-g008-source-firmware-packaging-screen.md).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the archive count arithmetic, E085 size/SHA provenance, marker-count scope, and the helper's explicit arguments. It asked the summaries to name the exact firmware/CUST strings; README, `docs/sources.md`, and `docs/roadmap.md` were updated, and the reviewer confirmed the wording issue was resolved. A follow-up review confirmed the hash-verified ELF scan and six selected printable-string searches. It flagged the phrase "no usage clue" as broader than the selected literals supported; E140 and Entry 140 now limit the conclusion to those strings, and the reviewer confirmed the correction. No privacy or claim-boundary issue remains. No human validation has been recorded.

**Next:** Keep the `.118` mapping and exact packaging input unknown. Do not run the helper or bundled tool, package the candidate, or send it to the tablet without an explicit firmware/source mapping and reviewed input evidence.
