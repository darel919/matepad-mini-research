# E181: Android 17 QPR2 graphics matrix source screen

**Evidence date:** 2026-12-05  
**Goal:** G052, compare QPR2 framework graphics matrix rows with the retained sanitized MLR-W09 main vendor-manifest inventory.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, target FCM 4.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Question and method

Which graphics HAL tuples appear in the Android 17 QPR2 system framework matrices, and which tuples can be found in E001's retained main vendor-manifest inventory?

On 2026-12-05, `git ls-remote` confirmed `platform/hardware/interfaces` QPR2 branch head `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`. The source build declaration in E168 identifies the Android 17 matrix set as FCM 7, 8, 202404, 202504 and 202604. The 202704 matrix belongs to the separate Android 18 dependency set.

The five Android 17 matrix XML files were fetched through Gitiles as base64 text, decoded in memory and SHA-256 hashed. Python's `xml.etree.ElementTree` was used to read `<hal>` name, format, version, interface, instance and optional fields for the four graphics HAL families. The resulting tuples were compared with E001's sanitized `hal-inventory.tsv`. HIDL version matches use QPR2 `system/libvintf` `VersionRange::supportedBy` at commit `4bb656a28cd971ec7577415d5b473624f9443075`; the decoded `include/vintf/VersionRange.h` SHA-256 is `756bcee3b7ff4ceed974d8048c70c649c4870f53397e88fc03f90eda774c6c58`. The method requires the same major version and a provided minor version at least the matrix's minimum minor version. AIDL rows were compared by format, name, interface and instance; E001 has no AIDL graphics rows. No image, binary, private raw XML or new device input was accessed.

Reproduce the source hashes from the repository root:

```sh
for level in 7 8 202404 202504 202604; do
  curl -fsSL "https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.${level}.xml?format=TEXT" \
    | base64 --decode | shasum -a 256
done
```

## QPR2 Android 17 graphics matrix rows

The rows below appear in the checked QPR2 system framework matrices. The table records source declarations, not a device compatibility verdict.

| FCM | Graphics HAL rows listed in the matrix |
|---|---|
| 7 | HIDL allocator 2.0, 3.0 or 4.0 `IAllocator/default`; HIDL composer 2.1–4 `IComposer/default`; HIDL mapper 2.1, 3.0 or 4.0 `IMapper/default`; AIDL allocator 1 `IAllocator/default`; AIDL composer3 1 `IComposer/default` |
| 8 | AIDL allocator 1–2 `IAllocator/default`; AIDL composer3 2 `IComposer/default`; HIDL mapper 2.1, 3.0 or 4.0 `IMapper/default` |
| 202404 | AIDL allocator 1–2 `IAllocator/default`; AIDL composer3 3 `IComposer/default` |
| 202504 | AIDL allocator 1–2 `IAllocator/default`; AIDL composer3 4 `IComposer/default` |
| 202604 | AIDL allocator 1–3 `IAllocator/default`; AIDL composer3 4–5 `IComposer/default` |

| QPR2 matrix XML | SHA-256 |
|---|---|
| `compatibility_matrix.7.xml` | `6daceb6e6e9ee797d83a3e99dde782d4963ba2b38ed5422e21dc9fb078fbbe7b` |
| `compatibility_matrix.8.xml` | `9c9058e7ed1b88454fbbbd7016921bdbb27879ea95f9ad3b17ab61e83c646a1a` |
| `compatibility_matrix.202404.xml` | `ce02e4a009dd4c82dbc82fe96967edfa3d4186e3973348be32c8c62da5e990eb` |
| `compatibility_matrix.202504.xml` | `669d121b27999f9afee265f4b347361e84c57d451a30f36e5bce9f36b6ce4669` |
| `compatibility_matrix.202604.xml` | `7520169c1cba424847daa97f3301a8b7bb25aba9556437f37d5eb36a9196ccc2` |

## Comparison with E001

E001 records HIDL allocator 2.0 `IAllocator/default`, HIDL composer 2.4 `IComposer/default`, and passthrough HIDL mapper 2.1 `IMapper/default`. It contains no AIDL graphics HAL declarations.

| QPR2 FCM matrix | Matrix row groups | Matching E001 main-manifest tuple groups | Matrix rows absent from E001's main-manifest inventory |
|---|---:|---:|---|
| 7 | 5 | 3 of 5 HIDL/AIDL row groups | AIDL allocator 1; AIDL composer3 1 |
| 8 | 3 | 1 of 3 | AIDL allocator 1–2; AIDL composer3 2 |
| 202404 | 2 | 0 of 2 | AIDL allocator 1–2; AIDL composer3 3 |
| 202504 | 2 | 0 of 2 | AIDL allocator 1–2; AIDL composer3 4 |
| 202604 | 2 | 0 of 2 | AIDL allocator 1–3; AIDL composer3 4–5 |

