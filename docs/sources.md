# Sources and prior art

Initial research recorded 2026-12-02. The following links were identified in the initial research and are references, not endorsements or proof of a working method. Recheck dates, contents and exact model on future use.

## Manufacturer

- [Huawei Open Source Software portal](https://consumer.huawei.com/en/opensource/): a read-only listing query on 2026-12-02 found one `MLR-W09_ HarmonyOS4.3.0` source row and five MLR-AL00/AL10 rows for HarmonyOS 5.1.0/6.0.0/6.1.0. See [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md). The exact correspondence between the MLR-W09 row and the owner's extracted tree is unknown.
- [Owner-supplied source download](https://download-c1.huawei.com/download/downloadCenter?downloadId=BF90D194017FC22CBE1464FF2308E0FC&version=E6586156636A45250F92609ED87F5B4F&siteCode=worldwide): initial retrieval failed in the research environment. The owner later supplied an extracted source tree reportedly downloaded from the portal; offline findings are in [E003](../evidence/2026-12-02-huawei-source-tree.md). The extracted tree is sufficient for offline inspection; an archive checksum would add optional package-level provenance. The exact firmware match is unknown.
- [MatePad Mini global support](https://consumer.huawei.com/en/support/tablets/matepad-mini/): manufacturer support reference for global variant.
- [MatePad Mini global support page review](https://consumer.huawei.com/en/support/tablets/matepad-mini/): accessed 2026-12-03; lists MLR-W09, but the reviewed page did not show model-specific restoration instructions. See [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md).
- [Huawei UK update-failure guidance](https://consumer.huawei.com/uk/support/content/en-gb00416970/): accessed 2026-12-03; generic tablet/phone guidance for eRecovery/eUpdate and HiSuite that warns support varies by device and restoration may erase data. It does not confirm MLR-W09 support; see [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md).
- [Huawei HiSuite Global](https://consumer.huawei.com/en/support/hisuite/): accessed 2026-12-03; the listed Mac client features are limited to media/file management and backup/restore, with no MLR-W09 compatibility statement. See [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md).
- [MatePad Mini global specifications](https://consumer.huawei.com/en/tablets/matepad-mini/specs/): accessed 2026-12-02. Lists the display as 8.8-inch flexible OLED, 2560 × 1600 and 343 PPI; Huawei notes market variation. Runtime comparison is in [E017](../evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md).
- [Huawei system recovery guidance](https://consumer.huawei.com/en/support/content/en-us00406898/) and [HiSuite](https://consumer.huawei.com/en/support/hisuite/): accessed 2026-12-02. These pages describe generic system restoration features and state that support varies by device; they do not confirm MLR-W09 compatibility. See [E016](../evidence/2026-12-02-huawei-recovery-guidance.md).

## Android architecture references

- [Generic system images](https://source.android.com/docs/core/tests/vts/gsi): Treble and an unlockable/unlocked device are among flashing prerequisites; device-specific procedure required.
- [Device state](https://source.android.com/docs/security/features/verifiedboot/device-state) and [AVB](https://source.android.com/docs/security/features/verifiedboot/avb): standard Android verification semantics; Huawei specifics may differ.
- [Dynamic partitions](https://source.android.com/docs/core/ota/dynamic_partitions) and [VINTF](https://source.android.com/docs/core/architecture/vintf): interpret observed partition/HAL architecture.
- [AOSP GSI requirements](https://source.android.com/docs/core/tests/vts/gsi): accessed 2026-12-02; the current guidance requires an unlock method and unlocked state, and says device-specific flashing instructions must come from the manufacturer. See [E010](../evidence/2026-12-02-gsi-unlock-prerequisite.md).
- [AOSP VINTF objects](https://source.android.com/docs/core/architecture/vintf), [matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules), and [manifest assembly](https://source.android.com/docs/core/architecture/vintf/resources): accessed 2026-12-02. The E012 screen compares pinned Android 12 GSI source manifests with the device's declared VINTF data; it is not a complete compatibility check.
- [AOSP `bootctl` source](https://android.googlesource.com/platform/system/extras/%2B/main/bootctl/bootctl.cpp): accessed 2026-12-03. Its getter commands print slot values and are distinct from setters; the exact Android 12 branch could not be opened in the browser tool. See [E042](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md).

## Manufacturer bootloader guidance

- [Huawei Italy support: no bootloader unlock methods](https://consumer.huawei.com/it/support/content/it-it15886300/): accessed 2026-12-02. This is general, localized guidance and does not identify the MLR-W09; see the scope and retrieval notes in [E010](../evidence/2026-12-02-gsi-unlock-prerequisite.md).

## Community leads

- [MatePad Mini root/custom firmware question](https://www.reddit.com/r/Huawei/comments/1pcpp6o/root_andor_custom_firmware_on_the_new_matepad_mini/): December 2025 question, no verified method found in reviewed material.
- [4PDA MatePad Mini discussion](https://4pda.to/forum/index.php?showtopic=1115008): device-specific community; initial search found stock firmware and app discussions, no reproducible custom ROM.
- [microG issue #3853](https://github.com/microg/GmsCore/issues/3853): MLR-W09 reporter identifies stock firmware; not evidence of unlock impossibility.
- [MobileModels global Huawei model database](https://github.com/KHwang9883/MobileModels/blob/master/brands/huawei_global_en.md): secondary codename reference.
- [MatePad 11 Linux research](https://github.com/youzjuzi/dby-w09-linux): related-device lead, Qualcomm Snapdragon 865, not MLR-W09 or Kirin 9010B. No direct transferability established.
- [PotatoNV](https://github.com/kitsuned/PotatoNV): historical Kirin research; no demonstrated MLR-W09 support in initial search.

Initial searches across publicly indexed English, Chinese and Russian sources did not verify a working MLR-W09 custom ROM or unlock. Negative search findings are not proof of impossibility; private/unindexed communities and future work may differ. New entries should record exact query, access date, device, evidence and limitations.
