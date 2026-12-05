# E183: Android 17 QPR2 libvintf matrix semantics

**Evidence date:** 2026-12-05  
**Goals:** G049 and G052, determine what QPR2 libvintf source supports when comparing framework HAL matrix rows with E001's main vendor-manifest inventory.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, target FCM 4.  
**Starting repository commit:** `1bc7cc4d3173d901262da24e395e4f215520bbda`

## Finding

The QPR2 matrices list HAL interface and version rows. E001 can be compared with those rows as a limited inventory screen. A row missing from E001 does not by itself establish a formal device incompatibility: E001 covers only the main vendor manifest, and QPR2's runtime `checkCompatibility` path does not compare HAL rows. `check_vintf --check-compat` also calls `checkDeprecation`, which returns `NAME_NOT_FOUND` when the complete loaded matrix set has no exact target-FCM matrix. E184 finds no FCM 4 in the checked system set and no default product/system_ext FCM in the generic product chain; a custom product or system_ext matrix could supply one. The owner reports that no separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks.

## Source review

On 2026-12-05, the QPR2 `platform/system/libvintf` branch resolved to commit `4bb656a28cd971ec7577415d5b473624f9443075`. Gitiles files were fetched as base64 text, decoded in memory, and hashed. No GSI, image output, provider binary, device query, or private raw manifest was used. E001's existing sanitized main-manifest inventory was consulted for comparison scope.

Tools: Git 2.54.0, curl 8.7.1, and Python 3.14.4. `git ls-remote` returned the pinned branch SHA. The source-hash command exited 0, and all eight hashes matched the table.

| File | Lines reviewed | Bytes | SHA-256 |
|---|---:|---:|---|
| `include/vintf/MatrixHal.h` | 34–47 | 3,252 | `77a2e309d074b7c79e24a4bdcf9d3ee7690714d3dbbac2b7ea13dd2d15851a5c` |
| `parse_xml.cpp` | 642–694 | 70,149 | `1e2acedb6f73cb289912c8d3c4d9ce1c101c6f6ad7531b4375092695467bb2ac` |
| `HalManifest.cpp` | 474–523 | 33,691 | `6ad95730b4b24aa2f64a4e77edcee86a1a371daf96c6a870ce2ba4e4d014cf57` |
| `VintfObject.cpp` | 181–253, 719–775, 1000–1050, 1305–1434 | 59,703 | `3dbca2437abe52a477c108ce89d1070343e0e4e85efe0fc2cca579558ab74162` |
| `check_vintf.cpp` | 406–425, 454–500 | 22,955 | `f646300ffdb732f50d002243d3b7f75b280a3671f9c2d6e7470f3563a3593821` |
| `include/vintf/CompatibilityMatrix.h` | 119–135 | 8,289 | `28dcdb1c040190e2e019bc1523a47bcda818b6ab773845ea3fdd46bc5ceea00c` |
| `CompatibilityMatrix.cpp` | 189–249, 336–387, 410–434 | 19,617 | `13f43016a7540ce886ca2b281fbadd770a41e99a3df803ac2b1894c30a1264dc` |
| `test/LibVintfTest.cpp` | 1245–1335 | 253,541 | `f6ccd01b284f0edf9b2ce768526bd1d5eab69998e93965ce4b8a1a2fd42fb4a2` |

Reproduce the branch pin and source hashes with Git and curl:

```sh
git ls-remote https://android.googlesource.com/platform/system/libvintf refs/heads/android17-qpr2-release
for source_file in include/vintf/MatrixHal.h parse_xml.cpp HalManifest.cpp VintfObject.cpp check_vintf.cpp include/vintf/CompatibilityMatrix.h CompatibilityMatrix.cpp test/LibVintfTest.cpp; do
  printf '%s ' "$source_file"
  curl -fsSL "https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/${source_file}?format=TEXT" \
    | base64 -D | shasum -a 256
done
```

## Observations

