# E174: QPR2 source path for VNDK 31 linker admission

**Evidence date:** 2026-12-05  
**Goals:** G051, resolve source-level VNDK 31 namespace admission; G052, classify the seven VNDK-SP libraries in the stock Maleoon GLES dependency inventory.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`.

**Question:** For a framework whose linkerconfig sees `ro.vndk.version=31`, how are `LLNDK_LIBRARIES_VENDOR`, `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` and `VNDK_USING_CORE_VARIANT_LIBRARIES` loaded, and does the QPR2 source define a path for the seven VNDK-SP names in E123?

**Method:** Read-only Gitiles inspection of pinned Android 17 QPR2 source and text lists from the ARM64 VNDK 31 prebuilt. The source pins were recorded in E170. No GSI archive, system image, vendor binary or device state was accessed in this step.

## Findings

- **Observed:** QPR2 linkerconfig reads `ro.vndk.version` as `VENDOR_VNDK_VERSION`. For a defined vendor VNDK version, `variableloader.cc` looks for `/apex/com.android.vndk.v${version}`. If the APEX directory is unavailable, it returns without setting the versioned VNDK and LLNDK list variables.
- **Observed:** With version 31 and the APEX present, the loader reads `vndksp.libraries.31.txt`, `vndkcore.libraries.31.txt`, `vndkprivate.libraries.31.txt` and `llndk.libraries.31.txt` from that APEX's `/etc` directory. It sets `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` to the public VNDK-SP entries and `LLNDK_LIBRARIES_VENDOR` to the public LLNDK entries, subtracting the v31 private list from each. The filtering code parses newline-separated names into sets and computes a set difference.
- **Observed:** For the vendor partition, `VNDK_USING_CORE_VARIANT_LIBRARIES` is loaded separately from `/system/etc/vndkcorevariant.libraries.txt`, with the v31 private list subtracted. The QPR2 Soong source notes that VNDK snapshots do not have a versioned `vndkcorevariant.libraries.VER.txt`; membership therefore depends on the product-generated system list, which is not available here.
- **Observed:** In non-APEX linkerconfig, `sphal` links the names in `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` to `vndk`. The `vndk` namespace searches vendor VNDK extension directories and `/apex/com.android.vndk.v${VENDOR_VNDK_VERSION}/${LIB}`. In APEX-binary linkerconfig, `sphal` instead adds a `:vndksp` requirement when a vendor VNDK version is defined. `VNDK_USING_CORE_VARIANT_LIBRARIES` controls a separate `vndk` to `vndk_in_system` link.
- **Observed:** The pinned ARM64 VNDK 31 `vndksp.libraries.txt` contains all seven E123 names. None appears in the pinned `llndk.libraries.txt`, `vndkcore.libraries.31.txt` or `vndkprivate.libraries.31.txt`.
- **Observed:** The QPR2 `com.android.vndk.v31` module is declared as an `apex_vndk` with `vndk_version: "31"`. Pinned Soong source says `apex_vndk` automatically gathers libraries for the requested version, depends on the versioned VNDK library-list modules, and selects matching `vndk_prebuilt_shared` modules. This confirms a source build-graph path for packaging VNDK 31 material; no APEX was built or inspected.

| E123 dependency | VNDK-SP list | LLNDK list | VNDK-core 31 list | Private 31 list | Source-defined route |
|---|---:|---:|---:|---:|---|
| `android.hardware.graphics.common@1.0.so` | Yes | No | No | No | `sphal` → `vndk`, conditional on the v31 APEX and expected list being present |
| `libion.so` | Yes | No | No | No | Same conditional route |
| `libc++.so` | Yes | No | No | No | Same conditional route |
| `libcutils.so` | Yes | No | No | No | Same conditional route |
| `libutils.so` | Yes | No | No | No | Same conditional route |
| `libutilscallstack.so` | Yes | No | No | No | Same conditional route |
| `libz.so` | Yes | No | No | No | Same conditional route |

**Inference:** The earlier unresolved source-level admission question in E170 is answered conditionally: if a candidate product installs the QPR2 `com.android.vndk.v31` APEX with the expected versioned library lists, linkerconfig's non-APEX `sphal` path includes all seven names through `VNDK_SAMEPROCESS_LIBRARIES_VENDOR`. This is a source-policy path, not proof that a particular image installs the APEX or generates the expected linker configuration.

## Source identity and list hashes

The QPR2 source refs were resolved in E170 on 2026-12-05:

| Repository | Pinned commit |
|---|---|
| `platform/system/linkerconfig` | `9568790a80c6e3ff4d395bd34db66f0f1dd11327` |
| `platform/build/soong` | `dd2b84ae971545ef09410d658e19cc83722e4c9a` |
| `platform/packages/modules/vndk` | `0016f0d25952b6a46be30a9ff8ce7d3afa6359f4` |
| `platform/prebuilts/vndk/v31` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` |

