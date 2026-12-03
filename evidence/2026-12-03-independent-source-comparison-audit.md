# E108: Independent audit of source comparisons

**Capture date:** 2026-12-03

**Goal:** G011, independently check recent platform-lineage and archive-comparator findings.

**Research question:** Do the E095 and E105 source-similarity counts reproduce from the recorded Huawei archives when compared with the guarded E106 tool?

**Scope:** Reviewed E095, E105, E106, the comparator, its synthetic tests, and both HVGR TSVs. Re-fetched the MLR-W09, MLR-AL00/AL10 and grouped Pura source archives from Huawei's public listing. Compared tar contents in place; no archive member was extracted or executed. No device was queried.

**Participants:** Initial reviewer: a separate GPT-6-luna (max) agent. Re-fetch, comparison and corrections: Codex agent (GPT-6-luna, max). The reviewer did not edit files or run tests. No human validation was recorded.

## Archive verification

All three downloads resolved to `download-c1.huawei.com` over HTTPS and returned HTTP 200. Their byte sizes and local SHA-256 values match the earlier E085, E095 and E105 records. Huawei did not publish checksums for the MLR-AL00/AL10 or Pura archives; the matching local hashes identify the same bytes as the prior captures.

| Portal row | Bytes | SHA-256 | Prior record |
|---|---:|---|---|
| `MLR-W09_ HarmonyOS4.3.0` | 612,454,394 | `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8` | E085 |
| `MLR-AL00,MLR-AL10_ HarmonyOS5.1.0` | 150,448,700 | `e37a06e1f828039356bb4dc91355c6afde6a2aa31813d230aca3a0fdbdf44c7a` | E105 |
| `HBN-AL00,HBN-AL10,HBN-AL80_HarmonyOS6.0.0` | 172,880,776 | `8d02a84cb811bc366be579bd4d7d475a20be41549708de71f27856b492dd621b` | E095 |

The independent tar scan found no unsafe member paths or duplicate normalized paths in any archive. Counts were 169,147 MLR members (154,251 regular files, 14,896 directory entries), 86,005 MLR-AL members (72,621 regular files, 13,295 directory entries, 89 symlinks), and 88,575 Pura members (74,964 regular files, 13,531 directory entries, 80 symlinks). E095's 13,530 Pura directory count is the count below the archive root.

## Reproduced comparisons

The E106 CLI reproduced the recorded archive and HVGR counts:

| Pair | Common kernel paths | Identical | Different | Common HVGR paths | Identical HVGR files | Different HVGR files |
|---|---:|---:|---:|---:|---:|---:|
| MLR-W09 / MLR-AL00/AL10 | 14,516 | 12,551 | 1,965 | 217 | 192 | 25 |
| MLR-W09 / grouped Pura | 14,293 | 9,201 | 5,092 | 208 | 51 | 157 |
| MLR-AL00/AL10 / grouped Pura | 16,014 | 11,434 | 4,580 | 215 | 51 | 164 |

The defconfig parser also reproduced the recorded comparisons:

| Pair | Common assignments | Equal | Different | Only first config | Only second config |
|---|---:|---:|---:|---:|---:|
| MLR-W09 / MLR-AL00/AL10 | 6,406 | 6,248 | 158 | 394 | 201 |
| MLR-AL00/AL10 / grouped Pura | 6,477 | 6,458 | 19 | 130 | 303 |

The four E095 category comparisons also matched: `platform_source/` had 2,091 common paths and 1,334 identical files; `drivers/` had 6,925 and 4,034; `drivers/gpu/` had 319 and 143; and `drivers/huawei_platform/` had 845 and 534. The Pura archive has 241 regular kernel paths containing `hvgr`; MLR has 222. Their 208 common paths include 51 identical files. The filename-only search found zero `maleoon`, `kirin9010` or `9010b` matches in Pura member names.

The regenerated identical-file path, size and hash sets exactly matched the 192-row MLR-to-AL TSV and the 51-row MLR-to-Pura TSV. The five named interface headers are byte-identical across all three archives. `hvgr_job_timeline_defs.h` resides under `drivers/gpu/hisi/kmd/apicmd/hvgr_v200/apicmd/` in the compared relative paths.

## Audit finding and correction

The E095 inline comparison example used `member.name.lstrip('./')`. Python's `lstrip` removes any run of the listed characters, so it can alter names beyond a single leading `./`. That example also did not reject unsafe or duplicate normalized paths. The archive recheck found no such paths, and the E106 comparator reproduced the results. E095 now directs readers to the guarded comparator instead of that example.

The reviewer found no material issue in the E106 comparator implementation or its seven synthetic test definitions. The tests were not rerun for this audit; E106 records the earlier seven-test and 12-test-suite passes. No numeric disagreement remains in the E095/E105 source comparisons.

## Confidence and remaining limits

**Observed:** The archive hashes match the earlier records, the E106 comparisons reproduce the counts, and both committed HVGR TSVs match their regenerated path/hash sets.

**Inference:** Confidence in the source-level MLR/AL/Pura overlap counts is high for these three archive byte sets. This does not establish a publisher checksum for the sibling archives.

**Unknown:** Whether the grouped source packages map to specific physical boards or fitted components, and whether any sibling source or binaries are compatible with MLR-W09 firmware 4.3.0.118.

**Status:** G011's current audit cycle is complete for E095, E101-E107 and the E106 comparator. Future major conclusions need their own review.

**Next:** Use E106 for future archive comparisons. Keep cross-device hardware and binary compatibility unknown unless direct evidence supports it.

## References

- [Huawei Open Source Release Center](https://consumer.huawei.com/en/opensource/), accessed 2026-12-03.
- [Pura 70 Pro source listing query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=Pura%2070%20Pro&fileType=openSourceSoftware&pageSize=100&curPage=1), accessed 2026-12-03.
- [MLR-AL00 source listing query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=MLR-AL00&fileType=openSourceSoftware&pageSize=100&curPage=1), accessed 2026-12-03.
- [MLR-W09 source listing query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=MLR-W09&fileType=openSourceSoftware&pageSize=10&curPage=1), accessed 2026-12-03.
- [E085 MLR archive provenance](2026-12-03-huawei-opensource-archive-comparison.md), [E095 sibling-device source screen](2026-12-03-huawei-sibling-device-source-screen.md), [E105 platform lineage](2026-12-03-huawei-platform-lineage.md) and [E106 archive comparator](2026-12-03-source-archive-comparator.md).
