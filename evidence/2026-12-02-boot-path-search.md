# E013: Targeted public boot-path search

**Capture date:** 2026-12-02

**Research question:** Did a targeted public search find an authorized, software-only bootloader unlock or recovery procedure for the global MLR-W09 on firmware 4.3.0.118?

**Scope:** Public web search and official Huawei support pages only. No device query, special boot mode, binary download, unlock attempt or state change.

## Search record

Queries run on 2026-12-02:

```text
MLR-W09 bootloader unlock MatePad Mini Huawei Mclaren custom ROM
MLR-AL00 MLR-W09 解锁 BL 华为 MatePad Mini bootloader unlock
site:consumer.huawei.com bootloader unlock MatePad Mini MLR-W09
MatePad Mini MLR-W09 custom firmware unlock 2026
```

The search did not return a manufacturer procedure for MLR-W09 or firmware 4.3.0.118. Huawei's [global MatePad Mini support page](https://consumer.huawei.com/en/support/tablets/matepad-mini/) identifies the 8.8-inch Wi-Fi MLR-W09 and offers normal support/service information; it does not document bootloader unlocking. Huawei's [HarmonyOS device support list](https://developer.huawei.com/consumer/cn/doc/harmonyos-releases/support-device/) lists Chinese MLR-AL00/AL10 variants, not the global MLR-W09, and is not a bootloader policy page.

Search results also included a generic Huawei unlock article without exact MLR-W09 firmware evidence, and guides for other models such as BZT-W09 and MatePad 11 DBY-W09. They are not evidence for this device and were not followed. The general Huawei Italy statement recorded in [E010](2026-12-02-gsi-unlock-prerequisite.md) still does not establish an MLR-W09-specific policy.

## Assessment

**Observed:** No exact-model authorized unlock or validated recovery instructions were found in the reviewed public results.

**Inference:** E010's boot-authorization status remains blocked. This search does not prove that no region-, account- or service-specific authorized path exists.

**Not tested:** Any bootloader, fastboot, recovery, unlock, flash, wipe or restore operation.

**Next:** Resume this path only if Huawei or an authorized service provider supplies exact-model instructions and a verified restoration procedure. Until then, work stays within offline analysis and ordinary read-only ADB.
