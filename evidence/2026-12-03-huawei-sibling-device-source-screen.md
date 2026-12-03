# E095: Huawei sibling-device source and SoC screen

**Capture date:** 2026-12-03

**Research question:** Which Huawei sibling devices provide directly relevant source or SoC evidence for the MLR-W09, and what hardware overlap is established?

**Scope:** Queried Huawei's official open-source listing for `MLR-AL00`, `XYAO` and `Pura 70 Pro`, reviewed Huawei product/model support pages and specifications, and searched exact model/SoC identifiers in selected source-like files in the supplied Huawei tree. Portal results were parsed in memory to allowlisted names, versions, descriptions and sizes. The Huawei-hosted Pura 70 Pro source archive and the E085 MLR-W09 archive were compared by normalized relative path and SHA-256 without writing archive members to disk or executing them. No file from the supplied tree was modified and no device was queried.

**Tools:** curl 8.7.1, Python 3.14.4 standard library, ripgrep 15.2.0, browser-backed search, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** Huawei's support material identifies MLR-AL10 as the MatePad Mini 8.8-inch model and lists MLR-AL00/MLR-AL10 for a feature requiring HarmonyOS 5.1.0.106 or later. The official source portal returned these MLR-AL00 search rows:

| Portal title | Version | Listed size |
|---|---|---:|
| `MLR-AL00_HarmonyOS6.1.0` | HarmonyOS 6.1.0 | 229.68 MB |
| `MLR-AL00,MLR-AL10_ HarmonyOS5.1.0` | HarmonyOS 5.1.0 | 143.48 MB |
| `MLR-AL00_HarmonyOS6.0.0` | HarmonyOS 6.0.0 | 165.45 MB |

The existing MLR portal screen E019 also found HarmonyOS 5.1.0/6.0.0/6.1.0 packages and one MLR-W09 HarmonyOS 4.3.0 source row. The sibling listings do not identify an MLR-W09 `.118` source revision.

**Observed:** Huawei identifies `XYAO-W00` as MatePad Pro 11-inch 2024. Its official source listing returned one `XYAO-W00_HarmonyOS6.0.0` row (164.39 MB). The reviewed official support page did not state this model's processor.

**Observed:** Huawei's official support list identifies HBN-AL00 as Pura 70 Pro. The portal query `Pura 70 Pro` returned a grouped `HBN-AL00,HBN-AL10,HBN-AL80_HarmonyOS6.0.0` source row listed at 164.87 MB. The grouped source row is not isolated to one regional model.

**Observed:** The Huawei-hosted grouped source archive is gzip-compressed tar, 172,880,776 bytes, SHA-256 `8d02a84cb811bc366be579bd4d7d475a20be41549708de71f27856b492dd621b`. Its inventory has 74,964 regular files, 13,530 directories and 80 symbolic links. The archive contains a Linux source subtree under `kernel/kernel/linux-5.10-lts/`, with `hisi_charlotte_defconfig`, `hisi_csv2_defconfig` and `hm_charlotte_overlay_defconfig`. The subtree Makefile reports Linux 5.10.97. E085's MLR-W09 archive reports Linux 5.10.43 and contains `merge_charlotte_defconfig`.

**Observed:** Comparing regular files at Pura prefix `kernel/kernel/linux-5.10-lts/` and MLR prefix `Code_Opensource/kernel/` after removing those prefixes produced 14,293 unique common relative paths. SHA-256 matched for 9,201 paths and differed for 5,092. Of 2,091 common `platform_source/` paths, 1,334 matched; of 6,925 common `drivers/` paths, 4,034 matched; of 319 common `drivers/gpu/` paths, 143 matched; and of 845 common `drivers/huawei_platform/` paths, 534 matched. These categories overlap. The path `arch/arm64/configs/` has different config filenames between the packages, so no same-path defconfig match was found.

**Observed:** The Pura archive has 241 regular kernel-subtree member names containing `hvgr`; the MLR archive has 222. Of 208 common HVGR-named relative paths, 51 files have identical SHA-256 and 157 differ. The Pura archive's member names include no `maleoon`, `kirin9010` or `9010b` strings; this is a filename-only result.

**Observed:** Huawei's Pura 70 Pro specification names Kirin 9010; the base Pura 70 page names Kirin 9000S1. Huawei's MatePad Pro 13.2-inch specification names Kirin T92 and HarmonyOS 4.3. The connected MLR-W09's observed identifier is Kirin9010B / `Kirin9010B_csv2` (E001).

**Observed:** The exact-token search returned no matches for MLR-W09, MLR-AL00, MLR-AL10, Kirin9010, Kirin9010B (including `_csv2`), Kirin T92, Kirin 9000S1 or XYAO-W00 in the searched source-like file types. This is a bounded text search, not an inventory of every possible encoding or generated artifact.

**Inference:** MLR-AL00/AL10 are the closest named product-family leads, but their listed source packages are HarmonyOS 5.1 or later. That does not establish board, silicon, kernel or binary compatibility with the HarmonyOS 4.3 MLR-W09.

**Inference:** The Pura package's shared `charlotte`/`csv2` configuration names and thousands of identical `platform_source` and driver files show substantial kernel-source overlap with the official MLR-W09 package. The two source snapshots differ in reported Linux patch level, selected defconfig name and thousands of common-path file contents. This supports a shared software platform lineage; it does not establish that the packages target the same board or fitted components.

**Inference:** The matching HVGR-named source paths are a concrete GPU-driver code overlap with the target candidate source. The differing file hashes and the absence of a model-to-config mapping prevent attributing those files to a particular physical GPU or declaring the products graphics-compatible.

