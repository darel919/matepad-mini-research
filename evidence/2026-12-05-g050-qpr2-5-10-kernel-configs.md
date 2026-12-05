# E173: QPR2 kernel configuration requirements for the Android 12 5.10 baseline

**Evidence date:** 2026-12-05  
**Goal:** G050, compare retained Android 12 kernel requirements with the current QPR2 kernel-config source for the MLR-W09's plain Linux 5.10.43 kernel.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), first API level 31, target FCM 4, VNDK 31.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E061 records first API level 31; E163 records the live and candidate kernel-config checks; E168 records the absence of a QPR2 FCM 4 matrix; E169 summarizes Android 17 kernel policy.  
**Method:** Read-only inspection of the pinned QPR2 `kernel/configs` source and comparison with E163's sanitized config findings. The source files were fetched through Gitiles, decoded in memory and hashed. No config was changed and no device was accessed.

On 2026-12-05, `git ls-remote https://android.googlesource.com/kernel/configs refs/heads/android17-qpr2-release` returned `0fa04baabcdbb9583a8441936679932a81b325de`.

| Source file | Bytes | SHA-256 |
|---|---:|---|
| `README.md` | 9,487 | `9c7235ac0d14b2c6b0a8a1eb03be47e91581865b9a472cbf1892ac8e5ec54756` |
| `s/android-5.10/android-base.config` | 6,192 | `26ea5c3c19e3547e8d1a74415c60e6ab2678230488d26baeb8aa9f07f905676f` |
| `s/android-5.10/android-base-conditional.xml` | 3,867 | `085c6d9696a455fe8c3f13bb84f0c25b649f12a313b5b74fb53c3622590d4bf4` |
| `c/android-6.18/android-base.config` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `c/android-6.18/android-base-conditional.xml` | 27 | `f8b0d57b9ec451bc115b032b1aa58b1c901bb8f8d8d8f0c2794e475e7d1331b4` |
| `hardware/interfaces/compatibility_matrices/Android.bp` | 4,663 | `f70b9dfae474513e87cb0060f216598438b5f23be2951ee3db03390f45752f4b` |

## Findings

- **Observed:** The QPR2 kernel-config tree retains both `s/android-5.10` and `c/android-6.18`. The S/5.10 `Android.bp` defines the `kernel_config_s_5.10` module with the base and conditional files above. Its base config contains 240 `CONFIG_` assignments and its conditional source sets `minlts="5.10.43"`.
- **Observed:** The QPR2 S/5.10 base config requires `CONFIG_ANDROID_BINDERFS=y`, `CONFIG_BPF_JIT=y`, `CONFIG_TRACE_GPU_MEM=y`, `CONFIG_VETH=y` and `CONFIG_STACKPROTECTOR_STRONG=y`. Its ARM64 conditional requires `CONFIG_ARM64_SW_TTBR0_PAN=y`, `CONFIG_SHADOW_CALL_STACK=y`, `CONFIG_BPF_JIT_ALWAYS_ON=y` and `CONFIG_KFENCE=y`. The EXT4 conditional requires `CONFIG_EXT4_FS_POSIX_ACL=y` when `CONFIG_EXT4_FS=y`.
- **Observed:** E163 records both the live and candidate config as missing the enabled values for the first nine settings in the preceding list. The live config has `CONFIG_STACKPROTECTOR_STRONG=y`; the E163 candidate config does not. The applicable ARM64 and EXT4 conditions were active in E163's analysis.

| Setting | QPR2 S/5.10 source | E163 live config | E163 candidate config |
|---|---|---|---|
| `CONFIG_ANDROID_BINDERFS=y` | Base | Missing enabled value | Missing enabled value |
| `CONFIG_BPF_JIT=y` | Base | Missing enabled value | Missing enabled value |
| `CONFIG_TRACE_GPU_MEM=y` | Base | Missing enabled value | Missing enabled value |
| `CONFIG_VETH=y` | Base | Missing enabled value | Missing enabled value |
| `CONFIG_ARM64_SW_TTBR0_PAN=y` | ARM64 conditional | Missing enabled value | Missing enabled value |
| `CONFIG_SHADOW_CALL_STACK=y` | ARM64 conditional | Missing enabled value | Missing enabled value |
| `CONFIG_BPF_JIT_ALWAYS_ON=y` | ARM64 conditional | Missing enabled value | Missing enabled value |
| `CONFIG_KFENCE=y` | ARM64 conditional | Missing enabled value | Missing enabled value |
| `CONFIG_EXT4_FS_POSIX_ACL=y` | Conditional when `CONFIG_EXT4_FS=y` | Missing enabled value | Missing enabled value |
| `CONFIG_STACKPROTECTOR_STRONG=y` | Base | Present | Missing enabled value |