- **Observed:** `MatrixHal` stores format, name, version ranges, interfaces, and update metadata. It has no `optional` field. `MatrixHalConverter::buildObject` parses format, `exclusive-to`, `updatable-via-apex`, name, versions, and interfaces. It does not parse `optional`.
- **Observed:** `getCombinedFrameworkMatrix` calls `CompatibilityMatrix::combine` for the device's target FCM. For a target of FCM 4, HAL rows from the higher levels in E181 enter the combined matrix as optional. The matrix merge can build this target-level combined matrix without an exact FCM 4 fragment.
- **Observed:** `check_vintf --check-compat` also calls `VintfObject::checkDeprecation`. QPR2 libvintf loads matrices from system, system_ext and product directories, then requires a parsed matrix whose level exactly equals the device FCM; it returns `NAME_NOT_FOUND` if none exists. An explicit FCM 4 fragment from product or system_ext can satisfy this gate. An unspecified-level fragment alone cannot: the separate combined-matrix path assigns unspecified levels only after the exact-level check.
- **External:** The Android compatibility-matrix documentation describes framework matrix HAL entries as requirements of the matrix owner. It says the `optional` attribute is deprecated after Android 15 and has no effect. It also says tests should enforce requirements for installed HALs.
- **Observed:** In `HalManifest::checkCompatibility`, the device-manifest direction checks sepolicy and, when enabled, kernel compatibility. It does not iterate matrix HAL rows to check device HAL presence. `VintfObject::checkCompatibility` calls this method for the device-manifest/framework-matrix pair and the framework-manifest/device-matrix pair, then checks runtime information.
- **Observed:** The pinned `LibVintfTest.FullCompat` test passes when a framework matrix lists `android.hardware.foo` and the device manifest omits it. This confirms that `HalManifest::checkCompatibility` does not enforce matrix HAL presence.
- **Observed:** `check_vintf --check-one /system` calls `checkMissingHalsInMatrices` and `checkMatrixHalsHasDefinition`. The first checks whether source HIDL/AIDL package metadata appears in framework matrix fragments. The second checks whether matrix interfaces have matching source definitions. These checks validate build metadata and interface declarations; they do not test whether the device registers each matrix HAL at runtime.
- **Observed:** E001 lists the HIDL allocator, composer, and mapper declarations in the main vendor manifest and no AIDL graphics HAL declaration. E001 does not include vendor manifest fragments or ODM declarations. The row comparison in E181 remains a bounded inventory result.
- **Observed:** The device declares FCM 4. The checked Android 17 QPR2 `hardware/interfaces` system-matrix sources contain FCM 7, 8, 202404, 202504, and 202604, but no FCM 4 matrix (E168 and E177). E184 checks the generic product chain: it has no default system_ext matrix, and its product-matrix module produces no output without product-specific input. The MLR-W09-specific matrix sources and output remain unavailable, so a full-product exact-level result is unknown.

## Interpretation and limits

The matrix rows in E181 can be reported as declared source rows and compared with E001's main-manifest tuples. Do not present rows absent from E001 as a formal mismatch. For target FCM 4, higher-level QPR2 HAL rows enter the combined matrix as optional. A separate deprecation check requires an explicit FCM 4 matrix in the loaded set; a level-unspecified product/system_ext fragment alone does not satisfy that gate. E184 finds no such matrix in the standard generic product chain, but the MLR-W09-specific product/system_ext inputs remain unknown. A formal result also needs complete generated framework matrices and vendor/ODM inputs. The Android documentation says tests enforce required installed-HAL behavior; this review did not identify a specific QPR2 test for these graphics rows.

The previous E171/E181 wording that treated `optional` being absent or false as proof that every QPR2 row is a mandatory device-side check is withdrawn. The QPR2 parser does not retain that attribute, and the runtime `checkCompatibility` path does not compare HAL-row presence. This correction does not show that the framework can operate without those HALs; it narrows what these source checks establish.

**Not tested:** Formal `checkvintf` with a complete Android 17 framework/provider output set; the applicable VTS installed-HAL tests; complete vendor/ODM manifest comparison; service registration; graphics startup or rendering.

**Owner input:** No separately licensed Android 17 framework/provider output set is available for G049/G052 formal checks. The GSI license covers application compatibility testing, so all findings derived from the earlier app-testing GSI remain excluded.

**Goal status:** G049 remains without a formal QPR2 VINTF verdict. G052 remains a source-level graphics and provider assessment. No device state changed.

**Contributor:** GPT-6, source review. **Independent review:** GPT-6 Luna xhigh confirmed the matrix merge, compatibility-check, and `check-one /system` semantics. The parent fetched and hashed the source files independently. No human validation recorded.  
**Privacy and license:** Public AOSP source and sanitized E001 only. No GSI output, provider binary, raw manifest, serial, or account data is included.

## Sources

- [QPR2 `MatrixHal.h`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/include/vintf/MatrixHal.h#L34-L47).
- [QPR2 `MatrixHalConverter`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/parse_xml.cpp#L642-L694).
- [QPR2 `HalManifest::checkCompatibility`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/HalManifest.cpp#L474-L523).
- [QPR2 combined matrix loading](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L181-L253), [`checkDeprecation`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L1000-L1050), and [`check_vintf --check-compat` calls](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/check_vintf.cpp#L406-L425).
- [QPR2 `VintfObject::checkCompatibility` and source matrix checks](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L719-L775), [`checkMissingHalsInMatrices` and `checkMatrixHalsHasDefinition`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L1305-L1434).
- [QPR2 `check_vintf --check-one /system`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/check_vintf.cpp#L454-L500).
- [QPR2 matrix-level merge semantics](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/include/vintf/CompatibilityMatrix.h#L119-L135), [merge implementation](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/CompatibilityMatrix.cpp#L336-L387), and [`FullCompat` unit test](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/test/LibVintfTest.cpp#L1245-L1335).
- [Android compatibility-matrix documentation](https://source.android.com/docs/core/architecture/vintf/comp-matrices), accessed 2026-12-05.
- [E001 sanitized main vendor HAL inventory](2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv) and [scope notes](2026-12-02-mlr-w09-4.3.0.118/README.md).
- [E168 QPR2 FCM 4 source-level gate](2026-12-05-g049-android17-vintf-assessment.md), [E177 FCM 4 source survey](2026-12-05-g049-cross-version-fcm4-source-survey.md), and [E184 product/system_ext source path](2026-12-05-g049-qpr2-product-systemext-matrix-path.md).
- [E171 Android 17 QPR2 Maleoon graphics source review](2026-12-05-g052-android17-maleoon-gles.md) and [E181 QPR2 graphics matrix source screen](2026-12-05-g052-qpr2-graphics-matrix-source-screen.md).
