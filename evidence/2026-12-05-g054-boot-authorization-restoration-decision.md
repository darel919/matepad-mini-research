# E186: MLR-W09 boot authorization and restoration decision

**Evidence date:** 2026-12-05  
**Goal:** G054, determine whether a documented, lawful, model-specific, owner-authorized, software-only route to alternative boot exists with a verified restoration strategy.  
**Decision supported:** Gate D and the physical-deployment decision for this target.  
**Target:** Huawei MatePad Mini MLR-W09 (HWMLR), HarmonyOS 4.3.0.118(C301E3R1P2).  
**Starting repository commit:** `aec7308981da057f2ea7ad15ebf5585434711dbe`.

## Decision

**Status: BLOCKED.** The reviewed public evidence does not establish an authorized MLR-W09 boot path or a model-specific, verified restoration path. Physical deployment is **NO-GO**. No device access or state-changing action was part of this review.

## Scope and method

This record consolidates [E001](2026-12-02-mlr-w09-4.3.0.118/README.md) and its [allowlisted properties](2026-12-02-mlr-w09-4.3.0.118/properties.txt), [E010](2026-12-02-gsi-unlock-prerequisite.md), [E013](2026-12-02-boot-path-search.md), [E016](2026-12-02-huawei-recovery-guidance.md), [E038](2026-12-03-huawei-model-specific-recovery-screen.md), [E059](2026-12-03-huawei-unlock-service-policy.md), [E098](2026-12-03-huawei-stock-firmware-distribution-screen.md), and [E159](2026-12-04-mlr-w09-ro-bootloader-property-screen.md), with relevant slot and certification records cited below.

On 2026-12-05, one bounded public-source search was run for each class in the table. The browser-backed search/open tool did not expose a version. The four exact search queries were:

```text
site:consumer.huawei.com "MLR-W09" (bootloader OR "eRecovery" OR "firmware restore" OR rollback)
(site:xdaforums.com OR site:forum.xda-developers.com OR site:4pda.to OR site:github.com) ("MLR-W09" OR "HWMLR") (bootloader OR unlock OR recovery OR firmware)
("MLR-W09" OR "HWMLR") (firmware OR recovery OR bootloader) (site:device.report OR site:fcc.report OR site:gov.br/anatel OR site:anatel.gov.br)
("Kirin 9010" OR "Kirin 9010B") ("bootloader unlock" OR "alternative boot" OR recovery) HarmonyOS
```

The global Huawei product-support page, the general Huawei bootloader-policy page, the general Huawei HiSuite page, and the official Huawei community thread were also opened on that date. The browser reader returned an internal error for Huawei's generic system-restoration page. Earlier reads of that page remain documented in E016, E038, and E098. The official community thread opened without exposing its comment text; E059 records the indexed official reply and that limitation.

| Source class | Result |
|---|---|
| Vendor documentation | **External:** Huawei's Italy support page says Huawei does not provide bootloader-unlock methods and discourages unauthorized methods. It is a general regional statement, not an MLR-W09 procedure. Huawei's global product page lists MLR-W09, but the reviewed page has no model-specific unlock or restoration procedure. Generic eRecovery and HiSuite guidance does not identify this model, firmware, or restorable version. E098 found no public complete `.118` firmware package or authenticity metadata. |
| Lawful community documentation | **Observed:** The bounded query did not return a documented, authorized MLR-W09 path with verified restoration. Search results included general third-party tool claims for other devices or a chipset family. They did not establish model, firmware, authorization, provenance, or recovery. No tool, binary, or procedure was opened or run. E013 also records unrelated model guides that were excluded. |
| Regulatory and certification records | **Observed:** The search returned no usable MLR-W09 boot or recovery evidence. E119 and E137 record that Anatel's public listing request returned a sign-in response and then an SSO redirect before a search. E145 records that the FCC generic search endpoint returned HTTP 403 before a model search. These access results do not show that a record is absent. No login or alternate route was attempted. |
| Same-platform prior art | **Observed:** The query did not find attributable MLR-W09 or HWMLR alternative-boot evidence. E095 documents Huawei sibling-device source listings and platform-family comparisons, but it does not establish a boot authorization or restoration route for MLR-W09. General chipset claims in search results were not treated as prior art. |

## Prerequisite matrix

