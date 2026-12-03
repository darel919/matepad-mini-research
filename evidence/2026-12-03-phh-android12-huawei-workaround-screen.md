# E087: PHH Android 12 Huawei workaround source screen

**Capture date:** 2026-12-03

**Research question:** Do public PHH/TrebleDroid Android 12 sources document Huawei VINTF, Kirin graphics, gralloc or hardware-composer support that applies to MLR-W09?

**Scope:** Read public GitHub source files and repository trees at pinned commits. No source was built or executed. No device access or state change occurred.

**Tools:** Connected GitHub fetch tool. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**Observed:** In TrebleDroid `device_phh_treble` commit `d913d0bcd9184c1f2c04b349ba357f3d98b8fce4`, `base.mk` includes Huawei fingerprint and touchscreen Java interfaces, a Huawei NFC configuration, a Huawei charger package and a Huawei fingerprint key layout. It also applies a property-order workaround for Huawei init. The inspected `framework_manifest.xml` declares hostapd and a generic fingerprint HAL. `interfaces.xml` lists Huawei fingerprint and touchscreen Java libraries; it is not a VINTF manifest. These files contain no Huawei AI service, `IGpuCommon`, Kirin 9010B graphics, gralloc or composer declaration.

**Observed:** The same commit's `vndk-detect` checks `ro.hardware` for `kirin970`, `hi3660`, `hi6250` and `hi3670`. It separately checks the vendor fingerprint for `huawei`, `honor` or `hi3660`, then sets generic Huawei properties. Its explicit chip-name list does not include Kirin 9010 or 9010B.

**Observed:** The PHH Android 12 manifest at commit `cb604b7da7fa4b8abad2090be5aeea6ca4c36604` selects `device/phh/treble` on `android-12.0` and vendor overlay projects. It does not select a `frameworks/base` or `frameworks/native` fork. The PHH Android 12 `platform_frameworks_base` source tree at commit `4f160de9fbee09a49da246447f014a665b09554d` has generic VINTF and GPU service paths; the filename screen found no Huawei-, Kirin-, gralloc- or HWC-named path.

**Observed:** PHH Treble app commit `0c45670b31a7451530043985d8de30a71c82db13` implements `key_misc_no_hwcomposer` by sending SurfaceFlinger transaction `1008`. Its setting text calls this “Disable HW overlays” and warns of higher CPU and battery use. The Huawei settings page uses the same transaction for a graphics workaround. This toggles hardware overlays through SurfaceFlinger; it does not remove or replace the vendor composer or gralloc implementation.

**Observed:** The PHH patch collection tree at commit `dfb61bd27273f11bcb1f11de3d49de030daf374a` contains a SurfaceFlinger damage-region patch dated 2018-01-05. It accounts for Huawei compositor coordinates and enables the path for `hi3660`, `hi6250`, `hi3670` and `kirin970`. The same tree has a 2018 Kirin 960 network-filter patch and an EMUI 8 Wi-Fi Display codec patch. The listed patch files are not referenced by the inspected Android 12 repo manifest.

**Inference:** Public PHH/TrebleDroid sources show Huawei compatibility work for older devices, but this screen found no implementation specific to Kirin 9010B or Maleoon 910. The historical SurfaceFlinger patch addresses damage-region semantics. It does not provide a Kirin 9010B GPU driver, gralloc, composer or VINTF closure. The app's overlay toggle also does not establish that those vendor components work under a GSI.

**Unknown:** Whether another PHH build manifest or downstream patch set carries additional Huawei support; the final manifest and compatibility result for the signed `gsi_arm64-user` target or a PHH-specific product; and whether MLR-W09 vendor graphics components can run with any Android 12 GSI. E100's formal result covers the separate `aosp_arm64-exp` app-testing image only.

**Not tested:** Building PHH sources, applying historical patches, GSI boot, graphics workloads, VINTF checking, or device changes.

## Sources

- [TrebleDroid `device_phh_treble` commit](https://github.com/TrebleDroid/device_phh_treble/tree/d913d0bcd9184c1f2c04b349ba357f3d98b8fce4), including [`base.mk`](https://github.com/TrebleDroid/device_phh_treble/blob/d913d0bcd9184c1f2c04b349ba357f3d98b8fce4/base.mk), [`vndk-detect`](https://github.com/TrebleDroid/device_phh_treble/blob/d913d0bcd9184c1f2c04b349ba357f3d98b8fce4/vndk-detect), [`framework_manifest.xml`](https://github.com/TrebleDroid/device_phh_treble/blob/d913d0bcd9184c1f2c04b349ba357f3d98b8fce4/framework_manifest.xml) and [`interfaces.xml`](https://github.com/TrebleDroid/device_phh_treble/blob/d913d0bcd9184c1f2c04b349ba357f3d98b8fce4/interfaces.xml).
- [PHH `treble_manifest` Android 12 commit](https://github.com/phhusson/treble_manifest/blob/cb604b7da7fa4b8abad2090be5aeea6ca4c36604/manifest.xml).
- [PHH `platform_frameworks_base` Android 12 branch commit](https://github.com/phhusson/platform_frameworks_base/tree/4f160de9fbee09a49da246447f014a665b09554d).
- PHH Treble app commit [`Misc.kt`](https://github.com/phhusson/treble_app/blob/0c45670b31a7451530043985d8de30a71c82db13/app/src/main/java/me/phh/treble/app/Misc.kt), [`Huawei.kt`](https://github.com/phhusson/treble_app/blob/0c45670b31a7451530043985d8de30a71c82db13/app/src/main/java/me/phh/treble/app/Huawei.kt) and [`pref_misc.xml`](https://github.com/phhusson/treble_app/blob/0c45670b31a7451530043985d8de30a71c82db13/app/src/main/res/xml/pref_misc.xml).
- [PHH `treble_patches` tree commit](https://github.com/phhusson/treble_patches/tree/dfb61bd27273f11bcb1f11de3d49de030daf374a), including the [Huawei SurfaceFlinger damage patch](https://github.com/phhusson/treble_patches/blob/dfb61bd27273f11bcb1f11de3d49de030daf374a/patches/platform_frameworks_native/0002-device-Huawei-HWC-doesn-t-understand-0-0-0-0-fullscr.patch).

All GitHub references accessed 2026-12-03. Commit IDs pin the reviewed source state.