**Inference:** Pura 70 Pro is an adjacent Kirin-family comparison, not a verified MLR-W09 hardware match: Huawei uses the distinct Kirin 9010 and Kirin 9010B labels. The published names and source overlap do not establish shared GPU IP, vendor graphics libraries, board components or driver compatibility. The base Pura 70 and MatePad Pro 13.2 are named with different processors.

**Unknown:** The XYAO-W00 processor; physical hardware sharing between the MLR variants; whether Pura 70 Pro shares any relevant GPU or peripheral implementation with MLR-W09; and whether sibling source packages contain reusable Android 12 drivers.

**Not tested:** Extracting or building the sibling source package, matching sibling firmware binaries, comparing board-level components, or using sibling firmware on any device.

## References

- [Huawei open-source portal: MLR-AL00 query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=MLR-AL00&fileType=openSourceSoftware&pageSize=100&curPage=1), accessed 2026-12-03.
- [Huawei open-source portal: XYAO query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=XYAO&fileType=openSourceSoftware&pageSize=100&curPage=1), accessed 2026-12-03.
- [Huawei model list](https://consumer.huawei.com/cn/support/content/zh-cn15927316/), accessed 2026-12-03; names MatePad Mini 8.8-inch / MLR-AL10, and MatePad Pro 11-inch / XYAO-W00.
- [Huawei MLR-AL00/AL10 support list](https://consumer.huawei.com/cn/support/content/zh-cn16048049/), accessed 2026-12-03; lists HarmonyOS 5.1.0.106 or later for the cited feature.
- [Huawei Pura 70 Pro support list](https://consumer.huawei.com/cn/support/content/zh-cn16048049/), accessed 2026-12-03; identifies HBN-AL00 as Pura 70 Pro.
- [Huawei Pura 70 Pro specifications](https://consumer.huawei.com/sa-en/phones/pura70-pro/specs/), accessed 2026-12-03.
- [Huawei Pura 70 specifications](https://consumer.huawei.com/sa-en/phones/pura70/specs/), accessed 2026-12-03.
- [Huawei MatePad Pro 13.2-inch specifications](https://consumer.huawei.com/uk/tablets/matepad-pro-13-2/specs/), accessed 2026-12-03.

## Reproduction

The portal was queried with the same GET endpoint and request headers documented in [E019](2026-12-02-huawei-mlr-w09-source-listing.md), using `keywords=MLR-AL00`, `XYAO` and `Pura 70 Pro`, `pageSize=100`, and `curPage=1`. The curl requests exited successfully. A Python standard-library JSON parser printed only `fileName`, `fileIntroduce`, `fileVersion`, `fileSize` and `releaseDate`; portal record IDs and download URLs were excluded. The parsed row counts were 3, 1 and 1, respectively. For the Pura row, the parser passed the portal-provided HTTPS URL to curl only after checking its host ended in `.huawei.com`; HEAD returned HTTP 200 and a content length of 172,880,776 bytes. The subsequent download size matched that value.

The private archive's SHA-256 was computed with `shasum -a 256`; `file` identified gzip-compressed data. Python 3.14.4 `tarfile` streamed the archive to count regular files, directories and links and to inspect the three named defconfigs and kernel Makefile version fields. The source comparison normalized the prefixes shown under Observed and hashed regular-file contents with SHA-256. Duplicate normalized paths and unsafe relative paths were zero; symlinks were excluded. The comparison retained only counts and hashes, not source contents. This is the comparison logic, with archive paths supplied by the operator:

```sh
PURA_ARCHIVE=/path/to/pura-source.archive
MLR_ARCHIVE=/path/to/mlr-w09-source.archive
python3 - "$PURA_ARCHIVE" "$MLR_ARCHIVE" <<'PY'
import hashlib, posixpath, sys, tarfile

def scan(path, prefix):
    files = {}
    with tarfile.open(path, 'r:*') as archive:
        for member in archive:
            name = posixpath.normpath(member.name.lstrip('./'))
            if not member.isfile() or not name.startswith(prefix):
                continue
            relative = name[len(prefix):]
            stream = archive.extractfile(member)
            digest = hashlib.sha256()
            while block := stream.read(1024 * 1024):
                digest.update(block)
            files[relative] = (member.size, digest.digest())
    return files

pura = scan(sys.argv[1], 'kernel/kernel/linux-5.10-lts/')
mlr = scan(sys.argv[2], 'Code_Opensource/kernel/')
common = set(pura) & set(mlr)
print('common', len(common), 'identical', sum(pura[p] == mlr[p] for p in common))
for prefix in ('platform_source/', 'drivers/', 'drivers/gpu/', 'drivers/huawei_platform/'):
    selected = [p for p in common if p.startswith(prefix)]
    equal = sum(pura[p] == mlr[p] for p in selected)
    print(prefix, len(selected), equal)
PY
```

The supplied source-tree search was:

```sh
SOURCE_TREE=/path/to/supplied-huawei-source-tree
rg -i -o --no-filename \
  --glob '*.{dts,dtsi,c,h,cpp,S,config,txt,md,xml,make,mk,sh,java,go}' \
  '\b(MLR-AL00|MLR-AL10|MLR-W09|Kirin9010B(_csv2)?|Kirin[ _-]?9010B|Kirin9010|Kirin[ _-]?9010|Kirin[ _-]?T92|Kirin[ _-]?9000S1|XYAO-W00)\b' \
  "$SOURCE_TREE" | sort | uniq -c
```

It printed no tokens. The search root is represented by a placeholder to avoid recording the owner's local path.

**Privacy:** No owner-specific local path, portal record identifier, download URL, device serial or user data is retained in this evidence.
