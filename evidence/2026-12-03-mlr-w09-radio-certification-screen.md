# E115: MLR-W09 public radio certification screen

**Goal ID:** G012, peripheral identities.

**Capture date:** 2026-12-03.

**Research question:** Do public exact-model radio certification records identify the MLR-W09's fitted Wi-Fi module, chipset, or driver?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2). This screen concerns public product records and does not establish the hardware revision fitted to the owner's unit.

**Previous evidence:** E031 found that bounded Wi-Fi filenames did not identify the chipset. E047's ordinary-shell WLAN `uevent` reads failed and were not retried. E077 found that pinned AOSP sources explain standard driver/firmware dump fields but not Huawei's software-build labels or the fitted chipset.

**Scope:** Read-only public web searches, page opens, and first-party metadata retrieval. The Wi-Fi Alliance JSON, its public certificate PDF, and Anatel's public data ZIP were parsed in memory and not saved to the repository or executed. No device query, private artifact access, or contact with Huawei or a service provider.

## Findings

**External — Wi-Fi Alliance primary record:** The public [Wi-Fi Alliance product API](https://prf.cert.wi-fi.org/products/view/filtered?keywords=MLR-W09&sort_by=certified&sort_order=desc) returns one unique product record, WFA139975 / MLR-W09, represented by a product object and its nested variant. It lists Huawei Device Co., Ltd., `wifiHardware=PCIe`, `wifiFirmware=null`, EMUI, and 2.4/5 GHz bands. The API does not document the meaning of `PCIe`; it is recorded only as a field value, not evidence of a fitted bus, module, or chipset.

**External — Wi-Fi Alliance certificate:** The linked [public certificate PDF](https://api.cert.wi-fi.org/api/certificate/download/public?variantId=146544) identifies MLR-W09 and lists Wi-Fi component operating system `EMUI` and Wi-Fi component firmware `GFCV150`. The parsed certificate does not name a chip or module manufacturer/part number. The JSON `wifiFirmware` value is `null` while the certificate's named firmware field is `GFCV150`; these distinct source fields are recorded without assuming how they relate.

**External — Anatel primary dataset:** The official [Anatel certified-products dataset](https://www.anatel.gov.br/dadosabertos/paineis_de_dados/certificacao_de_produtos/produtos_certificados.zip) was last modified at 2026-12-03 10:35:59 UTC. Its `Produtos_Homologados_Anatel.csv` member has 21 columns. One exact row identifies MLR-W09, homologation `006632603257`, conformity certificate `NCC 29647/26`, manufacturer Huawei Technologies Co. Ltd., category 2, and product type `Transceptor de Radiação Restrita` (restricted-radiation transceiver). The dataset has no chip, module, or driver field. Anatel's [public service page](https://www.gov.br/pt-br/servicos/homologar-produtos-de-telecomunicacoes-anatel) describes the general conformity-assessment process; the Mosaico web interface was inaccessible through the browser tool, but the first-party open-data archive was accessible directly.

**Observed:** The Wi-Fi Alliance JSON and public PDF provide a hardware field and component-firmware label, but no chip or module manufacturer/part number. The Anatel row provides homologation metadata and no radio-component field. The secondary [device.report](https://device.report/wifi/WFA139975) and [fccid.io](https://fccid.io/ANATEL/00663-26-03257) pages that surfaced these records repeat public metadata and do not add independent component evidence. The browser integration could not open the first-party product-finder/Mosaico interfaces, while separate public HTTPS requests reached the Wi-Fi Alliance API/certificate and Anatel open-data archive without authentication and with TLS verification enabled. Exact `GFCV150` searches on Huawei, Huawei Developer, and MLR-W09/MatePad Mini queries returned no primary source mapping the firmware label to a chipset, module, or driver. Exact searches for `NCC 29647/26` and MLR-W09 on the certificate issuer's public domain, and for the certificate on official Brazilian government domains, returned no indexed technical report in the search tool. This does not establish that no public copy exists.

**Inference:** The reviewed public certification material does not identify the target's fitted Wi-Fi module, chipset, or driver. `PCIe` is not treated as proof of the physical bus in the owner's tablet. The certificate's `GFCV150` firmware label is not correlated with the current stock device because E035 discarded the runtime field values.

**Unknown:** Whether the certification records map to the owner's exact hardware revision, whether `GFCV150` corresponds to the running device's firmware fields, and the target's physical Wi-Fi component and active driver.

**Not tested:** The contents of the underlying conformity report `NCC 29647/26` or non-public Anatel attachments; any relationship between certificate firmware `GFCV150` and E035's withheld runtime values; new device reads; Wi-Fi operation, scans, association, or traffic.

## Method and provenance

Browser-backed search and page-open tools plus direct public HTTPS retrieval were used on 2026-12-03. The browser tool did not expose its version. Searches included:

```text
"MLR-W09" FCC ID
"MLR-W09" Bluetooth SIG
"MLR-W09" Wi-Fi certification wireless module
"WFA139975" Wi-Fi Alliance
site:wi-fi.org "MLR-W09"
site:wi-fi.org "WFA139975"
site:gov.br/anatel "MLR-W09"
site:gov.br "006632603257"
site:anatel.gov.br "006632603257" MLR-W09
"NCC 29647/26" "MLR-W09"
"CERT SOLUTIONS BRASIL" "MLR-W09" Anatel
site:radardatelecom.com.br/certificacoes "006632603257" "MLR-W09"
"NCC 29647/26" PDF
"NCC 29647/26" certification MLR-W09
site:nccgroup.com.br "NCC 29647/26"
site:nccgroup.com.br "29647/26" Huawei
site:nccgroup.com.br "MLR-W09"
site:gov.br OR site:anatel.gov.br "NCC 29647/26"
"GFCV150" Huawei Wi-Fi
"GFCV150" chipset OR module OR driver Wi-Fi
"GFCV150" site:consumer.huawei.com OR site:huaweidevice.com OR site:source.huawei.com
"GFCV150" firmware
"GFCV150" site:github.com/Huawei OR site:github.com/Huawei-Developer OR site:developer.huawei.com
"GFCV150" "MLR-W09" OR "MatePad Mini"
site:consumer.huawei.com "MLR-W09" WLAN
site:consumer.huawei.com "MLR-W09" "Radio Equipment Directive"
site:consumer.huawei.com "MLR-W09" "Declaration of Conformity"
site:consumer.huawei.com "MLR-W09" Wi-Fi
```

The browser tool reported the Wi-Fi Alliance product-finder UI, a direct MLR-W09 finder URL, and the Anatel Mosaico path as inaccessible. Direct HTTPS retrieval of the public Wi-Fi Alliance API returned 161,834 JSON bytes with SHA-256 `d1c5dcd7ae09cf1e97bd16657ec07434fb5e8bde523331f016e988569eaeed99`. Its linked public certificate PDF returned HTTP 200; two GETs returned 80,523 bytes (SHA-256 `7024ab94b8305666b6590438109779721c70972e38486ec7f6fda47bc35595ed`) and 80,176 bytes (SHA-256 `07fc1f904d49bc0dbd0f94ae2ea40b29d6a4de17e66ac59f36ddf5478ad1d892`). Both parsed as three-page PDFs containing the same product and component-firmware fields; the reason for the byte/hash variation is unknown. The Anatel ZIP returned HTTP 200, 8,057,795 bytes with SHA-256 `56bae3ffff56c5b128c3fbaed2f11f1c0c4899e36449f2307fcb85f4c5101374`; the CSV member is 53,865,874 bytes and was parsed in memory with Python's standard library, without extracting it to disk. The Anatel archive's HTTP `Last-Modified` header was 2026-12-03 10:35:59 UTC.

**Tools:** curl 8.7.1 using SecureTransport/LibreSSL 3.3.6; Python 3.14.4 standard library (`json`, `zipfile`, `csv`, `hashlib`); Apple Swift 6.4.2 with Foundation `URLSession`, PDFKit and CryptoKit. The initial Python `urllib` request failed certificate verification because its trust store could not find the issuer; certificate checks were not disabled. The requests were retried using system curl and Swift URLSession with TLS verification enabled. The recorded curl pipelines exited 0 with `pipefail`; the Swift PDF retrieval returned HTTP 200 and the process exited 0. No downloaded data was written to the repository or executed.

Related device evidence: [E031](2026-12-03-mlr-w09-4.3.0.118/E031-wifi-filename-screen.md), [E035](2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md), [E047](2026-12-03-mlr-w09-4.3.0.118/E047-wlan-device-uevent.md), and [E077](2026-12-03-mlr-w09-4.3.0.118/E077-aosp-wifi-dump-source-screen.md).

**Privacy and risk:** No device identifiers, personal data, network data, private files, or raw device output were collected. No device state was changed.

**Independent review:** A separate GPT-6-luna (max) reviewer checked the source claims and the interpretation of `PCIe`, `GFCV150`, and Anatel's dataset. It found no primary MLR-W09 mapping from `GFCV150` to a chipset, module, or driver. The reviewer did not edit files or query the device.

**Status:** G012 remains unresolved. Do not repeat the denied WLAN `uevent` reads. Revisit only if the underlying conformity report becomes independently accessible or exact-model firmware/device-tree evidence becomes available.