The FCM 7 HIDL allocator, composer and mapper rows match E001 by name, interface/instance and the QPR2 HIDL version rule. At FCM 8, only the HIDL mapper row matches. These counts use E001's main manifest inventory only; vendor fragments and ODM declarations are not represented.

All five matrix levels in this screen are above the device's FCM 4. QPR2 libvintf can combine those fragments into a target-level matrix with the higher-level HAL rows optional. A separate deprecation check requires an exact FCM 4 matrix in the complete loaded set. This screen covers the `hardware/interfaces` system matrices only; system_ext and product outputs were not available.

## Interpretation and limits

- **Observed:** The QPR2 Android 17 source build set includes FCM 7, 8, 202404, 202504 and 202604 graphics matrix rows. These are source-declared rows for the listed framework levels.
- **Observed:** E001's main vendor manifest has the HIDL allocator/composer/mapper rows but no AIDL graphics rows. This is a bounded inventory comparison, not evidence that the complete vendor/ODM inputs lack AIDL services.
- **Observed:** The QPR2 `MatrixHal` model has no `optional` field, its XML parser does not read `optional`, and the pinned runtime `checkCompatibility` path does not compare HAL-row presence. QPR2 merges HAL rows from levels above the target FCM as optional. E183 records the source review and the separate `check-one /system` checks.
- **External:** The Android compatibility-matrix documentation describes framework matrix HAL entries as requirements. It says `optional` has no effect after Android 15 and directs tests to enforce required installed HALs.
- **Limit:** E001 contains only the main vendor manifest. The checked QPR2 Android 17 system-matrix source lacks FCM 4 (E168/E177), but system_ext and product inputs were not checked. The higher-level row comparisons are not a formal compatibility result for this device.
- **Not tested:** Complete QPR2 system/system_ext/product matrix outputs; all vendor/ODM manifest fragments; `checkvintf`; HAL service registration; mapper, allocator, composer or SurfaceFlinger startup; device boot or runtime graphics.

**G052 status:** Partial. This source screen lists QPR2 graphics matrix rows and compares them with E001's main-manifest inventory. It does not establish a device-side HAL mismatch. The owner confirmed that no separately licensed Android 17 framework/provider output set is available for formal checks. No QPR2 VINTF or graphics compatibility verdict is claimed. All findings derived from the earlier app-testing GSI remain excluded.

**Contributor:** Cross-version source survey by GPT-6 Luna xhigh; parent independently fetched, hashed and parsed the QPR2 graphics matrix files. **Independent review:** GPT-6 Luna xhigh verified the matrix hashes, tuples, and QPR2 version rule. E183 corrects the earlier interpretation of `optional`. **Human validation:** Not recorded.  
**Privacy and license:** Pinned public AOSP source plus E001's sanitized inventory only. No GSI, output image, binary or private raw XML was used. No device state changed.

## Sources

- [QPR2 `hardware/interfaces` matrix directory](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/).
- [QPR2 HIDL `VersionRange::supportedBy`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/include/vintf/VersionRange.h#L59-L60).
- [QPR2 matrix build declarations](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp), which separate the Android 17 and Android 18 dependency sets.
- [QPR2 FCM 7 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.7.xml).
- [QPR2 FCM 8 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.8.xml).
- [QPR2 FCM 202404 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.202404.xml).
- [QPR2 FCM 202504 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.202504.xml).
- [QPR2 FCM 202604 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.202604.xml).
- [E001 sanitized main vendor HAL inventory](2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv) and [scope notes](2026-12-02-mlr-w09-4.3.0.118/README.md).
- [E168 QPR2 FCM 4 source-level gate](2026-12-05-g049-android17-vintf-assessment.md), [E177 FCM 4 source survey](2026-12-05-g049-cross-version-fcm4-source-survey.md), and [E178 FCM 4 source/main-manifest screen](2026-12-05-g049-fcm4-main-manifest-screen.md).
- [E171 QPR2 graphics source review](2026-12-05-g052-android17-maleoon-gles.md).
- [E183 QPR2 libvintf matrix semantics](2026-12-05-g052-qpr2-libvintf-matrix-semantics.md).
- [Android compatibility-matrix documentation](https://source.android.com/docs/core/architecture/vintf/comp-matrices), accessed 2026-12-05.
- [QPR2 `CompatibilityMatrix::combine`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/CompatibilityMatrix.cpp#L336-L387), which adds rows from higher FCM levels as optional.
- [QPR2 `checkDeprecation`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L1000-L1050), which checks for an exact target-level matrix.
