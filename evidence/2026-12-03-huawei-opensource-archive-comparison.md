# E085: Huawei source archive provenance and local-tree comparison

**Capture date:** 2026-12-03

**Research question:** Can the owner-supplied MLR-W09 source tree be tied to the official Huawei Open Source package, and does that package include stock boot, verified-boot or device-tree images?

**Scope:** Downloaded the archive linked from Huawei's public MLR-W09 HarmonyOS 4.3.0 portal row. Read the tar metadata and streamed regular-file contents for a byte comparison against the existing extracted tree. The archive was not extracted, and no contained source, script or binary was executed. The existing tree was not modified. The downloaded archive remains outside the repository.

**Tools:** Python 3.14.4 standard library (`tarfile`, `hashlib`, `pathlib`), curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** Huawei's portal lists `MLR-W09_ HarmonyOS4.3.0` with a listed size of 584.08 MB; see [E019](2026-12-02-huawei-mlr-w09-source-listing.md). The downloaded object was served from Huawei's `download-c1.huawei.com` host through the portal's public download link.

**Observed:** The download endpoint's HEAD response was HTTP/2 200, `application/octet-stream`, with `Content-Length: 612454394`. The downloaded archive was 612,454,394 bytes with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. It is a gzip-compressed tar archive with root prefix `Code_Opensource`. The archive contains 169,147 members: 154,251 regular files, 14,895 directories below the root, and no other member types. Regular files total 2,048,141,366 bytes. The inventory found no duplicate member paths or unsafe absolute/parent-traversal paths.

**Observed:** The local extracted tree contains 154,138 regular files and 14,890 directories. Of the 154,251 archive files, 154,132 compared byte-for-byte equal. The comparison found 58 size mismatches, one same-size hash mismatch, 60 archive-file/local-path type mismatches, and no absent paths. Six extra local files were `.DS_Store` files.

**Observed:** The archive has 61 case-fold collision groups (122 members): 59 file/file groups and two file/directory groups. The local path lookup aliases case-only names; for example, `libxt_MARK.c` and `libxt_mark.c` resolve to the same local file. The two file/directory conflicts are `external/autotest/METADATA` versus the `external/autotest/metadata/` subtree, and `external/kotlinc/LICENSE` versus the `external/kotlinc/license/` directory. These conflicts account for 59 source files below the missing `metadata/` directory, one `LICENSE` file, and the 59 file/file aliases that cannot be represented as separate entries. The six extra `.DS_Store` files explain why the local regular-file count is 113 lower rather than 119 lower.

**Observed:** A filename-only archive scan found zero `boot.img`, `vbmeta.img`, `UPDATE.APP`, `update_full*.zip`/`.app`, `.dtb` or `.dtbo` files.

**Inference:** The downloaded Huawei archive is a verified package-level provenance point for this research. The supplied extraction cannot be a complete byte-faithful representation of all archive paths at its current location because case-only archive paths alias and file/directory collisions are unrepresentable there. The archive is a source package, not a discovered stock firmware image bundle. Use the archive directly for targeted offline source inspection; do not re-extract it over the supplied tree.

**Unknown:** Whether the archive is exactly the portal release originally used to create the supplied tree; which archive entries were lost or overwritten during that earlier extraction; and whether the source package corresponds to firmware `4.3.0.118(C301E3R1P2)`. The filename screen does not exclude embedded firmware payloads under unrelated names.

**Not tested:** Stock firmware acquisition, boot/kernel extraction, DTB decompilation, AVB metadata, source compilation, or device changes.

## Reproduction

The public portal row and direct download endpoint are linked from [E019](2026-12-02-huawei-mlr-w09-source-listing.md) and [the source listing](../docs/sources.md). The downloaded archive was stored privately outside the repository. Its checksum was computed over the complete file with Python `hashlib.sha256`. The archive and local tree comparison streamed every regular tar member and compared the corresponding local path type, length and SHA-256; no member was written to disk. The filename scan compared basenames case-insensitively against the patterns listed under Findings.

Sanitized result: `members=169147`, `regular_files=154251`, `directories_excluding_root=14895`, `regular_bytes=2048141366`, `unsafe_paths=0`, `duplicate_paths=0`, `casefold_collision_groups=61`, `byte_identical_files=154132`, `size_mismatches=58`, `hash_mismatches=1`, `type_mismatches=60`, `local_extra_DS_Store=6`, `firmware_image_name_matches=0`.

**Next:** Keep the supplied extraction unchanged. Inspect any omitted case-colliding source directly from the archive only when it answers a specific research question; obtain a separately documented official stock firmware package before making claims about boot images, AVB or fitted device-tree hardware.
