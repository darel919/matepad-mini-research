# E184: Android 17 QPR2 product and system_ext FCM source paths

**Evidence date:** 2026-12-05  
**Goal:** G049, determine whether the missing FCM 4 system matrix necessarily means the complete QPR2 framework matrix set has no FCM 4 entry.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), target FCM 4.  
**Starting repository commit:** `1bc7cc4d3173d901262da24e395e4f215520bbda`

## Finding

The QPR2 `hardware/interfaces` Android 17 system set has no FCM 4 matrix. AOSP supports additional product and system_ext framework matrix files, and QPR2's libvintf loads those partitions. The standard `aosp_arm64` product chain includes a product-matrix module, but the generator emits no matrix without product-specific input; its standard system_ext image defaults include a manifest but no matrix. A custom device configuration could add an explicit FCM 4 matrix in either partition, so the complete MLR-W09 framework set remains unknown. The conditional exact-level check in E176/E183 therefore cannot be promoted to a formal FCM 4 failure from system-matrix source alone.

## Source identity and method

On 2026-12-05, Git 2.54.0 returned these QPR2 branch heads:

| Repository | Commit |
|---|---|
| `platform/build` | `db2af4273fbe327f4d082f92e42193fbbedc3d1` |
| `platform/hardware/interfaces` | `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` |
| `platform/system/libhidl` | `afeedd81b419943e757c968c15bc59fecff1a194` |

The refs were queried with `git ls-remote`. Gitiles `?format=TEXT` files were decoded in memory and hashed with `shasum -a 256`:

| Source file | Lines reviewed | SHA-256 |
|---|---:|---|
| `hardware/interfaces/compatibility_matrices/Android.bp` | 32–80, 87–137 | `f70b9dfae474513e87cb0060f216598438b5f23be2951ee3db03390f45752f4b` |
| `hardware/interfaces/compatibility_matrices/build/vintf_compatibility_matrix.go` | 145–199 | `b6f4c1d82f78262f539469591fc73fc626a19f556743f5c82b2a3913b2ce3166` |
| `build/target/product/aosp_arm64.mk` | 32–58, 64–78 | `fb7cb45d6ce140113190c8c13e36af9361a8057f40f297c687d00024d0b98f81` |
| `build/target/product/gsi_release.mk` | 1–120 | `303e872423f53fe4d921c648556e2662c3e673fe3cdcd396c58205d3bfbff725` |
| `build/target/product/aosp_product.mk` | 17–51 | `7299651a28575223fba525d59caa007bc9f932ad71d50476ab860696027f87c2` |
| `build/target/product/base_system.mk` | 419–423 | `fa85ff7075111e368db938ba290f7cfb40bee12b37e6b072c59c41b8aab757e7` |
| `build/target/product/base_system_ext.mk` | 23–34 | `c14dd94f1fff67dc9a33f55719b501d56dc2314f3f20b5291d649b6ae3e70035` |
| `build/target/product/generic/Android.bp` | 377–446 | `d6a5c7a0ac5c0fcc6a24df047d901ba005c3b93221896ab585def2a158f33e0f` |
| `build/target/product/base_product.mk` | 23–36 | `0ba47ab8232a9d76030a8b424dca99a2ce4f37da9713a51118abd6f1ae276032` |
| `build/target/product/handheld_system_ext.mk` | 17–35 | `9e548dc57becae4dddea2ef93a6a3eaa831396de205fabc35b6a063adcb284c8` |
| `build/target/product/telephony_system_ext.mk` | 18–27 | `e2cd87868b41ae4bef4fb212ab2654f687b4ba67f265866938b5a2a23b5b664f` |
| `system/libhidl/vintfdata/Android.bp` | 19–44 | `fa9e0b07f4e9588b9fc1221f95b4017ccdc07677a4f6ff3d089eb464f7d01f66` |
| `system/libvintf/constants-private.h` | 37–46 | `adacbc32086d61199ddc61bf7c40e521c9b20351c87e404f73f51114361b7ab4` |
| `system/libvintf/VintfObject.cpp` | 613–665, 1029–1053 | `3dbca2437abe52a477c108ce89d1070343e0e4e85efe0fc2cca579558ab74162` |
| `system/libvintf/CompatibilityMatrix.cpp` | 336–387 | `13f43016a7540ce886ca2b281fbadd770a41e99a3df803ac2b1894c30a1264dc` |

No AOSP build, product resolution, image, GSI, provider binary or device input was used.

## Findings

