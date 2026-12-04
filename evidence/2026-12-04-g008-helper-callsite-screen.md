# E143: G008 packaging-helper call-site and output-name screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether Huawei's public MLR-W09 source archive textually connects the kernel image helper to a build caller.

**Research question:** Does any direct regular-file member in the E085 hash-verified archive contain the helper filename `pack_kernerimage_cmd.sh`, or name the helper's declared `kernel.img` output outside the helper itself?

**Scope:** Reused a local archive copy from the prior G008 workspace only after its full byte count and SHA-256 matched E085. Opened the gzip tar stream in read-only mode and scanned every direct regular-file member's contents in two passes for the helper filename `pack_kernerimage_cmd.sh` and declared output name `kernel.img`, both as case-insensitive ASCII substrings. Read member data in 1 MiB chunks with overlap across chunk boundaries. No members were extracted, no code or binary was executed, no network request was made, and no device was queried.

**Tools:** Python 3.14.4 standard library (`hashlib`, `pathlib`, `tarfile`); macOS 27.2.1. No external package or repository dependency was used.

## Findings

**Observed:** The local archive was 612,454,394 bytes with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, matching E085. Each pass read 154,251 regular files and 2,048,141,366 decompressed bytes; 1,992 members contained at least one NUL byte. No member content contained the case-insensitive ASCII substring `pack_kernerimage_cmd.sh`. The case-insensitive substring `kernel.img` occurred in one member only: `Code_Opensource/kernel/tools/pack_kernerimage_cmd.sh` itself.

**Inference:** The hash-verified source archive contains the helper, but these direct member-content scans found neither a literal helper filename reference nor an outside-helper reference to its declared output name. This does not establish that Huawei does not invoke the helper: invocation could be generated, indirect, external to the archive, or performed by a packaging system not represented in these source files. It also does not resolve the helper's effective arguments, source-to-firmware mapping, the artifact Huawei packages, or E107 bootability.

**Unknown:** Whether the helper is called by Huawei's actual firmware build, whether another script supplies its inputs, and which kernel or boot artifact is consumed by packaging.

**Limitations:** The scan searched direct archive-member bytes only. It did not inspect member names as search targets, decompress nested archives, execute build generation, trace shell expansion, or inspect any external Huawei packaging service. Zero literal matches are not evidence that the helper is unused.

**Not tested:** Helper or ELF execution, shell expansion, boot-image assembly, firmware installation, bootability, or device operations.

## Reproduction

Before scanning, the archive was checked against E085's 612,454,394-byte size and SHA-256. Python's standard-library `tarfile` opened it in `r|gz` mode. For each regular member, `extractfile` was read in 1 MiB chunks; each pass retained an overlap of one byte less than its needle to preserve matches spanning chunk boundaries: 22 bytes for the 23-byte helper name and 9 bytes for the 10-byte output name. Each chunk plus overlap was lowercased and searched separately for `b'pack_kernerimage_cmd.sh'` and `b'kernel.img'`. No member was written to disk.

Sanitized output:

```text
archive_bytes=612454394
archive_sha256=1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8
regular_members_scanned=154251
decompressed_bytes_scanned=2048141366
nul_containing_members=1992
match_mode=case-insensitive ASCII substring in direct regular-member contents
reference_hit_members=0
kernel_img_hit_members=1
kernel_img_hit_member=Code_Opensource/kernel/tools/pack_kernerimage_cmd.sh
kernel_img_hit_members_outside_helper=0
```

**Sources:** [E019](2026-12-02-huawei-mlr-w09-source-listing.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E140](2026-12-04-g008-archive-binary-marker-screen.md), and [E141](2026-12-04-g008-embedded-mkbootimg-source-screen.md).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the E085 size/hash match, archive counts, overlap lengths, and both match counts: zero helper-filename hits and one `kernel.img` hit in the helper, with no outside-helper hit. It found no privacy issue and asked README and roadmap to specify that the scan covered regular-file members; those summaries were corrected and confirmed in a follow-up. It also reviewed the `kernel.img` addition and found no actionable issue. No human validation has been recorded.

**Next:** Keep the helper's build-caller relationship and firmware packaging input unknown. Do not run the helper or bundled tool, package the candidate, or send it to the tablet without a verified source/firmware mapping and reviewed packaging inputs.