SHA-256 values below are over the decoded Gitiles text-file contents:

| ARM64 source file | SHA-256 |
|---|---|
| `configs/llndk.libraries.txt` | `ec0041af0558baf7507aa6deb2bc0523baa7dae479d7128ef1ea96f5c5375943` |
| `configs/vndksp.libraries.txt` | `85f8267f90b67fa73561755f4cbb62d90e9fbe24b25c5bb8fb2bdbcf66fc8d1d` |
| `configs/vndkcore.libraries.31.txt` | `b6b986eb440d276ca7c12b270d3d56795e1276f8cf51a7bc6d265eb50254b0fd` |
| `configs/vndkprivate.libraries.31.txt` | `50635376391049bcbeb9a3c64c9ee61e908585419b6410dee59cc10aaf231e24` |

The QPR2 `packages/modules/vndk/apex/Android.bp` declares `com.android.vndk.v31` with `vndk_version: "31"`. E172 records that the QPR2 `aosp_arm64` product inherits `gsi_release.mk`, which requests VNDK snapshots 31–34. Those declarations and Soong's `apex_vndk` dependency rules establish source build inputs only; no product package resolution or APEX output was produced.

## Limits

- **Unknown:** Whether a concrete QPR2 product contains the v31 APEX and its expected versioned list files.
- **Unknown:** The generated linkerconfig variables, namespace file, and membership of the seven names in the product-generated `/system/etc/vndkcorevariant.libraries.txt`.
- **Unknown:** Whether Android 17 provider binaries preserve the required symbols and version definitions for the stock GLES dependencies.
- **Not tested:** VNDK APEX build or installation, product package closure, runtime linker resolution, EGL/Vulkan initialization, graphics HAL startup, device boot or any tablet operation.

The GSI terms step was not completed in the earlier artifact attempt. This evidence uses only public text source; it does not reuse or rely on any result from that image. It does not establish VINTF compatibility or graphics functionality.

**Goal status:** G051 source-level namespace-admission question answered conditionally; exact package, generated-config and provider compatibility remain open. G052's VNDK-SP route is source-supported, while Android 17 provider ABI comparison remains unassessed.

**Contributor:** GPT-6 Luna parent; independent read-only review by GPT-6 Luna xhigh. **Human validation:** Not recorded.  
**Privacy and license:** No device data, proprietary binaries, raw dumps or private paths were used. Only public AOSP source text was retrieved; no GSI or vendor binary was downloaded or redistributed.

## Reproduction

List membership was checked by fetching the four pinned ARM64 VNDK configuration files with `?format=TEXT`, base64-decoding them, hashing the decoded contents, and intersecting their lines with the seven names in the table. For example:

```sh
curl -fsSL 'https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/vndksp.libraries.txt?format=TEXT' | base64 -d | rg -n '^(android\.hardware\.graphics\.common@1\.0\.so|libion\.so|libc\+\+\.so|libcutils\.so|libutils\.so|libutilscallstack\.so|libz\.so)$'
```

The variable loader and namespace files were fetched from the pinned `system/linkerconfig` commit listed above with `?format=TEXT`, base64-decoded, and inspected at the line ranges cited below.

## Sources

- [E123: stock GLES dependency names against Android 12 VNDK lists](2026-12-04-stock-gles-vndk-name-mapping.md).
- [E170: Android 17 preservation of VNDK 31](2026-12-05-g051-vndk31-preservation.md).
- [E172: Android 17 ARM64 product and package configuration](2026-12-05-g048-arm64-product-and-apex-closure.md).
- [QPR2 `modules/environment.cc`, `GetVendorVndkVersion`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/modules/environment.cc#L31).
- [QPR2 `generator/variableloader.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/generator/variableloader.cc#L71).
- [QPR2 `generator/librarylistloader.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/generator/librarylistloader.cc#L78).
- [QPR2 `contents/namespace/sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/sphal.cc#L60).
- [QPR2 `contents/namespace/vndk.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/vndk.cc#L42).
- [QPR2 `build/soong/cc/vndk.go`](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/cc/vndk.go#L31), including the note that VNDK snapshots do not have a versioned core-variant list.
- [QPR2 `build/soong/apex/vndk.go`](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/apex/vndk.go#L30), which selects the requested VNDK snapshot libraries and list modules.
- [ARM64 v31 VNDK-SP list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/vndksp.libraries.txt).
- [ARM64 v31 LLNDK list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/llndk.libraries.txt).
- [ARM64 v31 VNDK-core list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/vndkcore.libraries.31.txt).
- [ARM64 v31 VNDK-private list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/vndkprivate.libraries.31.txt).
- [QPR2 VNDK APEX module declaration for v31](https://android.googlesource.com/platform/packages/modules/vndk/+/0016f0d25952b6a46be30a9ff8ce7d3afa6359f4/apex/Android.bp#L60).
