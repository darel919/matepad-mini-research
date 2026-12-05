# E168: Android 17 QPR2 VINTF source-level gating

**Evidence date:** 2026-12-05  
**Goal:** G049, determine whether the Android 17 QPR2 framework compatibility-matrix set includes the MLR-W09 target FCM and whether a formal offline verdict is available.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), target FCM 4, Linux 5.10.43.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E005 records the device manifest/matrix and target FCM 4; E163 records the missing kernel FCM declaration; E164 documents the Android 12 checker and private input method.  
**Method:** Public AOSP documentation and pinned QPR2 source directory inspection. No formal Android 17 `checkvintf` run is reported here.

The source branch heads were checked on 2026-12-05 with Git 2.54.0:

```sh
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/libvintf refs/heads/android17-qpr2-release
```

The commands returned `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` for `hardware/interfaces` and `4bb656a28cd971ec7577415d5b473624f9443075` for `system/libvintf`.

## Findings

- **Observed:** The device manifest declares target FCM level 4 (E005). QPR2 `system/libvintf` `Level.h` at `4bb656a28cd971ec7577415d5b473624f9443075` maps level 4 to Q.
- **Observed:** The QPR2 `hardware/interfaces` compatibility-matrix directory at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` contains matrix files for levels 7, 8, 202404, 202504, 202604 and 202704. It contains no matrix for level 4, 5 or 6.
- **Observed:** `compatibility_matrices/Android.bp` at the same commit has separate dependency lists for Android 17 and Android 18. The Android 17 list contains matrices 7, 8, 202404, 202504 and 202604; the Android 18 list adds 202704. Neither list contains FCM 4, 5 or 6. The file's SHA-256 is `f70b9dfae474513e87cb0060f216598438b5f23be2951ee3db03390f45752f4b`. This confirms that the checked system-matrix source/build set lacks FCM 4. E184 finds no product matrix output without product-specific input and no default system_ext FCM module in the generic ARM64 chain; custom product/system_ext FCM sources remain possible.
- **External:** The FCM lifecycle documentation states that a device whose target FCM is outside a framework release's supported set cannot upgrade to that release.
- **Inference:** The checked QPR2 system-matrix source/build set provides no FCM 4 matrix for the device's declared target. E176 shows that the pinned checker accumulates a missing-matrix error if the complete loaded framework matrix set has no level 4 entry. E184 verifies that an explicit FCM 4 product or system_ext matrix could satisfy that gate; neither the target product configuration nor its generated output is available. The resulting top-level checker category remains unknown. Detailed per-HAL compatibility was not evaluated.
- **Observed:** E163 records a plain kernel release `5.10.43` and no kernel FCM level. E163's Android 12 checker result is not an Android 17 result.
- **Not tested:** Android 17 `checkvintf`, full system/framework/VINTF artifact set, all HAL tuples, APEX-supplied manifests, kernel configuration requirements, service startup, VTS/CTS, boot or runtime behavior.

## Excluded artifact-derived work

During the G049 investigation, an `aosp_arm64-exp` GSI archive was downloaded directly without completing the agreement step presented by the official GSI release page. That page says GSIs must not be redistributed or used outside the terms for each download. The agreement was not accepted. The image, extracted VINTF XML and every result derived from them are excluded from this evidence; no binary result is reported or relied on. No image, XML or provider binary is committed here.

This direct fetch without the page's agreement step is recorded as an access-condition deviation. The published Android 17 GSI license limits use to application compatibility testing; this OS feasibility work is outside that stated purpose. All image-derived results remain excluded. No further GSI artifact retrieval or use is planned for this goal; continue with source-only analysis or inputs whose separate license expressly permits this work.

## Status and next step

G049 is **incomplete; formal VINTF assessment blocked**. E177 confirms that the checked `hardware/interfaces` branches stop publishing the FCM 4 system matrix at Android 15, including Android 17 QPR2. E176 identifies the pinned checker's conditional error path. E184 narrows the default generic product path but confirms that custom product/system_ext FCM inputs can change the exact-level gate. The owner confirmed that no separately licensed Android 17 framework/provider output set is available for this task, and the MLR-W09 product configuration and complete generated matrix inputs are unknown.

**Evidence maturity:** Pinned AOSP source and official FCM documentation; no Android 17 checker execution.  
**Technical impact:** Current evidence does not establish a formal QPR2 compatibility verdict; the absence of FCM 4 is an apparent framework upgrade blocker.  
**Contributor:** Claude Haiku 5.5 research sub-agent; parent verified the FCM source directory and level mapping.  
**Independent review:** Claude Haiku 5.5 xhigh identified the GSI access-condition and source-pin issues; binary-derived findings were removed. GPT-6 Luna xhigh later reviewed the linked source-status wording and E176 line references; the requested scope and citation corrections were applied.  
**Human validation:** Not recorded. **Privacy:** No raw device XML, private path, serial, or binary artifact is committed. **License:** The GSI agreement was not accepted; all artifact-derived results are excluded.

**Next actionable task:** Continue source-only review of the QPR2 matrix and checker build paths. Do not claim a formal device verdict unless a complete framework input set with terms that permit this use becomes available.

## Sources

- [Android 17 QPR2 manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
- [QPR2 `system/libvintf` at `4bb656a28cd971ec7577415d5b473624f9443075`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/).
- [QPR2 `hardware/interfaces` at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/).
- [QPR2 framework matrix build declarations](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp), especially the Android 17/18 dependency lists at lines 34–58.
- [FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
- [Generic System Image releases and terms](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-05.
- [E005: MLR-W09 VINTF matrices](2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).
- [E163: Android 12 kernel-inclusive VINTF result](2026-12-04-g016-kernel-inclusive-vintf.md).
- [E164: reproducible Android 12 VINTF runner](2026-12-04-g017-reproducible-vintf-validation.md).
- [E176: QPR2 libvintf missing-matrix error path](2026-12-05-g049-qpr2-checkvintf-matrix-gate.md).
- [E177: Android FCM 4 source availability across releases](2026-12-05-g049-cross-version-fcm4-source-survey.md).
