# E105: Huawei platform and HVGR source lineage

**Capture date:** 2026-12-03

**Goal:** G009, correlate related Huawei platforms without assuming cross-device compatibility.

**Research question:** Which kernel, configuration and HVGR source components are demonstrably shared between the MLR-W09, MLR-AL00/AL10 and Pura 70 Pro source packages?

**Scope:** Revalidated the official MLR-W09 and grouped Pura source archive hashes and fetched the Huawei-listed combined MLR-AL00/AL10 HarmonyOS 5.1.0 source archive. Compared regular files directly within the tar archives by normalized, case-sensitive relative path and SHA-256. Read configuration and Kbuild files as text. Counted device-tree and Android HAL source markers within the compared kernel/source archives. No archive members were extracted or executed, no binaries were read, and no device was queried.

**Tools:** Python 3.14.4 standard library and [`compare_archives.py`](../scripts/compare_archives.py). Collector: Codex agent (GPT-6-luna, max). A separate GPT-6-luna (max) agent reviewed the earlier E095 comparison and identified missing G009 deliverables; this report adds the MLR-AL00/AL10 archive and exact driver-path evidence. No human review was recorded.

## Platform matrix

| Target | Official source or product evidence | Kernel/config evidence | SoC evidence | Reuse scope |
|---|---|---|---|---|
| MLR-W09 | HarmonyOS 4.3.0 source row; E085 archive SHA verified | Linux 5.10.43; `merge_charlotte_defconfig` | Live identifier `Kirin9010B_csv2`; exact `.118` source revision remains unknown | Primary comparison baseline |
| MLR-AL00/AL10 | Combined HarmonyOS 5.1.0 source row, `MLR-AL00,MLR-AL10_ HarmonyOS5.1.0`; MLR-AL10 is identified as the MatePad Mini 8.8-inch model | Linux 5.10.97; `hisi_charlotte_defconfig` plus an overlay config | Unknown in the reviewed official source/product material | Strong kernel/HVGR source-lineage reference; no fitted-part or board mapping |
| Pura 70 Pro source group | Combined HarmonyOS 6.0.0 source row covers HBN-AL00, HBN-AL10 and HBN-AL80 | Linux 5.10.97; `hisi_charlotte_defconfig`, `hisi_csv2_defconfig` and `hm_charlotte_overlay_defconfig` | Huawei names Kirin 9010 for Pura 70 Pro; the source archive is grouped across three HBN models | Later HVGR lineage reference; source cannot be isolated to one HBN model |
| Pura 70 | Huawei product specifications name Kirin 9000S1 | No separate source archive compared here | Kirin 9000S1 | Published processor context only |
| MatePad Pro 13.2-inch | Huawei specifications name HarmonyOS 4.3 | No source archive compared here | Kirin T92 | Published processor context only |
| XYAO-W00 | Huawei lists a HarmonyOS 6.0.0 source row; official model page identifies MatePad Pro 11-inch 2024 | Kernel/config not compared here | Unknown in reviewed official material | Separate lead only |

The MLR-AL00/AL10 archive was downloaded from the official Huawei listing after validating that the portal-provided HTTPS URL and redirect resolved to `download-c1.huawei.com`. Its listed size was 143.48 MB; the official host returned HTTP 200 and a 150,448,700-byte content length. The downloaded gzip tar had 86,005 members, 72,621 regular files, no unsafe paths or duplicate normalized member names, and SHA-256 `e37a06e1f828039356bb4dc91355c6afde6a2aa31813d230aca3a0fdbdf44c7a`. No publisher checksum was listed, so this digest is a local artifact identifier, not a Huawei-published integrity value.

## Kernel and HVGR lineage

**Observed:** Comparing MLR-W09 and MLR-AL00/AL10 kernel subtrees yielded 14,516 common relative paths; 12,551 had identical file size and SHA-256. Their `drivers/gpu/hisi/kmd/Kbuild` files are byte-identical (SHA-256 `b217842aa66c7568e987be487305a6f9fbe6ecbf32116de7b87f049e7ee5f01e`). Both select `hvgr_v200` through `CONFIG_HVGR_V2XX` and set the default release label to B265. Their compared base defconfigs (`merge_charlotte_defconfig` and `hisi_charlotte_defconfig`) contain 6,406 common assignments, with 6,248 equal and 158 different; all 25 shared `HISI_GPU`/`HVGR_*` assignments are equal. The AL package's `hm_charlotte_overlay_defconfig` was not merged into this comparison; counts are textual assignment comparisons, not resolved Kconfig outputs.

