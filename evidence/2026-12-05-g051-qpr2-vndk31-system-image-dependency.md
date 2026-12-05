# E182: QPR2 `aosp_arm64` VNDK 31 system-image dependency

**Evidence date:** 2026-12-05
**Goals:** G048, identify the source-declared ARM64 system image dependency path; G051, determine whether that path names the VNDK 31 APEX.
**Target:** Android 17 QPR2, SDK 37.2; Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.
**Starting repository commit:** `1bc7cc4d3173d901262da24e395e4f215520bbda`.

**Question:** Does the pinned QPR2 `aosp_arm64` source select a Soong system image whose dependencies include `com.android.vndk.v31`?

**Method:** Read-only Gitiles text inspection, with source refs checked by `git ls-remote`. Decoded text contents were SHA-256 hashed. No GSI, image, provider output, binary, device state or build output was accessed.

## Source identity

The following refs were verified on 2026-12-05:

| Repository/ref | Commit |
|---|---|
| `platform/build`, `android17-qpr2-release` | `db2af4273fbe327f4d082f92e42193fbbedc3d1b` |
| `platform/build/soong`, `android17-qpr2-release` | `dd2b84ae971545ef09410d658e19cc83722e4c9a` |
| `platform/packages/modules/vndk`, `android17-qpr2-release` | `0016f0d25952b6a46be30a9ff8ce7d3afa6359f4` |

| Decoded source file | SHA-256 |
|---|---|
| `platform/build/target/product/aosp_arm64.mk` | `fb7cb45d6ce140113190c8c13e36af9361a8057f40f297c687d00024d0b98f81` |
| `platform/build/target/product/gsi_release.mk` | `303e872423f53fe4d921c648556e2662c3e673fe3cdcd396c58205d3bfbff725` |
| `platform/build/target/product/gsi/Android.bp` | `4ce94c2604a1303a41f0ffdf5ac377cc4b997a6faecfee8185392f1727276643` |
| `platform/build/core/soong_config.mk` | `f50a16b965fc38ef937650db57a3d4fe7fcc1c618e402b9ffdb77056c9d5889d` |
| `platform/build/soong/filesystem/filesystem.go` | `6f5c639c06e5e02111098bcc38b7e1b424d6bc3d5b06d9553adc1b5f5401920d` |
| `platform/build/soong/filesystem/system_image.go` | `0af50b5d78a752fa43b292bfe117c7fbca55bf405d857ca21032ee66ee2c2489` |
| `platform/packages/modules/vndk/apex/Android.bp` | `7835b2d43e6da416980f821c628376a2b6942a14caca52e8f033121b85ae1d8e` |

## Findings

- **Observed:** For target `aosp_arm64`, `target/product/aosp_arm64.mk` inherits `gsi_release.mk` and selects `aosp_system_image` through `PRODUCT_SOONG_DEFINED_SYSTEM_IMAGE` with `USE_SOONG_DEFINED_SYSTEM_IMAGE := true` (lines 64–72). `gsi_release.mk` separately sets `PRODUCT_EXTRA_VNDK_VERSIONS` to 31, 32, 33 and 34 (lines 81–86).
- **Observed:** `target/product/gsi/Android.bp` defines `android_gsi_defaults` with direct dependencies on `com.android.vndk.v31` through `.v34` (lines 85–94 and 131–138). The `aosp_system_image` module inherits `android_gsi_defaults` (lines 197–202). These are literal Soong dependencies; the file does not generate this list by expanding `PRODUCT_EXTRA_VNDK_VERSIONS`.
- **Observed:** `core/soong_config.mk` exports `PRODUCT_EXTRA_VNDK_VERSIONS` to Soong as `ExtraVndkVersions` (line 161). QPR2 Soong source defines `android_system_image` as a specialization of `android_filesystem` (lines 28–41 of `filesystem/system_image.go`); the filesystem source describes images as packaging declared modules and their transitive dependencies, and marks the dependency tag as `PackagingItemAlwaysDepTag` (lines 372–376 and 408–416 of `filesystem/filesystem.go`).
- **Observed:** QPR2's `packages/modules/vndk/apex/Android.bp` declares `com.android.vndk.v31` as an `apex_vndk` module with `vndk_version: "31"` (lines 60–64; also recorded in E174).
- **Inference:** The pinned QPR2 `aosp_arm64` source defines a package-relevant dependency path from its selected Soong system image to the VNDK 31 APEX module. This is stronger than the extra-snapshot setting alone, while remaining a source declaration rather than an observed artifact.

## Limits and goal status

- **Unknown:** Whether product resolution succeeds and whether a built `aosp_arm64` output contains the APEX and its expected files. No Make/Soong product resolution or build was run, and no output set was available.
- **Not tested:** Final package list, built APEX contents, generated linker configuration, provider ABI, VINTF result, runtime loading or device behavior.
- **Owner input:** No separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks. All findings derived from the app-testing GSI remain excluded; this record uses pinned public source only.

**Goal status:** G051 advances to a source-declared system-image dependency path for VNDK 31. Actual artifact inclusion, provider compatibility and generated linker behavior remain unverified. G048's product build remains blocked: due to the host environment, unable to run a full Android 17 QPR2 product build.

**Contributor:** GPT-6 Luna parent; independent source cross-check by GPT-6 Luna xhigh. **Human validation:** Not recorded.
**Privacy and license:** Public AOSP source text only; no device data, GSI, provider output or vendor binary was accessed or redistributed.

## Reproduction

The refs were checked with:

```sh
git ls-remote https://android.googlesource.com/platform/build refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/build/soong refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/packages/modules/vndk refs/heads/android17-qpr2-release
```

The source files can be retrieved as Gitiles base64 text, decoded, and hashed with `curl 8.7.1` and Python 3.14.4. For example:

```sh
python3 - <<'PY'
import base64, hashlib, subprocess
url = 'https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/gsi/Android.bp?format=TEXT'
encoded = subprocess.run(['curl', '-fsSL', url], check=True, capture_output=True).stdout
decoded = base64.b64decode(encoded)
print(hashlib.sha256(decoded).hexdigest())
for number, line in enumerate(decoded.decode().splitlines(), 1):
    if 131 <= number <= 138 or 197 <= number <= 202:
        print(f'{number}: {line}')
PY
```

## Sources

- [QPR2 `aosp_arm64.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/aosp_arm64.mk#L64)
- [QPR2 `gsi_release.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/gsi_release.mk#L81)
- [QPR2 `target/product/gsi/Android.bp`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/target/product/gsi/Android.bp#L85)
- [QPR2 `core/soong_config.mk`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1/core/soong_config.mk#L161)
- [QPR2 Soong `system_image.go`](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/filesystem/system_image.go#L28)
- [QPR2 Soong `filesystem.go`](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/filesystem/filesystem.go#L372)
- [QPR2 VNDK APEX module declaration](https://android.googlesource.com/platform/packages/modules/vndk/+/0016f0d25952b6a46be30a9ff8ce7d3afa6359f4/apex/Android.bp#L60)
- [E172: Android 17 ARM64 product and package configuration](2026-12-05-g048-arm64-product-and-apex-closure.md)
- [E174: QPR2 source path for VNDK 31 linker admission](2026-12-05-g051-qpr2-vndk31-linker-admission.md)
