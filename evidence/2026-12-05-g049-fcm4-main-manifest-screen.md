# E178: FCM 4 required HAL names against the retained vendor inventory

**Evidence date:** 2026-12-05  
**Goal:** G049, compare Android 12–14 FCM 4 source requirements with the retained sanitized MLR-W09 main vendor-manifest inventory.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), target FCM 4.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Question and method

Which Android 12–14 FCM 4 requirements marked mandatory match the names, interface instances, and versions in E001's main vendor-manifest inventory?

The source XML, revisions, and hashes are recorded in E177. The comparison parsed those three pinned FCM 4 files with Python 3.14's `xml.etree.ElementTree`, then compared each required HIDL HAL tuple with the sanitized `hal-inventory.tsv` from E001. The version rule follows the pinned Android 12–14 `libvintf` `VersionRange::supportedBy`: the provided major version must equal the required major version and its minor version must be at least the required minimum. The comparison uses only E001's main manifest inventory and does not include vendor fragments or ODM rows. No GSI artifact, image output, private raw XML, binary, or device query was used.

The name and interface/instance screen used these rules:

1. Treat a matrix `<hal>` as mandatory unless `optional="true"`.
2. Count a HAL name as present only if E001 has the same name.
3. Match required interface names and instances against E001's retained FQName strings.
4. Apply the pinned `libvintf` major/minor rule to the provided and required HIDL versions.

## Results

| Matrix source | Required tuples | Name and interface/instance present, version ignored | Matches by `libvintf` version rule | Nonmatches in E001 main manifest |
|---|---:|---:|---:|---|
| Android 12 FCM 4 | 7 | 6 of 7 | 4 of 7 | `android.hardware.audio` 5.0 vs 7.0; `android.hardware.audio.effect` 5.0 vs 7.0; `android.hardware.health` absent |
| Android 13 FCM 4 | 5 | 5 of 5 | 3 of 5 | `android.hardware.audio` 5.0 vs 7.0; `android.hardware.audio.effect` 5.0 vs 7.0 |
| Android 14 FCM 4 | 0 | 0 of 0 | 0 of 0 | None |

All 61 entries in each source matrix use HIDL. E177 records the optional-entry counts: Android 12 has 54, Android 13 has 56, and Android 14 has 61. The required counts therefore fall from seven to five to zero across these checked source branches. The two audio rows have matching names and instances but fail the major-version check. The source matcher accepts a supplied version with the same major and a minor version at least as high as the matrix minimum; it does not accept major version 7 for a 5.0 requirement.

| Release | Required matrix tuple | E001 main-manifest tuple | Screen result |
|---|---|---|---|
| Android 12 | `android.hardware.audio` 5.0, `IDevicesFactory/default` | 7.0, `IDevicesFactory/default` | Major version mismatch |
| Android 12 | `android.hardware.audio.effect` 5.0, `IEffectsFactory/default` | 7.0, `IEffectsFactory/default` | Major version mismatch |
| Android 12 | `android.hardware.gatekeeper` 1.0, `IGatekeeper/default` | 1.0, `IGatekeeper/default` | Match |
| Android 12 | `android.hardware.graphics.allocator` 2.0 or 3.0, `IAllocator/default` | 2.0, `IAllocator/default` | Match |
| Android 12 | `android.hardware.graphics.composer` 2.1–3, `IComposer/default` | 2.4, `IComposer/default` | Match under pinned rule |
| Android 12 | `android.hardware.graphics.mapper` 2.1 or 3.0, `IMapper/default` | 2.1, `IMapper/default` | Match |
| Android 12 | `android.hardware.health` 2.0, `IHealth/default` | No E001 main-manifest row | Not found in this inventory |
| Android 13 | `android.hardware.audio` 5.0, `IDevicesFactory/default` | 7.0, `IDevicesFactory/default` | Major version mismatch |
| Android 13 | `android.hardware.audio.effect` 5.0, `IEffectsFactory/default` | 7.0, `IEffectsFactory/default` | Major version mismatch |
| Android 13 | `android.hardware.gatekeeper` 1.0, `IGatekeeper/default` | 1.0, `IGatekeeper/default` | Match |
| Android 13 | `android.hardware.graphics.composer` 2.1–3, `IComposer/default` | 2.4, `IComposer/default` | Match under pinned rule |
| Android 13 | `android.hardware.graphics.mapper` 2.1 or 3.0, `IMapper/default` | 2.1, `IMapper/default` | Match |

