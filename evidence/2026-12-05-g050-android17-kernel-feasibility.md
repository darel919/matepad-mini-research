# E169: Android 17 kernel feasibility for MLR-W09

**Evidence date:** 2026-12-05  
**Goal:** G050, determine whether retaining the Huawei Linux 5.10.43 kernel is defensible for Android 17 QPR2.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, target FCM 4.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E005 records the device target FCM; E061 records first API level 31; E163 records the kernel release and kernel-inclusive Android 12 result.  
**New artifact hashes:** None. Source revisions are pinned in the findings and sources sections.  
**Method:** Public AOSP documentation review plus read-only Gitiles branch/file inspection; no kernel build or device access.

On 2026-12-05, Git 2.54.0 ran:

```sh
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/system/libvintf refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/kernel/configs refs/heads/android17-qpr2-release
```

The commands returned `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`, `4bb656a28cd971ec7577415d5b473624f9443075`, and `0fa04baabcdbb9583a8441936679932a81b325de`, respectively.

## Question and result

Does current official Android 17 kernel and VINTF evidence support retaining this vendor kernel? The checked QPR2 system-matrix source has no FCM 4. E184 finds no FCM 4 product or system_ext matrix in the standard `aosp_arm64` source chain, but a device-specific product or system_ext source could add one. The MLR-W09 product inputs are unavailable, so the complete target-FCM gate is unresolved. Separately, Android's common-kernel table marks Android 12/13 5.10 branches unsupported in Android 17 QPR1 and later. That table concerns common/GKI branches; Huawei's kernel is a plain non-GKI `5.10.43`. The reviewed sources do not support a compatibility claim, but they do not prove that this vendor kernel cannot boot or run Android 17.

## Verified source and device facts

- **External:** The Android common-kernel compatibility table lists `android17-6.18`, `android16-6.12`, `android15-6.6`, `android14-6.1`, `android14-5.15`, `android13-5.15`, and 5.10 branches with an explicit note that Android 12/13 5.10 are not supported in Android 17 QPR1 or later. The table describes common/GKI branches; Huawei's non-GKI kernel is not identified as one of those branches.
- **Observed:** E163 records the device's release as plain `5.10.43`, not a recognized GKI release suffix, and device-manifest target level 4 with no kernel FCM declaration.
- **Observed:** The official QPR2 `system/libvintf` `Level.h` at `4bb656a28cd971ec7577415d5b473624f9443075` maps FCM levels 4/5/6 to Q/R/S and later levels to 7, 8, 202404, 202504, 202604 and 202704. The QPR2 `hardware/interfaces` compatibility-matrix directory at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` contains matrix files for 7, 8, 202404, 202504, 202604 and 202704; it contains no matrix 4, 5 or 6. E184 traces the standard generic product path: it emits no product matrix without product-specific input and includes no default system_ext matrix. A custom product or system_ext source could supply an explicit FCM 4 matrix, so the complete MLR-W09 matrix set remains unknown.
- **External:** AOSP's FCM lifecycle documentation says a framework release can work with target FCM versions in its supported set, and that devices whose target level is outside that set cannot upgrade to the release.
- **Correction:** The research memo's “current plus six previous” count was inaccurate. The branch directory listing, not that count, is the evidence used here. It lists no matrix file for level 4; whether every source-directory matrix is installed in the release image remains unverified.
- **Correction:** E179 traces the QPR2 Android 17 system-matrix dependency and VTS path. FCM 7 attaches `kernel_config_t_5.10` with `minlts=5.10.107`; it does not attach the retained S/5.10 profile. E179 also records that the same ten enabled settings are present in T/5.10 source and compares them with E163's sanitized config results. No generated product matrix or VTS result was produced. The empty `c/android-6.18/android-base.config` remains insufficient evidence of that profile's full requirements.
- **Observed:** E163's Android 12 kernel-inclusive check could not evaluate config requirements because kernel FCM was unspecified. This is not an Android 17 kernel result.

## Interpretation

- **Inference:** The published QPR2 system-matrix set and standard generic product path do not provide FCM 4 by default. This is an upgrade concern under AOSP's documented FCM model. The target product's custom system_ext and product matrix inputs are unknown, so this source review cannot establish the complete FCM result. The common-kernel table does not support Android 12/13 5.10 ACK branches for Android 17 QPR1 or later, but neither source conclusively classifies Huawei's non-GKI 5.10.43 kernel.
- **Unknown:** Whether QPR2 can operate with a custom non-GKI Huawei 5.10 kernel outside the tested ACK/GKI support matrix; whether vendor code, kernel interfaces or user-space drivers can be adapted; whether a vendor-side target-FCM change could be made safely and pass all required checks.
- **Not tested:** Android 17 kernel build, device kernel config against QPR2-generated requirements, boot, VTS/CTS, or any device state change.

**Goal status:** Incomplete. The reviewed source does not support a claim that the existing kernel and framework combination is compatible. The complete device-specific FCM matrix set, formal VTS result, and feasibility of a modified non-GKI framework/kernel/vendor combination remain unknown.

**Evidence maturity:** Official documentation plus pinned source tree metadata; no Android 17 build or runtime check.  
**Technical impact:** The current kernel/FCM combination cannot be represented as supported by the reviewed Android 17 policy sources. Technical behavior of a custom non-GKI system remains unknown.

**Contributor:** Claude Haiku 5.5 research sub-agent; parent verified QPR2 FCM enum/matrix listing and branch revisions.  
**Independent review:** Initial review by Claude Haiku 5.5 xhigh corrected the FCM count and emphasized that ACK/GKI branch policy does not classify the non-GKI Huawei kernel. Corrections applied; no re-review after edits. **Human validation:** Not recorded.  
**Privacy and license:** Public documentation/source and existing sanitized E163 evidence only; no new device access or binary download.

**Next actionable task:** Keep the kernel conclusion conditional until the complete MLR-W09 product/system_ext matrix inputs and attributable validation set are available. No Android 17 framework/provider output set with terms for formal checking is available for this task.

## Sources

- [Android common kernels](https://source.android.com/docs/core/architecture/kernel/android-common), accessed 2026-12-05.
- [FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
- [QPR2 `system/libvintf` at `4bb656a28cd971ec7577415d5b473624f9443075`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/).
- [QPR2 `hardware/interfaces` at `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356`](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/).
- [QPR2 `kernel/configs` at `0fa04baabcdbb9583a8441936679932a81b325de`](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/).
- [E005: MLR-W09 VINTF matrices](2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).
- [E061: MLR-W09 first API level](2026-12-03-mlr-w09-launch-api-level.md).
- [E163: Android 12 kernel-inclusive VINTF result](2026-12-04-g016-kernel-inclusive-vintf.md).
- [E168: Android 17 QPR2 VINTF assessment](2026-12-05-g049-android17-vintf-assessment.md).
- [E179: QPR2 kernel matrix inputs and VTS check path](2026-12-05-g050-qpr2-kernel-matrix-vts-path.md).
- [E184: QPR2 product and system_ext matrix paths](2026-12-05-g049-qpr2-product-systemext-matrix-path.md).
