# E177: Android FCM 4 source availability across releases

**Evidence date:** 2026-12-05  
**Goal:** G049, place the QPR2 FCM 4 source gap in the release sequence.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), device target FCM 4.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Question and method

Which checked Android release branches publish the FCM 4 system compatibility matrix, and when does it disappear from the `hardware/interfaces` source and build declarations?

On 2026-12-05, Git 2.54.0 queried `platform/hardware/interfaces` with `git ls-remote --heads` for `android12-release`, `android13-release`, `android14-release`, `android15-release`, `android16-release`, and `android17-qpr2-release`. Each observed revision matched the SHA in the table. A second query for `refs/heads/android18*` returned no matching refs.

For each pinned revision, Gitiles served `compatibility_matrices/Android.bp` and `compatibility_matrices/compatibility_matrix.4.xml` as base64 text. The decoded files were hashed in memory. The build-file check searched for the literal `framework_compatibility_matrix.4.xml`. For available XML, Python 3.14's `xml.etree.ElementTree` parsed all `.//hal` elements, counted entries with `optional="true"`, and grouped the elements by `format`. No image, binary, device input, or private artifact was accessed.

The branch query and per-file retrieval used these commands, with each `<revision>` replaced by the table's SHA:

```sh
git ls-remote --heads https://android.googlesource.com/platform/hardware/interfaces \
  refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release \
  refs/heads/android15-release refs/heads/android16-release \
  refs/heads/android17-qpr2-release 'refs/heads/android18*'
curl -fsSL 'https://android.googlesource.com/platform/hardware/interfaces/+/<revision>/compatibility_matrices/Android.bp?format=TEXT' \
  | base64 -D | shasum -a 256
curl -fsSL 'https://android.googlesource.com/platform/hardware/interfaces/+/<revision>/compatibility_matrices/compatibility_matrix.4.xml?format=TEXT' \
  | base64 -D | shasum -a 256
```

The Gitiles XML request returned HTTP 200 for Android 12–14 and HTTP 404 for Android 15, 16, and 17 QPR2. All six `Android.bp` requests returned HTTP 200 and exited successfully.

## Results

| Release branch | Pinned `hardware/interfaces` revision | `Android.bp` SHA-256 | FCM 4 module | FCM 4 XML | Parsed FCM 4 contents |
|---|---|---|---|---|---|
| Android 12 | `4a8246e3757732cb787327c3f8ad5cbacf910d1e` | `e662c3e9c19de2d4f621bfd1c917b86faab7991bdabdc8441e0e4bdbe97c7aa5` | Present | HTTP 200; SHA-256 `240607d8806d90674ffd8b976d9a1bac67956ebf11a5fa65158907c41fe8cb1f` | 61 HIDL HAL entries: 7 required, 54 optional |
| Android 13 | `fa455d80b5bf143ad2715dcc4cae284af72fe779` | `01fe616ecfa62795b71698e0c80d62452a0270acb0de47ac3e60ff7ba819e42b` | Present | HTTP 200; SHA-256 `c53b11c3253250d9a2c948b7a73fe730bdf97817322c6e5922878c3e8f4b134c` | 61 HIDL HAL entries: 5 required, 56 optional |
| Android 14 | `40e9f1537e308ed49e3b561ce333e3f2bb64f31e` | `2d1dadf3ba30eb3fb90f00c6ced59d815eb28997f4efdaffccd6cde9f22363b8` | Present | HTTP 200; SHA-256 `1df3df6bc7efe4a3d9bdc3d64148d00b871a5a7b590f0423fad11216d125d153` | 61 HIDL HAL entries: 0 required, 61 optional |
| Android 15 | `488942f82bd1bc9ad1cb65a02c71421dc3a6a3d6` | `e95e400e7882faf543a2a78b4a2b54f04cda855b97307739288dc01eb937a233` | Absent | HTTP 404 | Not available |
| Android 16 | `5688f7eb1e117ed26e642a695de300b7683acb87` | `a87841bcbb85042db1e572cdc401ce0dd6ccde8f3816d8602d1b2a3a2d928435` | Absent | HTTP 404 | Not available |
| Android 17 QPR2 | `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` | `f70b9dfae474513e87cb0060f216598438b5f23be2951ee3db03390f45752f4b` | Absent | HTTP 404 | Not available |

## Interpretation and limits

- **Observed:** FCM 4 remains in the checked Android 12, 13, and 14 system-matrix source and its build declarations. The earliest checked branch where both disappear is Android 15. Android 16 and Android 17 QPR2 also lack them.
- **Observed:** The three available FCM 4 files contain the same count of HIDL HAL entries, but their required/optional counts change. These counts do not compare versions, instances, or device compatibility.
- **External:** AOSP's FCM lifecycle page says a device whose target FCM is outside the framework release's supported set cannot upgrade to that release.
- **Inference:** With E005's target FCM 4, the QPR2 system-matrix source gap is a source-level upgrade gate. E176 shows that the pinned checker reports a missing-target-matrix error if the complete framework matrix set has no level 4 entry. The system_ext/product outputs remain unknown, so this survey does not establish the complete installed matrix set or a formal checker result.
- **Not tested:** HAL tuple compatibility, framework manifests, system_ext/product matrices, a source-built `checkvintf`, Android 13–17 device results, or runtime behavior. The Android 18 branch query found no matching source ref; Android 18 is outside this survey.

**G049 status:** Incomplete. The source sequence confirms that FCM 4 is absent from the checked Android 17 QPR2 system-matrix source. The owner confirmed that no separately licensed Android 17 framework/provider output set is available for this task. No formal QPR2 result is claimed. All findings derived from the previously accessed app-testing GSI remain excluded under the access-condition and license limits recorded in E168.

**Privacy and license:** Public AOSP source only. No GSI artifact or image-derived result was used. No device state changed.

**Contributor:** GPT-6 Luna xhigh, with parent verification of the branch revisions, file hashes, and parsed XML counts. **Independent review:** GPT-6 Luna xhigh independently reproduced the refs, hashes, and XML counts, and agreed with the conditional G049 wording. **Human validation:** Not recorded.

## Sources

- [Android FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
- [Android 12 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/4a8246e3757732cb787327c3f8ad5cbacf910d1e/compatibility_matrices/).
- [Android 13 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/fa455d80b5bf143ad2715dcc4cae284af72fe779/compatibility_matrices/).
- [Android 14 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/40e9f1537e308ed49e3b561ce333e3f2bb64f31e/compatibility_matrices/).
- [Android 15 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/488942f82bd1bc9ad1cb65a02c71421dc3a6a3d6/compatibility_matrices/).
- [Android 16 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/5688f7eb1e117ed26e642a695de300b7683acb87/compatibility_matrices/).
- [Android 17 QPR2 `hardware/interfaces`](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/).
- [E005: MLR-W09 target FCM](2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).
- [E168: Android 17 QPR2 VINTF source-level gating](2026-12-05-g049-android17-vintf-assessment.md).
- [E176: QPR2 `checkvintf` missing-matrix path](2026-12-05-g049-qpr2-checkvintf-matrix-gate.md).