**Observed:** The MLR-W09 and MLR-AL00/AL10 archives have 217 common paths whose names contain `hvgr`; 192 files are byte-identical and 25 differ. The exact path/size/hash list is [E105 MLR-to-AL HVGR matches](2026-12-03-hvgr-mlr-al-shared-files.tsv). This is the strongest source-level reuse lead because it combines an identical build-selection file, identical HVGR configuration values and matching implementation files across the two MLR source packages.

**Observed:** The grouped Pura source shares 9,201 identical files among 14,293 common kernel paths with MLR-W09, and 11,434 identical files among 16,014 common paths with the MLR-AL00/AL10 package. Its HVGR-named files overlap MLR-W09 at 208 paths, with 51 identical and 157 different; they overlap MLR-AL00/AL10 at 215 paths, with 51 identical and 164 different. The AL/Pura base defconfigs contain 6,477 common assignments, with 6,458 equal and 19 different; 130 assignments occur only in AL and 303 only in Pura. Of 20 common `HISI_GPU`/`HVGR_*` values, 19 are equal and one differs: Pura enables `HVGR_DATAN_JOB_TIMELINE`, while both MLR configs leave it unset. The MLR-W09/Pura exact HVGR path/size/hash list is [E095 HVGR matches](2026-12-03-hvgr-shared-files.tsv).

| Source | HVGR Kbuild SHA-256 | Source selection and default release label |
|---|---|---|
| MLR-W09 5.10.43 | `b217842aa66c7568e987be487305a6f9fbe6ecbf32116de7b87f049e7ee5f01e` | `CONFIG_HVGR_V2XX` selects `hvgr_v200`; B265 |
| MLR-AL00/AL10 5.10.97 | Same as MLR-W09 | Same v2xx/v200 selector; B265 |
| Grouped Pura 70 source 5.10.97 | `7765a0f7e21b7f803696107d9a37b296f6bda8e428f9f4a4435feec382faf1be` | `CONFIG_HVGR_VER_NUM` selects `hvgr_v$(CONFIG_HVGR_VER_NUM)`; B289 |

**Observed:** All three archives contain byte-identical source interface headers including `hvgr_ioctl.h`, `hvgr_ioctl_softjob.h`, `hvgr_softq_defs.h`, `hvgr_job_timeline_defs.h` and `hvgr_wq_defs.h`. The full relative path of `hvgr_job_timeline_defs.h` is `drivers/gpu/hisi/kmd/apicmd/hvgr_v200/apicmd/hvgr_job_timeline_defs.h`. Their names and declarations identify module selectors, soft-job commands, queue definitions and timeline structures. These are concrete reusable references for documentation and later source-to-binary ABI review; do not copy or integrate them until per-file licensing is reviewed. E108 independently checked the five headers and re-ran the source counts.

**Inference:** The exact MLR Kbuild and 25 HVGR config matches, plus 192 identical HVGR-named files, support a shared MLR graphics-kernel source lineage across the HarmonyOS 4.3 and 5.1 source packages. The grouped Pura tree preserves several common interface headers and other HVGR files but changes the version-selection mechanism and B265 label to a B289 selector. These findings do not identify the AL models' silicon or establish that the Pura hardware uses the same GPU IP.

## Device-tree and Android implementation limits

**Observed:** The MLR-W09 archive contains 760 files under `arch/arm64/boot/dts/`. The compared Linux subtrees of the MLR-AL00/AL10 and grouped Pura archives contain no `.dts`, `.dtsi` or `.dtso` files. A structural device-tree comparison was therefore unavailable.

**Observed:** The scanned MLR-AL00/AL10 and grouped Pura archives contain no `hardware/interfaces/`, `hardware/libhardware/`, `device/` or `system/` trees; no `.hal`, `.aidl` or `manifest.xml` files were found. Their Android.bp/Android.mk files do not by themselves establish Android HAL implementations. The archives provide kernel/vendor source references, not sibling Android vendor HAL libraries or a complete Android device tree.

