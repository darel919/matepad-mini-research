# E176: QPR2 libvintf path for a missing target FCM matrix

**Evidence date:** 2026-12-05  
**Goal:** G049, determine how the pinned QPR2 `checkvintf` source handles a device FCM level that has no corresponding framework matrix.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), target FCM 4.  
**Source baseline:** `system/libvintf` commit `4bb656a28cd971ec7577415d5b473624f9443075`; the QPR2 matrix set is documented in E168.

## Question and method

Does the pinned QPR2 checker treat the absence of a framework matrix for the device's declared FCM as a compatibility mismatch, a pass, or a checker error?

This is a read-only inspection of two AOSP C++ source files retrieved through Gitiles and decoded in memory. No GSI artifact, image, executable, device input or runtime result was accessed in this step.

The source bodies were hashed on 2026-12-05:

```sh
curl -fsSL 'https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp?format=TEXT' | base64 -D | shasum -a 256
curl -fsSL 'https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/check_vintf.cpp?format=TEXT' | base64 -D | shasum -a 256
```

Both commands exited 0. `VintfObject.cpp` SHA-256 is `3dbca2437abe52a477c108ce89d1070343e0e4e85efe0fc2cca579558ab74162`; `check_vintf.cpp` SHA-256 is `f646300ffdb732f50d002243d3b7f75b280a3671f9c2d6e7470f3563a3593821`.

## Findings

- **Observed:** E005 records target FCM level 4 for the device. E168 records that QPR2 `hardware/interfaces` has no level 4 matrix source or Android 17 system-matrix build dependency.
- **Observed:** QPR2 `VintfObject::getAllFrameworkMatrixLevels` also scans framework-matrix directories under `system_ext` and `product` (source lines 616–664). E168 does not establish whether a complete product build supplies another target-level matrix from either partition; those outputs were not inspected.
- **Observed:** In QPR2 `VintfObject.cpp`, `checkDeprecation` gets the target level from the device manifest and partitions the collected framework matrix fragments by exact level. If no target matrix remains, the error begins `Cannot find framework matrix at FCM version 4` for this input, then lists the matrices it searched, and the function returns `NAME_NOT_FOUND` (source lines 1013–1050).
- **Observed:** In QPR2 `check_vintf.cpp`, `checkAllFiles` calls `checkDeprecation` after `checkCompatibility`. A deprecation result other than `NO_DEPRECATED_HALS` is accumulated as an error. `SetErrorCode` preserves the first accumulated code; main maps a zero-code incompatibility to `EX_DATAERR`/`INCOMPATIBLE` and a nonzero error to `EX_SOFTWARE` (source lines 367–380, 408–430 and 602–616).
- **Inference:** If the complete framework matrix set loaded by the product contains no exact FCM 4 matrix, the pinned checker code will accumulate a missing-target-matrix error and cannot return a clean `COMPATIBLE` result. Whether the final result is reported as `INCOMPATIBLE` or a checker error depends on earlier `checkCompatibility` results, which cannot be determined without complete framework outputs. This is conditional source behavior, not an observed checker run.

## Limits and status

No QPR2 framework output or complete VINTF input set was available, and no source-built QPR2 `checkvintf` process was run. The formal offline result required by G049 therefore remains unavailable. This source inspection identifies the conditional checker behavior when the full matrix set lacks FCM 4; it does not establish the contents of system_ext/product outputs or evaluate HAL tuples, optionality, AIDL/HIDL compatibility, framework manifests, APEX manifests, kernel requirements or runtime behavior.

**G049 status:** Incomplete. The system-matrix source set lacks FCM 4 and the pinned checker behavior is conditional on the complete matrix set; no formal output from an executable and complete attributable input set exists.

**Privacy and license:** Public AOSP source only. No GSI or other image artifact, device data, private XML or binary was accessed. No device state changed.

**Contributor:** GPT-6 Luna xhigh. **Independent review:** GPT-6 Luna xhigh reviewed the source behavior and requested tighter line ranges for `SetErrorCode` and deprecation accumulation; the citations now cover those lines. **Human validation:** Not recorded.

## Sources

- [QPR2 `VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp), especially lines 617–664 and 1013–1050.
- [QPR2 `check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/check_vintf.cpp), especially lines 367–380, 408–430 and 602–616.
- [E005: MLR-W09 target FCM](2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).
- [E168: QPR2 matrix set and FCM 4 source gate](2026-12-05-g049-android17-vintf-assessment.md).
- [AOSP FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
