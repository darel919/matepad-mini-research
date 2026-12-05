# E179: QPR2 kernel matrix inputs and VTS check path

**Evidence date:** 2026-12-05  
**Goal:** G050, identify which 5.10 kernel profile the Android 17 QPR2 source attaches to its framework matrix and how VTS checks it.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, target FCM 4, VNDK 31, Linux 5.10.43.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Question and scope

Does the QPR2 system-matrix build select the retained S/5.10 requirements for this device, and does the VTS source check the running kernel against that generated matrix?

This is a pinned source trace with comparison to E163's sanitized device values. It does not use a GSI, compiled Android 17 framework/provider output, raw device dump, or new device query. The only E163 facts used here are the device's target FCM, kernel release, missing kernel-FCM declaration, and summarized live/candidate config results; its image-derived compatibility verdict is not used.

## Source pins and hashes

On 2026-12-05, `git ls-remote` returned `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` for `platform/hardware/interfaces` `android17-qpr2-release` and `0fa04baabcdbb9583a8441936679932a81b325de` for `kernel/configs` `android17-qpr2-release`. The QPR2 `system/libvintf` pin is `4bb656a28cd971ec7577415d5b473624f9443075` (E176). The VTS tag query returned annotated tag `android-vts-17.2_r1` at `b178dd762bf8383c0edaccdc0e1634fd8881890a`, peeled to `d1a12d6f63dfcd2412ac93ad7c8b61a9849f9f28`.

Gitiles `?format=TEXT` responses were base64-decoded in memory; the source hashes are:

| Source | Bytes | SHA-256 |
|---|---:|---|
| `hardware/interfaces/compatibility_matrices/Android.bp` | 4,663 | `f70b9dfae474513e87cb0060f216598438b5f23be2951ee3db03390f45752f4b` |
| `hardware/interfaces/compatibility_matrices/build/vintf_compatibility_matrix.go` | 11,611 | `b6f4c1d82f78262f539469591fc73fc626a19f556743f5c82b2a3913b2ce3166` |
| `hardware/interfaces/compatibility_matrices/compatibility_matrix.7.xml` | 25,335 | `6daceb6e6e9ee797d83a3e99dde782d4963ba2b38ed5422e21dc9fb078fbbe7b` |
| `kernel/configs/t/android-5.10/Android.bp` | 869 | `0fe571e23e0a99673ddd5e1104c91733ac0413a3f6126968c4d4fda1f3ba220a` |
| `kernel/configs/t/android-5.10/android-base.config` | 6,500 | `1299f2a7f997995eedd1597f064d70788b721ce58325ecf44f8ecec1aa5264b1` |
| `kernel/configs/t/android-5.10/android-base-conditional.xml` | 4,513 | `717adfbbc09f1546a4f69ce158efbea2c654f42ec1914e1052616c28235a3025` |
| `system/libvintf/VintfObject.cpp` | 59,703 | `3dbca2437abe52a477c108ce89d1070343e0e4e85efe0fc2cca579558ab74162` |
| `system/libvintf/KernelInfo.cpp` | 11,489 | `29be0458d9cb8a772ed946e90279a98f7d4adf7981bddebb29c7b22fcd662143` |
| `system/libvintf/CompatibilityMatrix.cpp` | 19,617 | `13f43016a7540ce886ca2b281fbadd770a41e99a3df803ac2b1894c30a1264dc` |
| `test/vts-testcase/hal/treble/vintf/SystemVendorTest.cpp` | 7,734 | `e4592f2a23caf8c8df1a1a6115fa2126f12de0131e22cd31739f033a675519ad` |
| `test/vts-testcase/hal/treble/vintf/Android.bp` | 4,324 | `69291d2ef340ad2a3776a1be2b18222a3f941b2628f9cc797a48e02ce9e671ea` |

## Findings