- **Inference:** The recorded kernel release `5.10.43` meets the QPR2 S/5.10 fragment's minimum LTS value, but the E163 live and candidate configs do not satisfy the compared QPR2 settings. This is a static comparison with E163 inputs, not a QPR2 `checkvintf` result.
- **Observed:** The QPR2 C/6.18 directory uses an empty base config and a conditional containing only `<kernel minlts="6.18.0" />`. Its Soong rule selects those files for the C/6.18 kernel-config module. This is a requirement for that kernel-config branch; it does not establish a universal 6.18 floor for Huawei's non-GKI 5.10.43 kernel.
- **Correction:** The source-only comparison above identifies settings present in the S/5.10 config, but it did not establish that QPR2 VTS selects that module for this device. E179 traces the actual QPR2 system-matrix dependency: FCM 7 attaches `kernel_config_t_5.10`, whose `minlts` is 5.10.107. The same ten settings occur in that T/5.10 profile. The QPR2 matrix generator passes the declared config module output into `assemble_vintf`, and VTS checks runtime kernel information against the generated framework matrix. No product-generated matrix or VTS result was observed.
- **Observed:** QPR2 `hardware/interfaces/compatibility_matrices/Android.bp` lists matrices 7, 8, 202404, 202504 and 202604 for the Android 17 system-matrix set; the Android 18 set adds 202704. Neither set includes matrices 4, 5 or 6, and the QPR2 framework matrix modules do not reference `kernel_config_s_5.10`. The nine-setting comparison above describes the retained Android 12 launch config, not a confirmed QPR2 generated-matrix requirement.
- **Observed:** The pinned QPR2 `kernel/configs/README.md` distinguishes `android-base.config`, whose settings are required for Android to function, from `android-recommended.config`, which adds settings but is not required. The README says base settings are checked by VTS and at boot, and older config profiles are retained for upgrades with test selection based on launch level. That general guidance does not select S/5.10 for QPR2 Android 17 `KernelCompatibility`: E179 traces the explicit system-matrix dependency to T/5.10 and finds no FCM 4 matrix. No generated product matrix was observed.
- **External:** The Android 17 CDD requires a configurable syscall-filtering mechanism (C-0-6), kernel stack-buffer-overflow protection (C-0-7), strict kernel memory protections (C-0-8), SELinux (C-1-1), and additional protections under API-level or hardware-vulnerability conditions. E061 records first API level 31, so the CDD's API-28-or-higher clauses are in scope. The CDD gives implementation examples; a config-symbol comparison alone does not establish behavioral compliance.
- **External:** The CDD labels kernel CFI/SCS and production memory-error detection such as KFENCE as strongly recommended, not MUST requirements. The QPR2 T/5.10 profile includes `CONFIG_SHADOW_CALL_STACK` and `CONFIG_KFENCE`; their presence in that profile is a separate source-config check and should not be described as a CDD MUST.
- **Observed:** E163 records `CONFIG_STACKPROTECTOR_STRONG=y` in the retained live config and `CONFIG_SECURITY_SELINUX=y` in E004. These values do not by themselves verify every CDD security clause, including SELinux enforcing behavior, strict memory-protection behavior, hardware PAN/PXN alternatives, or vulnerability-dependent mitigations. E163 reports `CONFIG_ARM64_SW_TTBR0_PAN` missing, but the CDD permits hardware PAN/PXN or equivalent implementations, so that symbol's absence alone is not a CDD failure.
- **External:** The DMA-BUF heaps guidance is explicitly for 5.4 kernels and is marked deprecated; it does not establish a universal Android 17 `CONFIG_DMABUF_HEAPS` requirement. The optional secure-heap discussion is scoped to that guidance and is not used as an Android 17 kernel verdict.
- **Unknown:** The generated system, system_ext and product framework matrices for a concrete QPR2 product; the effective release-flag selection; the formal VTS/checkvintf result; and whether a corrected non-GKI kernel could boot and pass the required checks. E179 traces the source-level VTS path, but no generated output or test result was available.
- **External:** Android's common-kernel table says Android 12/13 common 5.10 branches are unsupported starting with Android 17 QPR1. E163 identifies Huawei's kernel as a plain non-GKI `5.10.43` release, so that common/GKI branch statement does not classify this kernel.
- **Not tested:** A QPR2 formal kernel-inclusive VINTF run, the generated kernel compatibility matrix, VTS, kernel rebuild, boot, or device behavior.

