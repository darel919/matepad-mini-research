# E019: Huawei MLR-W09 source listing

**Capture date:** 2026-12-02

**Research question:** Does Huawei's official open-source portal list a source package for the global MLR-W09 and HarmonyOS 4.3.0 line?

**Scope:** Read-only requests to Huawei's public open-source listing. The served page HTML was inspected as text to identify its GET listing endpoint; no page script was executed. Search results were parsed in memory, and download URLs and portal record identifiers were not retained. No package was downloaded.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Huawei's `keywords=MLR-W09` query returned HTTP 200 and one source-package row:

| Portal field | Value |
|---|---|
| File name | `MLR-W09_ HarmonyOS4.3.0` |
| Description | `HUAWEI MatePad Mini,Mclaren,HarmonyOS4.3.0` |
| File version | `HarmonyOS4.3.0` |
| Listed size | 584.08 MB |
| Portal release date | 2026-05-31 07:01:08 UTC |
| Matching rows | 1 |

**Observed:** A broader `keywords=MLR` query with `pageSize=100` returned six rows: the MLR-W09 HarmonyOS 4.3.0 package, plus MLR-AL00/AL10 packages for HarmonyOS 5.1.0, 6.0.0 and 6.1.0.

**External:** The listing is on [Huawei's official Open Source Release Center](https://consumer.huawei.com/en/opensource/). The exact-model search page is [the MLR-W09 portal query](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&keywords=MLR-W09&fileType=openSourceSoftware&pageSize=10&curPage=1). The portal says to contact `mobile@huawei.com` for source requests or questions if a matching package cannot be found.

**Inference:** This is a substantially closer source lead than the platform-family-only identification in E003. It matches the MLR-W09 model and HarmonyOS 4.3.0 major line. The package title does not include firmware sub-build `.118`. The owner's extracted tree reports a generic phone software version `2026-03-18` and has no retained archive name or archive hash. The portal row is a plausible origin for that tree, but the tree-to-row match and exact correspondence to firmware `4.3.0.118(C301E3R1P2)` remain unverified.

**Unknown:** Whether the local extracted tree is byte-for-byte from this portal entry, which source revision it contains, and whether it corresponds to the tablet's September 2026 kernel build. These package-level uncertainties do not prevent static inspection of the supplied tree.

**Not tested:** Downloading or unpacking the portal package, building the source, or using it on the tablet.

## Reproduction notes

The first request without browser request headers returned HTTP 204 and no body. The following read-only GET, using headers read from the official page flow, returned the row above. Identifiers and download URLs are omitted.

```sh
curl -sS -L -G \
  -A 'Mozilla/5.0' \
  -H 'Accept: application/json, text/plain, */*' \
  -H 'X-Requested-With: XMLHttpRequest' \
  -H 'Referer: https://consumer.huawei.com/en/opensource/detail/' \
  --data-urlencode 'siteCode=worldwide' \
  --data-urlencode 'keywords=MLR-W09' \
  --data-urlencode 'fileType=openSourceSoftware' \
  --data-urlencode 'pageSize=10' \
  --data-urlencode 'curPage=1' \
  https://consumer.huawei.com/cmkt/servlet/file/list
```

Changing the keyword to `MLR` and requesting 100 rows returned six rows. The response was parsed in memory; only the allowlisted fields above were recorded.