- **Observed:** QPR2 `hardware/interfaces/compatibility_matrices/Android.bp` declares the Android 17 system set as FCM 7, 8, 202404, 202504 and 202604, plus the common `device` matrix. It separately defines `product_compatibility_matrix.xml` as product-specific.
- **Observed:** The QPR2 product-matrix generator reads `DEVICE_PRODUCT_COMPATIBILITY_MATRIX_FILE`. The generic product includes the module in `PRODUCT_PACKAGES` and product image defaults, but when the variable has no source the generator marks it phony-only and emits no matrix file. The matrix contents are product-configuration input, not a matrix shipped by the QPR2 system source.
- **Observed:** QPR2 `aosp_arm64.mk` inherits the generic-system, handheld/telephony system_ext, AOSP product, generic ARM64 board and GSI release configuration. The inspected chain packages `system_compatibility_matrix.xml` in `base_system.mk` and `system_ext_manifest.xml` in `base_system_ext.mk`. `system_ext_image_defaults` includes the system_ext manifest but no system_ext FCM module. The `system/libhidl/vintfdata` modules provide system, product and system_ext manifests; they do not define framework compatibility matrices.
- **Observed:** QPR2 libvintf searches the system, system_ext and product VINTF directories for framework matrices. `checkDeprecation()` selects matrices whose parsed level exactly equals the device FCM before combining them. An explicit FCM 4 matrix in any of those partitions can satisfy the exact-level gate; an unspecified-level fragment alone cannot. In the separate combined-matrix path, unspecified-level fragments are assigned the device level. This normalization occurs after the exact-level deprecation gate and does not satisfy it by itself.
- **External:** AOSP documentation defines the FCM as the combination of system, product and system_ext matrices. Product and system_ext matrix files may carry an FCM level. It documents `DEVICE_PRODUCT_COMPATIBILITY_MATRIX_FILE` and Soong `vintf_compatibility_matrix` modules as ways for a device product to provide these files.
- **Inference:** The checked generic `aosp_arm64` source chain has no system_ext FCM module by default and emits no product matrix without a product-specific source. A custom MLR-W09 product configuration or system_ext Soong module could supply an explicit FCM 4 matrix, so the absence of FCM 4 in the standard QPR2 system set does not prove that the complete candidate matrix set lacks it.
- **Limit:** No device-specific Android 17 product configuration, complete system/system_ext/product output set, or separately licensed framework/provider output set is available. E176's `NAME_NOT_FOUND` path applies only if the complete loaded matrix set lacks the device's exact level.
- **Not tested:** Product/Soong graph resolution, `assemble_vintf`, generated matrix contents, `checkvintf`, VTS, or device behavior.

## Reproduction

Resolve the QPR2 refs:

```sh
git ls-remote https://android.googlesource.com/platform/build refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/libhidl refs/heads/android17-qpr2-release
```

Example source-hash command:

```sh
curl -fsSL 'https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/build/vintf_compatibility_matrix.go?format=TEXT' | base64 --decode | shasum -a 256
```

**Goal status:** G049 remains incomplete. The checked standard QPR2 system/product source chain does not supply FCM 4 by default, but custom system_ext/product inputs remain unknown and no formal checker result is available.  
**Evidence maturity:** Pinned AOSP source and official VINTF documentation; no generated output or formal check.  
**Independent source check:** A parallel reviewer confirmed the exact-level distinction and the generic product-matrix behavior. No human validation recorded.  
**Privacy and license:** Public AOSP source text and existing sanitized E005/E001 scope only. No GSI, provider output, raw device XML, private path or device access was used.

## Sources

- [QPR2 matrix declarations](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp#L32-L80).
- [QPR2 matrix generator](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/build/vintf_compatibility_matrix.go#L145-L199).
- [QPR2 generic ARM64 product](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/aosp_arm64.mk#L32-L78), [system matrix package](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/base_system.mk#L419-L423), and [system_ext package list](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/base_system_ext.mk#L23-L34).
- [QPR2 generic partition image defaults](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/generic/Android.bp#L377-L446) and [base product package list](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/base_product.mk#L23-L36).
- [QPR2 `system/libhidl` VINTF manifest modules](https://android.googlesource.com/platform/system/libhidl/+/afeedd81b419943e757c968c15bc59fecff1a194/vintfdata/Android.bp#L19-L44).
- [QPR2 libvintf search directories](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/constants-private.h#L37-L46), [matrix collection and exact-level gate](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L613-L665), and [combined-matrix normalization](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/CompatibilityMatrix.cpp#L336-L387).
- [AOSP compatibility-matrix documentation](https://source.android.com/docs/core/architecture/vintf/comp-matrices), accessed 2026-12-05.
- [AOSP VINTF source/build resources](https://source.android.com/docs/core/architecture/vintf/resources), accessed 2026-12-05.
- [E168 QPR2 system FCM 4 source screen](2026-12-05-g049-android17-vintf-assessment.md), [E176 conditional missing-matrix checker path](2026-12-05-g049-qpr2-checkvintf-matrix-gate.md), [E177 cross-version FCM 4 source survey](2026-12-05-g049-cross-version-fcm4-source-survey.md), and [E183 QPR2 libvintf matrix semantics](2026-12-05-g052-qpr2-libvintf-matrix-semantics.md).