- **Observed:** QPR2 `hardware/interfaces/compatibility_matrices/Android.bp` defines the Android 17 system-matrix set with FCM 7, 8, 202404, 202504 and 202604. It contains no FCM 4–6 system matrix dependency. The `framework_compatibility_matrix.7.xml` module attaches `kernel_config_t_5.10` and `kernel_config_t_5.15`; it does not attach `kernel_config_s_5.10`. The release-flag branch can select an Android 18 set instead; the product build's flag value and generated output were not observed.
- **Observed:** QPR2 `kernel/configs/t/android-5.10/Android.bp` defines `kernel_config_t_5.10`. Its conditional metadata sets `minlts="5.10.107"`. The config source contains the same ten enabled settings listed in E173's table: `CONFIG_ANDROID_BINDERFS`, `CONFIG_BPF_JIT`, `CONFIG_TRACE_GPU_MEM`, `CONFIG_VETH`, `CONFIG_ARM64_SW_TTBR0_PAN`, `CONFIG_SHADOW_CALL_STACK`, `CONFIG_BPF_JIT_ALWAYS_ON`, `CONFIG_KFENCE`, `CONFIG_EXT4_FS_POSIX_ACL`, and `CONFIG_STACKPROTECTOR_STRONG`. The first four and stack protector are in the base config; the ARM64 and EXT4-specific entries are conditional.
- **Observed:** E163's sanitized comparison records nine of those settings as missing their enabled values from both live and candidate kernel configs. It records `CONFIG_STACKPROTECTOR_STRONG=y` in the live config and missing from the candidate. E163 reports the ARM64 and EXT4 conditions as active. This is a comparison of retained device evidence, not a new kernel read.
- **Observed:** `vintf_compatibility_matrix.go` adds each declared kernel-config module's generated output to the matrix inputs, passes those inputs to `assemble_vintf`, and installs the assembled matrix under `etc/vintf` (lines 103–106, 177–186, 241–259). This establishes the source build path, not a product-generated matrix.
- **Observed:** VTS 17.2's `SystemVendorTest.KernelCompatibility` gets `VintfObject::GetFrameworkCompatibilityMatrix()` and `GetRuntimeInfo()`, then calls `runtime_info->checkCompatibility()` with kernel checks enabled (lines 94–105). The VTS Android.bp includes `SystemVendorTest.cpp` in `vts_treble_vintf_framework_test` (lines 139–154).
- **Observed:** QPR2 `VintfObject` gathers framework matrices from system, system_ext and product paths and combines them using the device manifest level (lines 181–253 and 613–664). `CompatibilityMatrix::combine` includes higher-level matrices as optional HAL requirements while `addAllAsOptional` still adds their kernel requirements (lines 336–387 and 423–433). `KernelInfo::matchKernelVersion` requires the same `x.y` kernel family and a revision at least the matrix minimum (lines 71–73). For an unspecified kernel FCM level, the source rejects a first matching kernel matrix level R or later (lines 142–164).
- **Inference:** The recorded 5.10.43 release is below the QPR2 FCM 7 T/5.10 `minlts` of 5.10.107. If that is the earliest applicable 5.10 entry in the completed framework matrix, the pinned kernel matcher cannot accept 5.10.43. The nine live/candidate config gaps also overlap the T/5.10 profile's requirements.
- **Inference:** Because E163 records target FCM 4 and no kernel FCM level, and the checked QPR2 system set begins at FCM 7, the pinned `KernelInfo` path appears to reject the first FCM 7-or-later 5.10 requirement when its unspecified-kernel-level branch is used. The complete system_ext/product matrix output is unknown, so this is not a formal VTS result.

## Correction to E173 and limits

E173 correctly records that QPR2 retains the S/5.10 config files and that its nine named config gaps are present in that source profile. The source trace here corrects their interpretation: the QPR2 Android 17 system matrix attaches T/5.10, not S/5.10. The same ten settings occur in T/5.10, but the T profile has a later `minlts` of 5.10.107. Therefore the S/5.10 comparison alone did not establish QPR2 VTS applicability; the matrix dependency and generated output path determine it.

