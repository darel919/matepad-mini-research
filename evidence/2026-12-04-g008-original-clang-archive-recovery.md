# E149: G008 recovery of E107's original Clang archive

**Capture date:** 2026-12-04

**Goal:** G008, recover the exact Clang archive used for E107 and establish whether E117's clean build used the same extracted compiler tree.

**Research question:** Is a local archive an exact SHA-256 match for E107's recorded Clang archive, and do its files and filesystem metadata match the tree used in E117?

**Scope:** Read-only local search of Downloads, the research checkout, private temporary storage (with `/tmp` treated as an alias of `/private/tmp`), and the user's cache directory. The search printed no private file paths. The matching archive and existing extracted trees were read only. No archive was extracted, no compiler or build command was run, no network request occurred, and no device was accessed.

**Method:** Python 3.14.4 standard library walked only the listed locations and selected files whose names contain `clang` or `416183`. It de-duplicated filesystem objects by device/inode, limited archive candidates to recognized archive suffixes between 10 MB and 1 GB, and computed SHA-256 for each candidate. After finding the E107 digest, `tarfile` read the archive in stream mode and checked member names, types, sizes, modes, mtimes, and symlink targets against the existing extracted E117 compiler tree on a case-sensitive APFS volume. The comparison also checked the E085 source kernel tree and hashed the four retained E117 output artifacts against E107's recorded hashes. No input, output, or archive member was written.

**Tools:** Python 3.14.4 standard library (`hashlib`, `os`, `plistlib`, `stat`, `subprocess`, `tarfile`); macOS 27.2.1 system utilities `hdiutil` and `diskutil`. Their standalone version commands were not supported; the macOS version is recorded. No repository dependency changed.

## Findings

**Observed:** The bounded filename search found 23 candidate names in Downloads, two in the research checkout, 434 in private temporary storage, and none in the cache directory. The Downloads and checkout groups contained no archive candidates. Three unique temporary-storage archives met the suffix and size filters and totaled 1,339,375,837 bytes. One matched E107's exact Clang SHA-256, `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`; it is 446,458,761 bytes. A separate GPT-6-Luna (max) review independently found one exact match with the same size and candidate counts. No candidate path or filename was printed.

The matched archive has 5,968 tar members: 5,557 regular files totaling 1,420,976,713 bytes, 380 directories, and 31 symlinks. It has no other member types, duplicate paths, absolute or parent-traversal paths, or escaping symlink targets. The 5,557-file count matches E107's archive inspection; E117 records the same 5,968-member inventory, including 380 directories and 31 non-escaping symlinks.

Two existing case-sensitive APFS copies of E117's extracted `clang-r416183b1` tree were compared with the matched archive. Each contains the same 5,557 regular-file paths and contents, the same 31 symlink targets, and the same 380 directories. Neither has missing or extra paths. For the selected tree, all regular-file and directory permission modes and archive-second mtimes also match; there are zero metadata mismatches. The E117 archive container SHA differs from E107's SHA, but its extracted tree matches the E107 archive member for member.

The selected build volume's `Code_Opensource/kernel` tree was checked against E085. All 89,679 regular files match the verified Huawei archive, with no missing or extra files and no content or size mismatches.

The existing E117 clean-build output was read without modification. All four artifact hashes match E107:

| Artifact | Bytes | SHA-256 | E107 match |
|---|---:|---|---|
| `.config` | 234,929 | `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144` | Yes |
| `Image` | 44,099,592 | `693c03c4da643c605c54a6702f6d98e8179c2c8e7483e3a47b08829f59a6a56f` | Yes |
| `Image.lz4` | 20,756,243 | `8a6c11abce7610e2f177b810d012f9a06d326f193ad36ed06c3e89de8c0b9f69` | Yes |
| `vmlinux` | 580,588,928 | `acec97a9071039ebf010226ca207fe1112baa45e4c385ad3c459b1ab6f69db44` | Yes |

**Inference:** E107's original Clang archive is now locally recovered by exact SHA-256. E117's successful clean build used a compiler tree whose file contents, executable modes, mtimes, and symlink targets match that exact archive. The preserved clean-build artifacts still match E107. This resolves the original Clang archive identity and confirms toolchain-tree equivalence for the clean artifact reproduction. It does not show that E117 used the same compressed archive bytes.

**Limitations and corrections:** No second build was run. The existing clean output already has E107's four hashes, and the E117 compiler tree matches the recovered archive in all checked file and filesystem metadata. A fresh duplicate output would exceed the selected volume's 2,904,645,632 available bytes; the preserved E117 output tree occupies 4,128,797,284 bytes. One initial comparison wrapper assumed the tar members had a `clang-r416183b1/` prefix and therefore compared zero members. Inspection showed the archive stores the toolchain contents at its root. The corrected comparison covered both extracted trees and all members. An initial `hdiutil` plist pipeline also failed because the consumer needed a seekable input; the result was obtained by reading the plist into memory instead. No files were changed by either failed attempt.

**Unknown:** Whether the MLR-W09 HarmonyOS 4.3.0 source row corresponds to firmware `4.3.0.118(C301E3R1P2)`, which image Huawei's firmware packaging consumes, and whether E107's candidate can boot. These questions are not answered by recovering the compiler archive.

**Independent review:** A separate GPT-6-Luna (max) reviewer first confirmed the exact archive SHA, size, three archive candidates, and aggregate candidate bytes; it did not extract the archive or inspect member metadata. In a follow-up technical review, the same reviewer reproduced the digest, inventory, both extracted-tree comparisons, E085 source-tree comparison, and all four output size/hash matches. It flagged the stale Entry 148 next step and the count attribution corrected in this report and summaries. No candidate paths were printed, no binaries were executed, and no files were changed. No human validation has been recorded.

**Sources:** [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E107](2026-12-03-kernel-build-result.md), [E113](2026-12-03-g008-rebuild-input-preflight.md), [E116](2026-12-03-g008-container-metadata-preflight.md), and [E117](2026-12-04-g008-clean-rebuild.md).

**Next:** Keep the `.118` source mapping, Huawei packaging input, and bootability unknown. Do not run firmware packaging or send a candidate to the tablet without exact-model package evidence and reviewed inputs.
