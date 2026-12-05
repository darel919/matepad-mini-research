# E172: Android 17 ARM64 product and package configuration

**Evidence date:** 2026-12-05  
**Goals:** G048, identify the QPR2 ARM64 system products and source-declared package configuration; G051, clarify how the GSI product requests legacy VNDK support.  
**Target:** Android 17 QPR2, SDK 37.2; MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E166 identifies the QPR2 manifest; E167 identifies `aosp_arm64`; E170 records the QPR2 VNDK snapshot configuration.  
**Method:** Read-only inspection of pinned Gitiles product and release configuration files. The files were retrieved as base64 `?format=TEXT` responses, decoded in memory and SHA-256 hashed. No product build or binary download occurred.

The source refs were checked on 2026-12-05:

```sh
git ls-remote https://android.googlesource.com/platform/build refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/build/release refs/heads/android17-qpr2-release
```

The returned commits were `db2af4273fbe327f4d082f92e42193fbbedc3d1` for `platform/build` and `1dd4bb079b8d31788dded6bb16758b868944e225` for `platform/build/release`.

| Source file | SHA-256 |
|---|---|
| `target/product/AndroidProducts.mk` | `17b2151bca859d1c03d7169fc0c191bc63159f62d49a65ec97b56a3b188d3a78` |
| `target/product/aosp_arm64.mk` | `fb7cb45d6ce140113190c8c13e36af9361a8057f40f297c687d00024d0b98f81` |
| `target/product/generic_system_arm64.mk` | `1997f70ceb7c376dc5930700f4000f87d9dac1c64ee5209457cb913e4b2c1bfb` |
| `target/product/gsi_release.mk` | `303e872423f53fe4d921c648556e2662c3e673fe3cdcd396c58205d3bfbff725` |
| `target/product/base_system.mk` | `fa85ff7075111e368db938ba290f7cfb40bee12b37e6b072c59c41b8aab757e7` |
| `target/product/updatable_apex.mk` | `673ffa16669f747f387c7cef119d95e7adbe461e16ab6d78363262104f146b83` |
| `release_configs/cp4a.textproto` | `1a23a8b4f0ccd9d32ca2ae6cf9c5c8320b33395426fa3cff01aa3ea7f4402ec1` |

## Findings

- **Observed:** QPR2 `AndroidProducts.mk` exposes both `aosp_arm64.mk` and `generic_system_arm64.mk` as ARM64 products.
- **Observed:** `aosp_arm64.mk` describes its `userdebug` system image as a GSI for 64-bit ARM userspace and binder, system-as-root, VNDK enforcement and property overrides. It inherits generic system, handheld and telephony `system_ext`, the AOSP product, and a generic ARM64 device configuration. Its source comment says the product is emulator-oriented and may not be appropriate to inherit unchanged for an on-device product.
- **Observed:** `aosp_arm64.mk` also inherits `gsi_release.mk`. That file enables dynamic partitions, requests VNDK snapshots 31–34, and disables vendor, super, userdata, cache, debug boot, vendor boot and system_dlkm image builds. It exports a boot image to `dist` and enables the pvmfw image for ARM64. These are source build flags, not a record of built outputs.
- **Observed:** `generic_system_arm64.mk` is narrower. It requests a system image and disables system_ext, product, vendor, odm, ramdisk, userdata and related images. It sets shipping API level 29 and `PRODUCT_RESTRICT_VENDOR_FILES := all`. It does not inherit `gsi_release.mk`, so it does not by itself request the GSI legacy VNDK snapshots.
- **Observed:** The generic `base_system.mk` package list declares APEX module names including `com.android.adbd`, `com.android.conscrypt`, `com.android.i18n`, `com.android.media`, `com.android.media.swcodec`, `com.android.permission`, `com.android.resolv`, `com.android.tethering`, `com.android.virt` and `com.android.wifi`, among others. The file also selects NFC, profiling, WebView and other packages through `RELEASE_PACKAGE_*` conditions. `updatable_apex.mk` adds `com.android.apex.cts.shim.v1_prebuilt` and sets `ro.apex.updatable=true`.
- **Observed:** QPR2 `cp4a.textproto` directly inherits `mainline_2026_09` and `cp3a`. This pins the release-config relationship; it does not resolve a final product package list.
- **Inference:** `aosp_arm64` is the closer source starting point for a generic ARM64 GSI framework and legacy-vendor research. `generic_system_arm64` is a system-only product. Neither configuration establishes a device-specific MLR-W09 image or installable package.
- **Unknown:** The resolved APEX package closure, actual partition-image filenames and sizes, and exact installed VNDK APEX contents. These require product configuration/build outputs, which were not generated.
- **Not tested:** `repo sync`, Soong/Make product resolution, a system image build, image inspection, or device boot.

## Build status and impact

The source product path is identified, but no output image was built. **Build blocker:** due to the host environment, unable to run a full Android 17 QPR2 product build.

This narrows G048's candidate product choice and confirms that the GSI product intentionally omits vendor and super images. It does not establish a complete MLR-W09 build, final APEX contents, signing identity or bootability. E170's VNDK source findings describe available configuration and snapshots, not runtime provider compatibility.

**Evidence maturity:** Pinned source inspection with file hashes; no build or binary validation.  
**Contributor:** GPT-6 Luna, continuing the Wave 1 parent research.  
**Independent review:** Not performed for this follow-up.  
**Privacy and license:** Public AOSP source only. No host hardware details, device access, GSI image or proprietary binary was used.

**Next actionable task:** On an appropriate build environment, freeze the synced manifest with `repo manifest -r`, resolve the selected product's package graph, build its framework outputs and hash those outputs.

## Sources

- [QPR2 `AndroidProducts.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/AndroidProducts.mk), especially lines 47–63.
- [QPR2 `aosp_arm64.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/aosp_arm64.mk), especially lines 17–27 and 30–73.
- [QPR2 `generic_system_arm64.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/generic_system_arm64.mk), especially lines 17–44.
- [QPR2 `gsi_release.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/gsi_release.mk), especially lines 29–48, 81–102 and 114–119.
- [QPR2 `base_system.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/base_system.mk), especially lines 24–92 and 357–416.
- [QPR2 `updatable_apex.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/updatable_apex.mk), lines 17–20.
- [QPR2 `cp4a.textproto`](https://android.googlesource.com/platform/build/release/+/1dd4bb079b8d31788dded6bb16758b868944e225/release_configs/cp4a.textproto), accessed 2026-12-05.
- [E167: Android 17 QPR2 source and build feasibility](2026-12-05-g048-android17-source-build-feasibility.md).
- [E170: Android 17 preservation of VNDK 31](2026-12-05-g051-vndk31-preservation.md).