The checked source does not establish the exact release-flag selection, complete installed system/system_ext/product matrix set, or final generated kernel metadata. No VTS, `checkvintf`, kernel build, or runtime command was run. A source-level requirement gap does not prove Android cannot boot or that a custom non-GKI kernel cannot be adapted.

## Reproduction

Tools: Git 2.54.0, curl 8.7.1, and Python 3.14.4 standard library. The branch and tag queries exited 0. Gitiles text responses were fetched with curl, decoded in memory, and hashed; all checked files matched the hashes above. No raw output or private input was written.

```sh
git ls-remote https://android.googlesource.com/platform/hardware/interfaces refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/kernel/configs refs/heads/android17-qpr2-release
git ls-remote https://android.googlesource.com/platform/test/vts-testcase/hal \
  'refs/tags/android-vts-17.2_r1' 'refs/tags/android-vts-17.2_r1^{}'
curl -fsSL 'https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp?format=TEXT' \
  | base64 --decode | shasum -a 256
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base-conditional.xml?format=TEXT' \
  | base64 --decode | shasum -a 256
```

The ten config names were checked against the pinned base config and conditional XML; the retained device-side status comes only from E163's sanitized summary. Source behavior is cited by pinned file and line range above.

**Result:** The QPR2 source build path does not support a passing-kernel claim for the retained 5.10.43 inputs: its FCM 7 system matrix selects T/5.10 with minimum 5.10.107, and the retained configs miss settings in that profile. Because the device declares FCM 4, the checked system-matrix set lacks that level, and complete generated matrix outputs are unavailable, this remains a source-based feasibility blocker rather than a formal VTS verdict or proof of boot failure.

**Goal status:** G050 remains incomplete; source-level kernel requirements and retained config gaps are identified, but no generated framework matrix or device VTS result exists.  
**Evidence maturity:** Pinned source trace plus sanitized existing device evidence; no Android 17 build or runtime validation.  
**Contributor:** GPT-6 Luna xhigh. **Independent review:** GPT-6 Luna xhigh verified the FCM 7 T/5.10 attachment, minimum version, VTS path and conditional conclusion. The reviewer flagged the `CompatibilityMatrix.cpp` byte count and stale E173 wording; both were corrected and the follow-up passed. **Human validation:** Not recorded.  
**Privacy and license:** Public AOSP source and existing sanitized E163 summaries only. No host details, raw config, GSI artifact, provider binary or new device access was used.

## Sources

- [QPR2 framework matrix build declarations](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp#L32-L105).
- [QPR2 FCM 7 source matrix](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/compatibility_matrix.7.xml).
- [QPR2 matrix generator](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/build/vintf_compatibility_matrix.go#L103-L106), including input/install handling at lines 177–186 and 241–259.
- [QPR2 T/5.10 module](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/Android.bp), [base config](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base.config), and [conditional metadata](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base-conditional.xml#L1).
- [QPR2 libvintf `VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L181-L253), [`CompatibilityMatrix.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/CompatibilityMatrix.cpp#L336-L433), and [`KernelInfo.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/KernelInfo.cpp#L71-L164).
- [VTS 17.2 `SystemVendorTest.cpp`](https://android.googlesource.com/platform/test/vts-testcase/hal/+/d1a12d6f63dfcd2412ac93ad7c8b61a9849f9f28/treble/vintf/SystemVendorTest.cpp#L84-L105) and [VTS module declaration](https://android.googlesource.com/platform/test/vts-testcase/hal/+/d1a12d6f63dfcd2412ac93ad7c8b61a9849f9f28/treble/vintf/Android.bp#L139-L154).
- [E163: sanitized live/candidate kernel comparison](2026-12-04-g016-kernel-inclusive-vintf.md), [E173: S/5.10 source comparison](2026-12-05-g050-qpr2-5-10-kernel-configs.md), [E168: QPR2 FCM 4 source gate](2026-12-05-g049-android17-vintf-assessment.md), and [E177: FCM 4 source availability](2026-12-05-g049-cross-version-fcm4-source-survey.md).
