# E049: Android 12 GSI product VINTF screen

**Capture date:** 2026-12-03

**Research question:** Do the Android 12 `aosp_arm64` product configuration files directly add any of the four E005 tuples absent from E043's base framework manifest?

**Target context:** This screen covers `aosp_arm64`, which AOSP guidance retains for app developers. It is not the Android 12 compliance target `gsi_arm64`; see [E057](2026-12-03-android12-gsi-arm64-product-closure.md).

**Scope:** Read-only inspection of AOSP `platform/build` at the `android12-release` branch head, pinned to commit `53d8aa9e906bf1ac5e7ca942a8965cbc48550960`. Inspected the `aosp_arm64` product declaration, its named product fragments and the GSI VNDK list; searched product configuration files for `gpucommon`, `configstore`, `hidl.allocator` and `vendor.huawei.hardware.ai`. No build, manifest assembly or device command was run.

**Tools:** curl 8.7.1, Gitiles `?format=TEXT`, `git ls-remote`, Python 3.14.4, `base64`, `rg`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** [`aosp_arm64.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/aosp_arm64.mk#17) calls its `aosp_arm64-userdebug` system image a GSI and inherits generic system, system_ext, product and emulator-vendor product files. It also describes the product as emulator-oriented. [`generic_system.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/generic_system.mk#17) identifies itself as a generic system-image basis. [`updatable_apex.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/updatable_apex.mk#17) explicitly adds the APEX CTS shim package. In the GSI VNDK data, [`gsi/Android.bp`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/gsi/Android.bp#24) defines `*.txt` as `vndk_lib_lists`; [`gsi/31.txt`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/gsi/31.txt#62) lists ConfigStore shared libraries `android.hardware.configstore@1.0.so` and `@1.1.so`.

**Observed:** The bounded product-file search found no direct references to the four HAL package names in the checked product configuration files or the explicit APEX package line. The ConfigStore hits in `gsi/31.txt` are shared-library entries in the VNDK list, not HAL service or VINTF manifest declarations. The four tuples remain absent from E043's pinned base manifest.

**Inference:** The checked product declarations do not directly add a service declaration for any of the four absent tuples. The VNDK ConfigStore libraries do not satisfy E005's `ISurfaceFlingerConfigs/default` instance requirement. This does not establish the final assembled GSI manifest: module package dependencies, APEX fragments and generated VINTF inputs were not resolved or built.

**Unknown:** Whether module-provided or APEX VINTF fragments add any of these tuples to the final Android 12 GSI; complete `checkvintf` result; runtime compatibility or bootability.

**Not tested:** Full product dependency resolution, GSI build, `assemble_vintf`, `checkvintf`, VTS/CTS or device changes.

**Follow-up:** E054 traced the product inheritance through `media_system.mk` to `base_system.mk`, which selects the allocator service module. That module carries a framework VINTF fragment matching one of the four tuples absent from E043's base manifest. E049's bounded product-file search did not cover this transitive input; the final manifest remains unbuilt and unchecked.

## Reproduction

The product fragments inspected were `target/product/aosp_arm64.mk`, `core_64_bit.mk`, `generic.mk`, `generic_system.mk`, `generic_system_arm64.mk`, `languages_default.mk`, `updatable_apex.mk`, `handheld_system.mk`, `handheld_system_ext.mk`, `telephony_system.mk`, `telephony_system_ext.mk`, `aosp_product.mk`, `emulator_vendor.mk`, `gsi_release.mk`, `target/board/generic_arm64/device.mk`, and `target/product/gsi/Android.bp`, `Android.mk` and `31.txt`. From an AOSP Android 12 source checkout, search these files for the four E005 package names. The exact GSI entries in `31.txt` are VNDK library names; `Android.bp` identifies that filegroup as a VNDK list.

The AOSP branch head was pinned with `git ls-remote`. Gitiles `?format=TEXT` source was decoded and inspected in memory; no source copy was retained.
