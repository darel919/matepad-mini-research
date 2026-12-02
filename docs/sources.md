# Sources and prior art

Initial research recorded 2026-12-02. The following links were identified in the initial research and are references, not endorsements or proof of a working method. Recheck dates, contents and exact model on future use.

## Manufacturer

- [Huawei Open Source Software portal](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&productCode=Smartphones&fileType=openSourceSoftware&pageSize=10&curPage=1): owner screenshot search `MLR` showed MLR-W09 HarmonyOS 4.3.0 and Chinese MLR-AL00/AL10 HarmonyOS 5.1.0/6.0.0/6.1.0 entries. Descriptions identify Mclaren. Screenshot not republished because it contains unrelated personal desktop context.
- [Owner-supplied source download](https://download-c1.huawei.com/download/downloadCenter?downloadId=BF90D194017FC22CBE1464FF2308E0FC&version=E6586156636A45250F92609ED87F5B4F&siteCode=worldwide): retrieval failed in research environment. Archive filename, format, size, hash, contents, exact release correspondence and buildability unknown. Do not equate listing with complete kernel source. Obtain locally from official portal; inventory and hash before inspection.
- [MatePad Mini global support](https://consumer.huawei.com/en/support/tablets/matepad-mini/): manufacturer support reference for global variant.

## Android architecture references

- [Generic system images](https://source.android.com/docs/core/tests/vts/gsi): Treble and an unlockable/unlocked device are among flashing prerequisites; device-specific procedure required.
- [Device state](https://source.android.com/docs/security/features/verifiedboot/device-state) and [AVB](https://source.android.com/docs/security/features/verifiedboot/avb): standard Android verification semantics; Huawei specifics may differ.
- [Dynamic partitions](https://source.android.com/docs/core/ota/dynamic_partitions) and [VINTF](https://source.android.com/docs/core/architecture/vintf): interpret observed partition/HAL architecture.

## Community leads

- [MatePad Mini root/custom firmware question](https://www.reddit.com/r/Huawei/comments/1pcpp6o/root_andor_custom_firmware_on_the_new_matepad_mini/): December 2025 question, no verified method found in reviewed material.
- [4PDA MatePad Mini discussion](https://4pda.to/forum/index.php?showtopic=1115008): device-specific community; initial search found stock firmware and app discussions, no reproducible custom ROM.
- [microG issue #3853](https://github.com/microg/GmsCore/issues/3853): MLR-W09 reporter identifies stock firmware; not evidence of unlock impossibility.
- [MobileModels global Huawei model database](https://github.com/KHwang9883/MobileModels/blob/master/brands/huawei_global_en.md): secondary codename reference.
- [MatePad 11 Linux research](https://github.com/youzjuzi/dby-w09-linux): related-device lead, Qualcomm Snapdragon 865, not MLR-W09 or Kirin 9010B. No direct transferability established.
- [PotatoNV](https://github.com/kitsuned/PotatoNV): historical Kirin research; no demonstrated MLR-W09 support in initial search.

Initial searches across publicly indexed English, Chinese and Russian sources did not verify a working MLR-W09 custom ROM or unlock. Negative search findings are not proof of impossibility; private/unindexed communities and future work may differ. New entries should record exact query, access date, device, evidence and limitations.