## Result and limits

The recorded release meets the retained S/5.10 fragment's `5.10.43` minimum, but that module is not attached to the checked Android 17 system matrix. E163's live and candidate inputs lack nine enabled settings that also appear in QPR2's attached T/5.10 profile; the candidate additionally lacks `CONFIG_STACKPROTECTOR_STRONG=y`. The T/5.10 profile's `5.10.107` minimum is above the recorded `5.10.43`. E179 traces the source and VTS path, but the complete generated matrix is unavailable, so this is not a formal QPR2 kernel result. These findings do not prove the kernel cannot boot Android 17.

The separate framework FCM gate remains: E168 finds no FCM 4 framework matrix in the checked QPR2 source set, and E163 records no kernel FCM declaration for this device. Those facts prevent a formal QPR2 kernel-inclusive verdict from this evidence.

**Goal status:** Incomplete. The QPR2 source-level matrix dependency and retained config gaps are identified; the effective product matrix, formal VTS result and feasibility of a corrected non-GKI kernel remain unknown.  
**Evidence maturity:** Pinned source/config comparison; no Android 17 build, VTS or runtime validation.  
**Contributor:** GPT-6 Luna, continuing the Wave 1 parent research.  
**Independent review:** GPT-6 Luna xhigh reviewed E173 alongside the E179 source trace, identified stale launch-level-selection wording and a stale next task, and passed a follow-up after those lines were corrected. A second GPT-6 Luna xhigh review verified the CDD MUST/recommendation distinction and PAN-equivalent wording; no further correction was requested.
**Privacy and license:** Public AOSP source and existing sanitized E163 results only. No host hardware details, raw config, device access or binaries were added.

**Next actionable task:** Keep the kernel conclusion at the source-inference level until complete generated framework matrices with terms permitting this OS-feasibility check are available; then evaluate them with the pinned VTS/checkvintf path against attributable device metadata.

## Sources

- [QPR2 `kernel/configs` README](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/README.md), especially the config storage and VTS sections.
- [QPR2 kernel-config requirement distinctions](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/README.md#L27-L30) and [base-profile testing/upgrade guidance](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/README.md#L85-L102).
- [QPR2 S/5.10 `Android.bp`](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/s/android-5.10/Android.bp).
- [QPR2 S/5.10 base config](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/s/android-5.10/android-base.config).
- [QPR2 S/5.10 conditional requirements](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/s/android-5.10/android-base-conditional.xml).
- [QPR2 C/6.18 `Android.bp`](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/c/android-6.18/Android.bp).
- [QPR2 C/6.18 conditional requirements](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/c/android-6.18/android-base-conditional.xml).
- [QPR2 framework matrix build declarations](https://android.googlesource.com/platform/hardware/interfaces/+/ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356/compatibility_matrices/Android.bp), which identify kernel-config modules attached to each matrix.
- [E179: QPR2 kernel matrix inputs and VTS check path](2026-12-05-g050-qpr2-kernel-matrix-vts-path.md).
- [Android common kernels](https://source.android.com/docs/core/architecture/kernel/android-common), accessed 2026-12-05.
- [Android 17 CDD kernel security requirements](https://source.android.com/docs/compatibility/17/android-17-cdd#L6621-L6649), accessed 2026-12-05.
- [DMA-BUF heaps guidance, scoped to 5.4 kernels](https://source.android.com/docs/core/architecture/kernel/dma-buf-heaps#L99-L107), accessed 2026-12-05.
- [E061: MLR-W09 first API level](2026-12-03-mlr-w09-launch-api-level.md).
- [E163: Android 12 kernel-inclusive VINTF result](2026-12-04-g016-kernel-inclusive-vintf.md).
- [E168: Android 17 QPR2 VINTF assessment](2026-12-05-g049-android17-vintf-assessment.md).
- [E169: Android 17 kernel feasibility](2026-12-05-g050-android17-kernel-feasibility.md).
