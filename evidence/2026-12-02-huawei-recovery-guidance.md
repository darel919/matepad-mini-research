# E016: Huawei recovery guidance and model limits

**Capture date:** 2026-12-02

**Research question:** Do official Huawei sources establish a supported recovery or rollback method for the global MLR-W09 on firmware `4.3.0.118(C301E3R1P2)` that could serve as a validated restoration path?

**Scope:** Searched Huawei consumer support pages using exact MLR-W09 terms and reviewed the official global MatePad Mini, system restoration and HiSuite pages. No device command, recovery mode, download, installation or state change was performed.

## Search record

Queries run on 2026-12-02:

```text
site:consumer.huawei.com "MLR-W09" recovery OR rollback OR firmware
site:consumer.huawei.com/en/support MatePad Mini MLR-W09 HiSuite recovery system update
site:consumer.huawei.com "MatePad Mini" "eRecovery" MLR-W09
site:developer.huawei.com MLR-W09 bootloader unlock recovery
site:consumer.huawei.com "MLR-W09" "HiSuite" restore
site:consumer.huawei.com "MLR-W09" "system restoration" OR rollback
site:consumer.huawei.com "MLR-W09" firmware download recovery update
site:consumer.huawei.com/en/support/tablets/matepad-mini MLR-W09 downloads software support
```

## External evidence

- Huawei's [global MatePad Mini support page](https://consumer.huawei.com/en/support/tablets/matepad-mini/), accessed 2026-12-02, lists the 8.8-inch Wi-Fi model `MLR-W09`. Its rendered FAQ/software support area showed no recovery procedure during this review.
- Huawei's general [rooted phone/tablet recovery article](https://consumer.huawei.com/en/support/content/en-us00406898/), accessed 2026-12-02, applies to tablets and smartphones. It says restoration may erase personal data and that some devices do not support HiSuite system recovery. It describes HiSuite restoration and eRecovery/eUpdate restoration. The latter downloads and installs the latest available system version. The article does not name MLR-W09 or firmware 4.3.0.118.
- Huawei's [HiSuite page](https://consumer.huawei.com/en/support/hisuite/), accessed 2026-12-02, describes Windows features for system recovery and system upgrade/rollback. It says the Mac version currently supports picture, video and file management plus data backup/restore. It lists macOS Tahoe 26.0 as the newest supported Mac version. It does not provide an MLR-W09 compatibility list.

## Assessment

**Observed:** Huawei documents generic recovery features, including eRecovery/eUpdate and HiSuite system recovery. The same documentation warns that recovery may erase data and that some devices do not support HiSuite recovery.

**Unknown:** Whether either method supports MLR-W09 / `HWMLR` on firmware `4.3.0.118(C301E3R1P2)`, which stock version each method would install, and whether either method can restore the tablet after a future bootloader or system experiment.

**Inference:** These pages establish that Huawei has generic recovery mechanisms. They do not establish a model-specific, validated restoration path for this tablet. They do not clear the project boot-authorization gate.

**Not tested:** HiSuite installation or use, firmware download, rollback, Fastboot or eRecovery entry, and any device state change.

**Next:** A restoration path needs written confirmation for MLR-W09 from Huawei or an authorized service provider, including the supported firmware target and expected data-loss behavior. Do not enter special modes or start a recovery operation based on these generic pages.
