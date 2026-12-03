# E054: Android 12 GSI allocator VINTF fragment

**Capture date:** 2026-12-03

**Research question:** Does the pinned Android 12 `aosp_arm64` product configuration select a module whose framework VINTF fragment supplies E005's `android.hidl.allocator/IAllocator/ashmem` requirement?

**Target context:** This screen traces `aosp_arm64` from the `android12-release` product tree, which AOSP retains for app developers. E057 separately traces the `gsi_arm64` compliance target on `android12-gsi` and confirms it selects the same allocator service module.

**Scope:** Read-only inspection of AOSP `platform/build` at commit `53d8aa9e906bf1ac5e7ca942a8965cbc48550960` and `platform/system/libhidl` at commit `7f947ef822519090512dfa0873241e30872fd85a`. Traced the `aosp_arm64` product inheritance through `generic_system`, `handheld_system`, and `media_system` to `base_system.mk`; inspected the package declaration, service module and its fragment. Reviewed AOSP's VINTF fragment build semantics. No product build, manifest assembly, compatibility check or device query was run.

**Tools:** curl 8.7.1, Gitiles `?format=TEXT`, Python 3.14.4, `base64`, `rg`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The pinned [`aosp_arm64.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/aosp_arm64.mk#33) inherits [`generic_system.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/generic_system.mk#18), which inherits [`handheld_system.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/handheld_system.mk#21). That file inherits [`media_system.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/media_system.mk#21), which inherits [`base_system.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/base_system.mk#22). `base_system.mk` lists `android.hidl.allocator@1.0-service` in `PRODUCT_PACKAGES`.

**External:** At the pinned Android 12 [`system/libhidl` service module](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/transport/allocator/1.0/default/Android.bp#24), `android.hidl.allocator@1.0-service` declares `vintf_fragments: ["android.hidl.allocator@1.0-service.xml"]`. The [fragment](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/transport/allocator/1.0/default/android.hidl.allocator%401.0-service.xml) has `type="framework"` and declares `android.hidl.allocator@1.0::IAllocator/ashmem`. AOSP's [VINTF manifest documentation](https://source.android.com/docs/core/architecture/vintf/objects), accessed 2026-12-03, says module-associated fragments are added at build time and are equivalent to entries in the main manifest.

**Observed:** The product inheritance reaches a system package list containing the allocator service. Its module declares a framework fragment with the same package, interface, instance and version required by E005.

**Observed:** The newly traced `media_system.mk` and `base_system.mk` do not directly name the three optional E005 tuples: GPUCommon, ConfigStore and Huawei AI. This check covers those makefiles only; it does not resolve package dependencies or APEX fragments.

**Inference:** The pinned GSI product inputs select a module that should contribute E005's mandatory allocator tuple to the assembled framework manifest. This adds one source-level candidate beyond E043's seven mandatory entries in the base manifest. E100 later confirms that the separate aosp_arm64-exp app-testing image passes checkvintf against the captured MLR-W09 vendor/ODM metadata; that result does not validate the signed compliance GSI. E049's bounded search did not follow this transitive product inheritance.

**Unknown:** Whether the complete signed compliance-GSI product closure retains and assembles the fragment, and whether its final manifest satisfies the full device matrix. The three optional entries absent from E043's base manifest are not declared by the makefiles screened here.

**Not tested:** Product build, final framework-manifest assembly, `checkvintf`, VTS/CTS, runtime behavior or device changes.

## Reproduction notes

The source chain was read as text from the pinned Gitiles commits: `target/product/aosp_arm64.mk`, `generic_system.mk`, `handheld_system.mk`, `media_system.mk`, `base_system.mk`, `transport/allocator/1.0/default/Android.bp` and `android.hidl.allocator@1.0-service.xml`. The source text was decoded in memory; no checkout or source copy was retained.

An expanded attempt to fetch all 96 `target/product/*.mk` files had 87 retrieval errors. Its output was discarded and contributes no finding about the other three tuples. This evidence uses only the directly retrieved inheritance and module files listed above.