Android 14 has no mandatory FCM 4 tuples, so it has no required rows in this screen.

## Interpretation and limits

- **Observed:** E001's main-manifest inventory matches 4 of 7 required Android 12 FCM 4 tuples and 3 of 5 required Android 13 tuples under the pinned name, instance, and version rule. The Android 14 FCM 4 matrix contains no mandatory tuple.
- **Observed:** The two audio rows have different major versions in E001 than the required FCM 4 version. Android 12's `android.hardware.health` name is absent from E001's main manifest. E001 does not cover vendor fragments or ODM, so these nonmatches do not establish a full-input mismatch.
- **Observed:** The Android 14 FCM 4 source matrix marks every entry optional. That finding applies to the FCM 4 matrix only; it does not describe other framework requirements.
- **Inference:** The main-manifest nonmatches are candidates for checking against the complete vendor/ODM inputs. This source screen cannot identify a first breaking HAL tuple for Android 17 because the QPR2 system-matrix source has no FCM 4 entry, as E177 records.
- **Not tested:** Full vendor/ODM manifest composition, the reverse device-matrix-to-framework-manifest check, `checkvintf` for Android 13 or 14, kernel requirements, or runtime behavior.

**G049 status:** Incomplete. This is a source-matrix and sanitized-main-manifest screen, not a formal result. The owner's task-scoped lack of a separately licensed Android 17 framework/provider output set leaves formal QPR2 checking unavailable. No QPR2 compatibility verdict is claimed.

**Privacy and license:** Public AOSP matrix source plus E001's sanitized inventory only. No raw device XML, GSI artifact, or image-derived result was used. No device state changed.

**Contributor:** GPT-6 Luna xhigh, with parent verification of the match counts. **Independent review:** GPT-6 Luna xhigh independently verified the FCM 4 counts and tuple results against the pinned matrices and E001 inventory. **Human validation:** Not recorded.

## Sources

- [E001: sanitized MLR-W09 main vendor HAL inventory](2026-12-02-mlr-w09-4.3.0.118/README.md) and [retained inventory table](2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv).
- [E177: Android 12–17 QPR2 FCM 4 source survey and matrix hashes](2026-12-05-g049-cross-version-fcm4-source-survey.md).
- [Android 12 FCM 4 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/4a8246e3757732cb787327c3f8ad5cbacf910d1e/compatibility_matrices/compatibility_matrix.4.xml).
- [Android 13 FCM 4 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/fa455d80b5bf143ad2715dcc4cae284af72fe779/compatibility_matrices/compatibility_matrix.4.xml).
- [Android 14 FCM 4 matrix](https://android.googlesource.com/platform/hardware/interfaces/+/40e9f1537e308ed49e3b561ce333e3f2bb64f31e/compatibility_matrices/compatibility_matrix.4.xml).
- [Android 12 `libvintf` HIDL version matcher](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/include/vintf/VersionRange.h#L58-L60), the [Android 13 matcher](https://android.googlesource.com/platform/system/libvintf/+/96bcbaf82bde249b6f5ea1dc654abfebdca9b86b/include/vintf/VersionRange.h#L58-L60), and the [Android 14 matcher](https://android.googlesource.com/platform/system/libvintf/+/1393fde74244b587e7eae3be1e5af89492920ecb/include/vintf/VersionRange.h#L58-L60).
- [AOSP FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
- [E168: Android 17 QPR2 VINTF source-level gate](2026-12-05-g049-android17-vintf-assessment.md).
- [E176: QPR2 `checkvintf` missing-matrix path](2026-12-05-g049-qpr2-checkvintf-matrix-gate.md).