**Unknown:** MLR-AL00/AL10 processor and fitted components; Pura source-to-model mapping within its grouped archive; board-level device-tree structures; exact MLR-W09 `.118` source correspondence; and whether any sibling proprietary userspace binaries share an ABI with MLR-W09.

**Not tested:** Building any source, extracting or copying a driver, reading vendor binaries, comparing boot artifacts, flashing, or using sibling firmware on any device.

**Assessment:** G009's platform matrix, source-similarity report, driver-lineage map and source-reference opportunities are documented. The verified reuse is limited to read-only research references for the identical MLR Kbuild/configuration and shared HVGR headers; it does not authorize binary or board reuse. Device-tree structure and Android vendor-library lineage remain unknown.

## Reproduction

The source listing query is documented in [E019](2026-12-02-huawei-mlr-w09-source-listing.md); the MLR-AL00 row was parsed to allowlisted filename/version/size fields, and its archive download URL was used only after HTTPS-host validation. E108 re-fetched the MLR-W09, MLR-AL00/AL10 and Pura archives from Huawei, matched their recorded local hashes, and reran the path and config comparisons with E106. The earlier inline comparison example in E095 used unsafe `lstrip` path normalization and has been removed; E095 now points to the guarded E106 commands. The archive files remain in private temporary storage.

Compare MLR-W09 to MLR-AL00/AL10 with:

```sh
python3 scripts/compare_archives.py \
  --archive-a "$MLR_ARCHIVE" --prefix-a Code_Opensource/kernel/ \
  --archive-b "$MLR_AL_ARCHIVE" --prefix-b kernel/kernel/linux-5.10-lts/ \
  --config-a arch/arm64/configs/merge_charlotte_defconfig \
  --config-b arch/arm64/configs/hisi_charlotte_defconfig

python3 scripts/compare_archives.py \
  --archive-a "$MLR_ARCHIVE" --prefix-a Code_Opensource/kernel/ \
  --archive-b "$MLR_AL_ARCHIVE" --prefix-b kernel/kernel/linux-5.10-lts/ \
  --contains hvgr --list-identical
```

The analogous Pura comparison substitutes `$PURA_ARCHIVE` for `$MLR_AL_ARCHIVE`. The tool streams regular file contents for SHA-256 and never extracts archive members. The path filter is case-sensitive. The TSV files contain only relative paths, sizes and hashes, not source contents.

To reproduce the direct MLR-AL00/AL10-to-Pura comparison and base-defconfig counts:

```sh
python3 scripts/compare_archives.py \
  --archive-a "$MLR_AL_ARCHIVE" --prefix-a kernel/kernel/linux-5.10-lts/ \
  --archive-b "$PURA_ARCHIVE" --prefix-b kernel/kernel/linux-5.10-lts/ \
  --config-a arch/arm64/configs/hisi_charlotte_defconfig \
  --config-b arch/arm64/configs/hisi_charlotte_defconfig

python3 scripts/compare_archives.py \
  --archive-a "$MLR_AL_ARCHIVE" --prefix-a kernel/kernel/linux-5.10-lts/ \
  --archive-b "$PURA_ARCHIVE" --prefix-b kernel/kernel/linux-5.10-lts/ \
  --contains hvgr --list-identical
```

## References

- [Huawei Open Source Release Center: MLR-AL00 query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=MLR-AL00&fileType=openSourceSoftware&pageSize=100&curPage=1), accessed 2026-12-03.
- [Huawei MLR model list](https://consumer.huawei.com/cn/support/content/zh-cn15927316/), accessed 2026-12-03.
- [Huawei MLR-AL00/AL10 support list](https://consumer.huawei.com/cn/support/content/zh-cn16048049/), accessed 2026-12-03.
- Pura/Pura Pro, MatePad Pro 13.2 and XYAO references are listed in [E095](2026-12-03-huawei-sibling-device-source-screen.md).
- [E095 original MLR-W09/Pura source screen](2026-12-03-huawei-sibling-device-source-screen.md), [E085 MLR archive provenance](2026-12-03-huawei-opensource-archive-comparison.md), [E070 live HVGR selector](2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md) and [E071 runtime renderer](2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md).
- [E108 independent source-comparison audit](2026-12-03-independent-source-comparison-audit.md), which re-runs the archive counts and validates the HVGR TSVs.
