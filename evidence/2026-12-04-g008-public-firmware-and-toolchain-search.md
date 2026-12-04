# E131: G008 public firmware and toolchain search

**Capture date:** 2026-12-04

**Goal:** G008, check whether public web material identifies the exact MLR-W09 firmware package or E107's original Clang archive.

**Research question:** Does an indexed public result connect firmware `4.3.0.118(C301E3R1P2)` to a downloadable MLR-W09 package or source revision, or identify the Clang archive by E107's recorded SHA-256?

**Scope:** Used the web search tool for exact and combined queries, then opened the Huawei MatePad Mini support page and a publicly indexed user-guide mirror. No firmware or toolchain archive was downloaded. No direct communication with Huawei or support, device query, or state-changing action was made.

**Tools:** Web search/open tool; search service version was not exposed. Capture date is 2026-12-04. No local software or repository dependency was used.

## Search queries

The queries covered the exact E107 Clang archive SHA-256 `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`, the exact model/build tuple, and likely package labels:

```text
"55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067"
"MLR-W09" "4.3.0.118"
"MLR-W09" "C301E3R1P2"
Huawei MatePad Mini MLR-W09 4.3.0.118 firmware UPDATE.APP
site:consumer.huawei.com MLR-W09 firmware HarmonyOS 4.3.0.118
"MLR-W09" "UPDATE.APP"
Huawei MLR-W09 4.3.0.118 C301E3R1P2 update firmware
C301E3R1P2 Huawei firmware download
MLR-W09 4.3.0.118 HarmonyOS firmware
MLR-W09 C301E3R1P2 4.3.0.118 firmware update package
"4.3.0.118" Huawei MLR-W09 HarmonyOS
"C301E3R1P2" Huawei MLR
site:consumer.huawei.com "MLR-W09" "4.3.0"
site:consumer.huawei.com "C301E3R1P2"
site:consumer.huawei.com "HarmonyOS 4.3_01" "MLR-W09"
```

## Findings

**Observed:** An exact search for E107's recorded Clang SHA returned no indexed results. The combined model/build/package queries did not return a package locator, package checksum, source-revision mapping, or result explicitly tying `4.3.0.118(C301E3R1P2)` to Huawei's MLR-W09 HarmonyOS 4.3.0 source archive.

**Observed:** The three exact Huawei-domain queries for MLR-W09 with version `4.3.0`, CUST/build string `C301E3R1P2`, and `HarmonyOS 4.3_01` returned no indexed results. This does not rule out pages or records that the search index does not expose.

**Observed:** The retrieved Huawei global support page has a Downloads section whose visible text lists `HUAWEI MatePad Mini 8.8-inch PaperMatte Edition 12GB+256GB WIFI(MLR-W09)`. The returned page text contains no firmware build identifier, archive URL, or checksum. This is a bounded observation about the retrieved page content; it does not establish that Huawei has no other update channel or dynamically delivered download.

**External:** A user-guide PDF mirrored on Yandex storage ends with `Model: MLR-W09` and `HarmonyOS 4.3_01`. The PDF identifies Huawei Device Co., Ltd. in its copyright line, but the mirror is not a Huawei-controlled URL. The manual label does not include `.118`, `C301E3R1P2`, a source revision, or a package digest.

**Inference:** The public material found here supports only a model-level association with a HarmonyOS 4.3 label. It does not close the firmware-to-source mapping needed to establish that E117's reproducible kernel candidate belongs to the owner's observed build. This public search did not identify E107's exact Clang archive; E149 later recovered a local SHA-256 match. E117's different pinned archive and matching output hashes establish artifact-level reproducibility only.

**Unknown:** Exact firmware package identity and digest; the mapping from the MLR-W09 HarmonyOS 4.3.0 source row to build `4.3.0.118(C301E3R1P2)`; Huawei's kernel packaging input and format; candidate bootability. E149 later resolves the local E107 archive identity.

**Limitations:** Search indexes are incomplete and can omit private, region-gated, dynamically served, or unindexed records. The mirror's association with Huawei source material was not authenticated. No binary package was downloaded or examined. This screen does not prove that the package or hash is unavailable.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the Huawei page and mirrored guide provide model-level information only and that the search result does not identify the exact `.118` package or E107 archive hash. The reviewer flagged one uncited aside about unrelated search hits; that aside was removed. No remaining actionable issue was found. No human validation was recorded.

**Sources:** [Huawei MatePad Mini Global Support](https://consumer.huawei.com/en/support/tablets/matepad-mini/) (accessed 2026-12-04); [MatePad Mini user guide mirror](https://storage.yandexcloud.net/technopark.instructions/831328/instruction/instrukciya-planshet-huawei-matepad-mini-88-wi-fi-12-256-gb-papermatte-chernyy-831328.pdf#page=130) (accessed 2026-12-04; non-Huawei host; model and OS label appear at the end of the document); [E107](2026-12-03-kernel-build-result.md); [E117](2026-12-04-g008-clean-rebuild.md); [E118](2026-12-04-g008-source-firmware-packaging-screen.md).

**Next:** E149 later recovers E107's exact Clang archive and confirms compiler-tree equivalence. The exact firmware mapping remains unknown. Treat any package or source-mapping lead as unverified until its model, region/build, provenance, and digest can be checked without executing it or changing the tablet.
