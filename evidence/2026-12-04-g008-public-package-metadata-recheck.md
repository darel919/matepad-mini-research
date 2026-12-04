# E150: G008 public package-metadata recheck

**Capture date:** 2026-12-04

**Goal:** G008, identify whether public firmware indexes expose an exact MLR-W09 package or source mapping for `4.3.0.118(C301E3R1P2)`.

**Research question:** Did a broader public-index search find an exact MLR-W09 build/package record or a verifiable firmware-to-source association?

**Scope:** Read-only web searches for the exact build/model tuple and MLR-W09 firmware listings. One returned third-party result was opened through the web tool; it reported the page as inaccessible. No package was downloaded, no device was queried, and no direct communication occurred.

**Method:** Ran two batches of web searches with the browser-backed search tool. Its version was not exposed. The queries were:

```text
"4.3.0.118(C301E3R1P2)" MLR-W09 firmware
"C301E3R1P2" MLR-W09 package
"MLR-W09" "4.3.0.118" UPDATE.APP
"MLR-W09" "C301E3R1P2" firmware download
MLR-W09 firmware download Huawei HarmonyOS 4.3
site:firmwarefile.com "MLR-W09" Huawei
site:support.halabtech.com "MLR-W09"
site:source.huawei.com "MLR-W09" HarmonyOS 4.3.0
```

## Findings

**Observed:** The returned results did not expose an exact MLR-W09 `4.3.0.118(C301E3R1P2)` package locator, package checksum, or source-revision mapping.

The only returned firmware-database results showing `C301E3R1P2` named different products: HalabTech search-result snippets list KOB2-W09 and KOB2-W09A builds `10.1.0.310(C301E3R1P2)`. One snippet gives a 2.35 GB size and 2021-09-27 listing date. These are search-result excerpts from a third-party firmware site, not inspected package metadata and not MLR-W09 evidence. Opening the KOB2-W09 result through the web tool returned an internal access error. No download or alternate retrieval was attempted.

**Inference:** The CUST/build-code suffix `C301E3R1P2` alone does not identify an MLR-W09 package; the returned third-party result applies to other model names and a different HarmonyOS release. This screen found no new evidence for the exact MLR-W09 firmware/source mapping.

**Unknown:** The exact firmware package identity and digest, its mapping to Huawei's MLR-W09 HarmonyOS 4.3.0 source row, Huawei's packaging input, and candidate bootability remain unknown.

**Limitations:** Search-index results can omit unindexed or dynamically served pages. The third-party listing page was not accessible through the web tool, and no package file or checksum was inspected. These results do not establish that no MLR-W09 package exists.

**Not tested:** Firmware download or authentication, package contents, source matching, packaging, installation, bootability, and any device operation.

**Independent review:** A separate GPT-6-Luna (max) reviewer confirmed that the KOB2 search-result claims remain scoped to different models and a different release, that the inaccessible HalabTech page is disclosed, and that the report does not claim an MLR-W09 package is absent. It flagged an uncited retail-result sentence and a missing baseline link; the sentence was removed and the link added. No privacy or remaining scope issue was found. No human validation has been recorded.

**Sources:** [HalabTech KOB2-W09 firmware result](https://support.halabtech.com/index.php?a=downloads&b=file&id=522278) (search-result excerpt only; page open failed; accessed 2026-12-04); [E098](2026-12-03-huawei-stock-firmware-distribution-screen.md), [E131](2026-12-04-g008-public-firmware-and-toolchain-search.md), and [E149](2026-12-04-g008-original-clang-archive-recovery.md).

**Next:** Keep the exact `.118` source mapping, package identity, packaging input, and bootability unknown. Do not treat a shared CUST suffix or third-party listing as a target package; continue only with exact-model provenance and integrity metadata.