| Prerequisite | Evidence and status | Evidence needed before any separately authorized experiment |
|---|---|---|
| Bootloader state and identity | **Observed:** E001 records the device as locked. E159 found `ro.bootloader` nonempty, but none of its screened values identified a bootloader family. **Unknown:** The bootloader identity, version, and accepted boot-image policy. | A public, exact-model source must identify an authorized boot path and the relevant boot chain. Do not infer U-Boot or another bootloader from unrelated sources. |
| AVB and verified boot | **Observed:** E001 records AVB 1.2 as green and locked, with verity enforcing. **Not tested:** Whether any alternative image can be accepted by the existing verified-boot chain. | A documented path must preserve the device's security requirements. This goal authorizes no AVB, verified-boot, or security-setting change. |
| OEM authorization | **Observed:** The allowlisted E001 properties record `sys.oem_unlock_allowed=0`. **External:** Huawei's current support page says it does not provide bootloader-unlock methods. E059 records an indexed Huawei Community reply saying the general unlock-code service ended in 2018; the reply was not readable in the current page view. **Unknown:** Any exact-model authorized exception. | An official source must document an authorized procedure for MLR-W09 on the target firmware. The owner must separately authorize any later state-changing experiment. |
| Stock package and authenticity | **Observed:** E098 found no public complete MLR-W09 `.118` package, checksum, or package-to-region mapping. E019 and E085 concern source code, not a firmware restore package. **Unknown:** Whether an authenticated exact-build package exists through a public route. | A complete official package must match the exact model, region, and firmware. Its provenance and integrity must be independently verified, and its restore target must be known. |
| Recovery support | **External:** Huawei's generic guidance describes recovery and update functions, while warning that support varies by device. It does not name MLR-W09 or firmware `.118`. **Unknown:** Whether this model supports those flows or what version they would install. **Not tested:** Any recovery workflow. | Public documentation must identify an MLR-W09 recovery route and its target version. A suitable reviewer must verify that the route restores the exact target and document data-loss behavior before an owner considers an experiment. |
| Partition and slot identity | **Observed:** E001 and E002 record dynamic-partition metadata and the `system` OTA property. E002 reports empty slot properties. E086 reports empty slot suffix and A/B properties; an ordinary-shell `/proc/cmdline` read was denied. **Unknown:** Classic A/B or virtual A/B layout and exact partition contents. | A permitted, model-specific source must establish the relevant partition and slot layout. Partition aliases alone do not establish contents or write targets. |
| Anti-rollback | **Unknown:** The reviewed evidence does not establish a rollback index, the boot chain's downgrade policy, or whether the stock restore target would be accepted. No downgrade or rollback test was run. | Authoritative exact-model evidence must establish rollback constraints and show that the verified restore target remains acceptable. Do not attempt a downgrade. |

## Assessment and stop rule

**Inference:** No prerequisite set currently supports a safe, authorized alternative boot. The locked state and `sys.oem_unlock_allowed=0` are direct baseline observations. Public material supplies no exact-model authorization, complete authenticated stock package, or verified restoration method. Therefore G054 is **BLOCKED**, Gate D remains **BLOCKED**, and physical deployment remains **NO-GO**.

**Not tested:** Fastboot behavior, special boot modes, bootloader commands, unlocking, image installation, recovery, firmware download, restoration, or anti-rollback behavior. No device was queried for this goal. No vendor or certification body was contacted.

**Next:** Keep work offline. Reopen G054 only if a tripwire fires: public model-specific unlock or recovery documentation appears for MLR-W09 or a same-platform HarmonyOS 4.x device; reproducible public prior art appears for a Kirin 9010-class device; an exact `.118` package with documented restoration support becomes public; or Huawei publishes a changed unlock policy. A search returning no result is limited to the sources and queries recorded here.

## Sources

- [Huawei Italy bootloader policy](https://consumer.huawei.com/it/support/content/it-it15886300/), accessed 2026-12-05.
- [Huawei global MatePad Mini support page](https://consumer.huawei.com/en/support/tablets/matepad-mini/), accessed 2026-12-05.
- [Huawei generic system-restoration guidance](https://consumer.huawei.com/en/support/content/en-us00406898/), accessed 2026-12-02 in E016 and E038; the 2026-12-05 browser open returned an internal error.
- [Huawei HiSuite page](https://consumer.huawei.com/en/support/hisuite/), accessed 2026-12-05.
- [Huawei Community bootloader-code thread](https://consumer.huawei.com/en/community/details/topicId-183915/), accessed 2026-12-05; the current browser view did not expose comment text. See E059 for the earlier indexed reply and its limit.
- [AOSP GSI requirements](https://source.android.com/docs/core/tests/vts/gsi), accessed 2026-12-02 in E010.
- [E115 exact-model Anatel record](2026-12-03-mlr-w09-radio-certification-screen.md), [E119 Anatel listing access](2026-12-04-anatel-public-record-access-screen.md), [E137 Anatel SSO redirect](2026-12-04-anatel-sso-redirect-screen.md), and [E145 FCC search access](2026-12-04-fcc-eas-endpoint-access-screen.md).
- [E002 OTA slot metadata](2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md), [E086 slot and command-line screen](2026-12-03-mlr-w09-4.3.0.118/E086-slot-property-cmdline-screen.md), and [device baseline](../docs/device-baseline.md).
- [E019 Huawei source listing](2026-12-02-huawei-mlr-w09-source-listing.md), [E085 source-archive comparison](2026-12-03-huawei-opensource-archive-comparison.md), and [E095 sibling-device source screen](2026-12-03-huawei-sibling-device-source-screen.md).

**Contributor:** Codex agent (GPT-6 Luna). **Independent review:** A second Codex agent (GPT-6 Luna) rechecked the prerequisite decision and found no route or restoration claim beyond the cited evidence. The reviewer opened Huawei's generic restore page and saw general HiSuite/eRecovery guidance, including a warning that support varies by device; the page did not identify MLR-W09 or firmware `.118`. Its successful open differs from the parent browser error recorded above. This access difference does not change the BLOCKED decision. **Human validation:** Not recorded.
