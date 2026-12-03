# E098: Huawei stock firmware distribution screen

**Goal ID:** G002, with a recovery-path implication for G003.

**Capture date:** 2026-12-03.

**Research question:** Does Huawei's public distribution documentation expose a complete stock firmware package for MLR-W09 on `4.3.0.118(C301E3R1P2)`, or identify a model-specific restore target?

**Previous evidence:** E019 records Huawei's MLR-W09 HarmonyOS 4.3.0 source-package listing. E085 verifies the official source archive and finds no stock boot, vbmeta, UPDATE.APP, update ZIP, or standalone DTB/DTBO filenames. E038 reviews generic Huawei restoration guidance without confirming MLR-W09 support.

**Scope:** Read-only review of Huawei's global support pages and public search results. The connected tablet was not queried. No updater or restoration workflow was started on the tablet. No firmware was downloaded.

**Tools:** Browser-backed web search and page open, accessed 2026-12-03. The host did not expose a tool version. Research agent: Codex GPT-6-luna, max reasoning. A second GPT-6-luna agent independently recommended G002 and reviewed this report for unsupported claims; it found no concrete issues. No human review was recorded.

## Results

**External:** Huawei's [global MatePad Mini support page](https://consumer.huawei.com/en/support/tablets/matepad-mini/) lists the MLR-W09 product in its Downloads section. Its rendered page text provides no firmware version, complete firmware archive, checksum, or `.118` package metadata.

**External:** Huawei's [tablet update guide](https://consumer.huawei.com/en/support/content/en-us06384315/) directs users to the device's Software update screen, where an available package is downloaded and installed. The guide does not publish a standalone package or identify MLR-W09 firmware versions.

**External:** Huawei's [system restoration guide](https://consumer.huawei.com/en/support/content/en-us00406898/) says some devices do not support HiSuite system restoration. For supported devices, the restored version is specified by Huawei and cannot be selected. Its eRecovery/eUpdate flow obtains package information and downloads the latest version over Wi-Fi. The guide does not name MLR-W09, its region, or firmware `.118`.

**External:** Huawei's [global HiSuite page](https://consumer.huawei.com/en/support/hisuite/) lists Windows HiSuite 14.0.0.380 dated 2026-09-07 and Mac HiSuite 13.0.0.350 dated 2026-06-01. The page describes Windows system recovery and upgrade/rollback. It says the Mac version supports picture, video, file, and backup/restore functions. It gives no MLR-W09 firmware target or model-specific recovery support statement.

**Observed:** Official-domain searches for `MLR-W09`, `4.3.0.118`, firmware download, eRecovery, and HiSuite returned Huawei's support pages and generic update guidance. The reviewed pages did not expose an exact complete firmware archive, published checksum, or package-to-region mapping for the target build.

**Inference:** A public, model-specific acquisition and authentication path for the exact installed firmware has not been established. Huawei documents generic update and restoration mechanisms, but the reviewed sources do not show that MLR-W09 supports them or identify which build they would install. E019/E085 concern Huawei source code, not a stock firmware bundle.

**Unknown:** Whether Huawei's updater or service tooling can provide a complete MLR-W09 package, whether an official service package exists for the exact `C301E3R1P2` firmware variant, how its region maps to Huawei distribution, and which version a supported restoration would install.

**Not tested:** Device update checks, HiSuite detection, recovery entry, package download, firmware authentication, rollback, or any device state change.

## Impact

G002 remains blocked at package acquisition. G003 remains unverified because the generic recovery descriptions do not establish MLR-W09 eligibility or a restorable firmware version. The current evidence does not show that no package exists; it shows that the reviewed public documentation does not provide one.

## Method and references

Queries run on 2026-12-03:

```text
site:consumer.huawei.com "MLR-W09" "4.3.0.118"
site:consumer.huawei.com "MLR-W09" firmware download HarmonyOS
site:consumer.huawei.com "MLR-W09" eRecovery HiSuite restore
site:consumer.huawei.com/en/support "MatePad Mini" firmware package
```

The public support page and guides above were opened and read. Prior source-package provenance is recorded in [E019](2026-12-02-huawei-mlr-w09-source-listing.md) and [E085](2026-12-03-huawei-opensource-archive-comparison.md). Generic recovery limitations are also documented in [E038](2026-12-03-huawei-model-specific-recovery-screen.md).

**Privacy and risk:** No serial, account, network data, private artifact, or device output was collected. No downloaded package or executable was handled.

**Next action:** Continue public, read-only searches for Huawei-published MLR-W09 package metadata, integrity hashes, and restore-version information. If no exact-model material appears, keep G002 blocked. Do not start an updater or restoration workflow on the tablet.

**Owner direction:** Do not contact Huawei or authorized service providers, and do not recommend doing so. Keep future G002 work to public sources.

**Status:** Blocked pending publicly available exact-model firmware and integrity metadata.
