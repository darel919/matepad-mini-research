# E078: Android 12 GSI framework manifest inputs

**Capture date:** 2026-12-03

**Research question:** Beyond the base Android 12 GSI framework manifest, do the pinned gsi_arm64 product inputs declare additional system, product or system_ext manifest sources relevant to E005's device-matrix entries?

**Scope:** Read-only inspection of the pinned `gsi_arm64` product files, their mapped product makefiles, selected framework product includes, and the Android 12 `system/libhidl/vintfdata` manifest-generation rules. Source was fetched from Gitiles and decoded in memory. No image was built or downloaded, and no device query or state change was made.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** AOSP's [VINTF object documentation](https://source.android.com/docs/core/architecture/vintf/objects), accessed 2026-12-03, says the framework manifest combines system, product and `system_ext` manifests. AOSP's [VINTF resource documentation](https://source.android.com/docs/core/architecture/vintf/resources), accessed 2026-12-03, describes how the build assembles those manifest files.

**Observed:** The pinned [`gsi_arm64.mk`](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/gsi_arm64.mk) inherits `gsi_product.mk`, `gsi_system_ext.mk`, `generic_system.mk`, and the generic ARM64 board makefile. The GSI target therefore builds product and `system_ext` inputs alongside the system image.

**Observed:** The pinned Android 12 [`base_system.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/base_system.mk) selects `system_manifest.xml`. [`base_product.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/base_product.mk) selects `product_manifest.xml`, and [`base_system_ext.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/base_system_ext.mk) selects `system_ext_manifest.xml`.

**External:** At the pinned [`system/libhidl/vintfdata/Android.mk`](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/vintfdata/Android.mk), the system manifest starts with `vintfdata/manifest.xml` and can add `DEVICE_FRAMEWORK_MANIFEST_FILE`. The product manifest module is defined only when `PRODUCT_MANIFEST_FILES` is non-empty. The `system_ext` manifest starts with `system_ext_manifest.default.xml` and can add `SYSTEM_EXT_MANIFEST_FILES`. The pinned [default `system_ext` manifest](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/vintfdata/system_ext_manifest.default.xml) is an empty framework manifest.

**Observed:** The screened GSI and inherited product makefiles, the generic ARM64 `BoardConfig.mk`, and `AndroidProducts.mk` contained no assignments to `DEVICE_FRAMEWORK_MANIFEST_FILE`, `PRODUCT_MANIFEST_FILES` or `SYSTEM_EXT_MANIFEST_FILES`. The selected `gsi_product.mk` and `gsi_system_ext.mk` files list apps, policy and product data; the inspected optional framework-base audio, keyboard and font makefiles contain no VINTF or manifest references. This is a bounded source screen, not a complete Soong dependency resolution.

**Observed:** Gitiles exact-token searches found none of the three manifest input variables in the pinned `device/generic/common` repository or `platform/build/target`. In `platform/build/core`, two searches returned no matches; the only `PRODUCT_MANIFEST_FILES` hit is a [Makefile warning](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/core/Makefile#27) that recommends the variable as the supported manifest mechanism. It does not assign a value.

**Inference:** The screened default product and generic ARM64 board files do not identify extra system, product or system_ext manifest inputs. The final value of PRODUCT_MANIFEST_FILES remains unknown because the product manifest module is conditional and other build inputs were not fully resolved. E043 records seven mandatory E005 tuples in the base system manifest; E057 separately identifies the selected allocator module framework fragment as the eighth mandatory tuple. The other three entries absent from the base manifest are optional. E100 later records a compatible formal result for the separate aosp_arm64-exp app-testing image; generated compliance-GSI fragments and the final signed manifest remain unknown.

**Unknown:** Whether another selected module or overlay adds framework declarations; the complete signed compliance-GSI manifest and its public availability; runtime behavior.

**Not tested:** Product build, manifest assembly, `checkvintf`, VTS/CTS, GSI boot or device changes.

## Reproduction

The relevant product inputs were read from these pinned Gitiles commits:

| Repository | Commit | Files inspected |
|---|---|---|
| [`device/generic/common`](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/) | `aaf7eee017a557e1af46651f7237cf0746724544` | `gsi_arm64.mk`, `gsi_product.mk`, `gsi_system_ext.mk`, `AndroidProducts.mk` |
| [`platform/build`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/) | `2de240b4f5a795f8f9de14888826c5044d2b9e46` | `core_64_bit.mk`, `generic_system.mk`, `handheld_system.mk`, `media_system.mk`, `base_system.mk`, `gsi_release.mk`, `board/generic_arm64/BoardConfig.mk`, `board/generic_arm64/device.mk`, `media_product.mk`, `base_product.mk`, `media_system_ext.mk`, `base_system_ext.mk` under `target/` |
| [`platform/frameworks/base`](https://android.googlesource.com/platform/frameworks/base/+/0094beef9e19dfb673a94a6b94a125efb225214d/) | `0094beef9e19dfb673a94a6b94a125efb225214d` | `data/sounds/AllAudio.mk`, `data/keyboards/keyboards.mk`, `data/fonts/fonts.mk` |
| [`platform/system/libhidl`](https://android.googlesource.com/platform/system/libhidl/+/7f947ef822519090512dfa0873241e30872fd85a/) | `7f947ef822519090512dfa0873241e30872fd85a` | `vintfdata/Android.mk`, `vintfdata/manifest.xml`, `vintfdata/system_ext_manifest.default.xml` |

Each source was retrieved through Gitiles `?format=TEXT`, base64-decoded in memory, and searched for the three manifest input variables and direct manifest/VINTF references. All files in the table returned HTTP 200 and decoded successfully. The 16 product and board files plus three optional framework-base includes had no assignments to the three manifest input variables. Gitiles exact-token searches used `+grep/<commit>/[target/|core/]` in `platform/build` and the repository root in `device/generic/common`. The `core/` search for `PRODUCT_MANIFEST_FILES` returned only the warning at `core/Makefile:27`. The initial Python `urllib` retrieval returned `URLError`; equivalent curl requests succeeded. Several guessed Gitiles paths returned HTTP 404; the branch uses `Android.mk` for `vintfdata`, and corrected paths succeeded. An earlier broad root-level `platform/build` variable search timed out. That failed request contributes no negative finding. No fetched source files were saved in the repository.

From a shell, the variable screen for one file can be repeated without writing the retrieved source to disk:

```sh
curl -fsSL 'https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/gsi_product.mk?format=TEXT' |
  python3 -c 'import base64,sys; print(base64.b64decode(sys.stdin.buffer.read()).decode(), end="")' |
  rg -n 'DEVICE_FRAMEWORK_MANIFEST_FILE|PRODUCT_MANIFEST_FILES|SYSTEM_EXT_MANIFEST_FILES|manifest|vintf'
```

The retrieval and decode stages exited 0. `rg` returned 1 for `gsi_product.mk` because it has no matching line; `rg` return 1 is the expected no-match result. The same screen used the pinned file list above.

**Next:** Obtain the complete assembled framework manifest for the signed Android 12 `gsi_arm64-user` compliance artifact, if it becomes publicly available, before making a compliance-GSI compatibility claim.
