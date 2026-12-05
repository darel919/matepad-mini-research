# E170: Android 17 preservation of VNDK 31

**Evidence date:** 2026-12-05  
**Goal:** G051, determine the source-level requirements and gaps for keeping the MLR-W09 Android 12 VNDK 31 vendor stack under Android 17 QPR2.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E123 inventories Android 12 VNDK 31 names used by the stock GLES dependency set; E165 models Android 12 namespace admission.  
**Artifact hashes:** None; no Android 17 image or provider binary was used for this source-only report.  
**Method:** Read-only Gitiles inspection of QPR2 source revisions and the existing Android 12 evidence.

The exact commands on 2026-12-05 with Git 2.54.0 were:

```sh
git ls-remote https://android.googlesource.com/platform/build refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/build/soong refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/packages/modules/vndk refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/prebuilts/vndk/v31 refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/linkerconfig refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/libvintf refs/heads/android17-qpr2-release
```

Returned ref SHAs:

| Repository | Ref SHA |
|---|---|
| `https://android.googlesource.com/platform/build` | `db2af4273fbe327f4d082f92e42193fbbedc3d1b` |
| `https://android.googlesource.com/platform/build/soong` | `dd2b84ae971545ef09410d658e19cc83722e4c9a` |
| `https://android.googlesource.com/platform/packages/modules/vndk` | `0016f0d25952b6a46be30a9ff8ce7d3afa6359f4` |
| `https://android.googlesource.com/platform/prebuilts/vndk/v31` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` |
| `https://android.googlesource.com/platform/system/linkerconfig` | `9568790a80c6e3ff4d395bd34db66f0f1dd11327` |
| `https://android.googlesource.com/platform/system/libvintf` | `4bb656a28cd971ec7577415d5b473624f9443075` |

## Question and scope

Does the QPR2 source retain VNDK 31 provider material, and what must a product preserve for a VNDK 31 vendor to resolve its libraries? This is a static source review of pinned QPR2 repositories and the existing Android 12 evidence. No QPR2 image, device runtime, or generated QPR2 linker configuration was tested.

## Findings

- **Observed:** The QPR2 manifest includes `prebuilts/vndk/v31` at `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`. At that revision, the ARM64 configuration files list 23 LLNDK names (`llndk.libraries.txt`), 38 VNDK-SP names (`vndksp.libraries.txt`) and 99 VNDK-core names (`vndkcore.libraries.31.txt`). Counts are newline counts from those text files, not provider ABI or runtime results.
- **Observed:** The QPR2 GSI product configuration explicitly sets `PRODUCT_EXTRA_VNDK_VERSIONS := 31 32 33 34`. AOSP source contains VNDK APEX definitions for versions 31 through 34; no v35 or newer VNDK prebuilt was found in the checked manifest.
- **Observed:** QPR2 `system/linkerconfig`'s `contents/namespace/vndk.cc` builds the VNDK namespace path `/apex/com.android.vndk.v${VENDOR_VNDK_VERSION}/${LIB}`. QPR2 `libvintf` includes handling for a vendor NDK version of 31 and can reject a framework that does not provide the required version.
- **Observed:** Android 12 E123 inventories the MLR-W09 GLES dependency names against VNDK 31. Its 7 VNDK-SP-class names include `android.hardware.graphics.common@1.0`, `libion`, `libc++`, `libcutils`, `libutils`, `libutilscallstack` and `libz`; E165 models their Android 12 namespace path. These Android 12 results do not establish the QPR2 routes.
- **Observed:** QPR2 linkerconfig changes the Android 12 namespace model: the product `vndk_product` namespace and `PRODUCT_VNDK_VERSION` path are removed, and `sphal` generation changes. The Android 12 E165 model therefore cannot be carried forward without a QPR2-specific product/linker configuration analysis.
- **External:** AOSP's VNDK overview says VNDK was deprecated starting with Android 15, while the reviewed Android 17 source contains VNDK APEXes and product support for versions 31–34. The relationship between that documentation statement and the source support is unresolved; source presence alone is not proof that every VNDK 31 vendor dependency is supported.
- **External:** Android 17 release notes state that ION is no longer supported on any Android version. E123's `libion.so` dependency does not establish whether the Huawei GLES code imports or calls ION APIs.
- **Inference:** VNDK 31 retention is technically represented in the QPR2 source, but it requires explicit product configuration and verification of the exact vendor dependencies, provider ABI and linker namespace. It is not an automatic consequence of choosing an Android 17 product.
- **Unknown:** Whether Android 17's actual provider binaries preserve every required symbol/version, whether generated linker namespaces admit the MLR-W09 dependencies, whether Huawei vendor code uses ION, and whether any complete QPR2 product can boot with this vendor stack.

## Required compatibility checks

Before claiming VNDK 31 preservation, a candidate product must demonstrate all of the following from attributable inputs: select VNDK 31; package and expose the required VNDK APEX/provider set; match the vendor's ELF symbol and version requirements; admit each dependency through the generated linker namespace; and pass framework/vendor VINTF checks. Runtime loading, graphics startup, boot and hardware behavior remain separate validation gates. No such complete QPR2 check was run here.

**Goal status:** Partial, source-level. VNDK 31 sources and configuration mechanisms remain present, but exact provider, namespace, VINTF and runtime compatibility are unverified.

**Technical impact:** A QPR2 product can select older VNDK snapshots in source, but this report does not establish the final packaged or generated runtime state.  
**Evidence maturity:** Pinned source inspection; no QPR2 binary/provider or runtime validation.

**Contributor:** Claude Haiku 5.5 research sub-agent.  
**Independent review:** Initial review by Claude Haiku 5.5 xhigh found count corrections; corrected above. No re-review after edits. **Human validation:** Not recorded.  
**Privacy and license:** No device access or vendor binaries copied into the repository. Public source metadata only.

**Next actionable task:** Build or obtain an appropriately licensed QPR2 system product, then verify the VNDK 31 APEX, provider ABI and generated linker namespace against E123's stock dependency requirements.

## Sources

- [Android 17 QPR2 manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
- [QPR2 `build/soong` repository at `dd2b84ae971545ef09410d658e19cc83722e4c9a`](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/).
- [QPR2 `target/product/gsi_release.mk` at `db2af4273fbe327f4d082f92e42193fbbedc3d1b`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1b/target/product/gsi_release.mk), lines 81–86.
- [QPR2 `system/linkerconfig/contents/namespace/vndk.cc` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/vndk.cc), lines 42–74.
- [QPR2 `prebuilts/vndk/v31` at `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/).
- [QPR2 ARM64 VNDK library lists at the same revision](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/).
- [QPR2 `packages/modules/vndk` at `0016f0d25952b6a46be30a9ff8ce7d3afa6359f4`](https://android.googlesource.com/platform/packages/modules/vndk/+/0016f0d25952b6a46be30a9ff8ce7d3afa6359f4/).
- [QPR2 `system/linkerconfig` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/).
- [QPR2 `system/libvintf` at `4bb656a28cd971ec7577415d5b473624f9443075`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/).
- [Android VNDK overview](https://source.android.com/docs/core/architecture/vndk), accessed 2026-12-05.
- [Android 17 release notes](https://source.android.com/docs/whatsnew/android-17-release), accessed 2026-12-05.
- [E123: Android 12 VNDK 31 name inventory](2026-12-04-stock-gles-vndk-name-mapping.md).
- [E165: Android 12 linker namespace model](2026-12-05-g022-linker-namespace-model.md).
