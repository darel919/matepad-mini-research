# E180: Android 17 kernel interface requirements and retained device evidence

- **Evidence date:** 2026-12-05
- **Goal:** G050, inventory Android 17 kernel interfaces and distinguish CDD requirements, platform guidance, QPR2 config-profile entries, and unknown device state.
- **Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), first API level 31, target FCM 4, Linux 5.10.43.
- **Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Scope and source identity

This is an offline source assessment using pinned QPR2 kernel-config sources, Android 17 documentation, the retained Huawei source package, and existing sanitized E004/E061/E163 evidence. No device query, kernel build, GSI, framework/provider output, private device config, or runtime test was used.

On 2026-12-05, `git ls-remote https://android.googlesource.com/kernel/configs refs/heads/android17-qpr2-release` returned `0fa04baabcdbb9583a8441936679932a81b325de`. The T/5.10 sources fetched from that commit were decoded in memory and hashed:

| File | SHA-256 |
|---|---|
| `t/android-5.10/Android.bp` | `0fe571e23e0a99673ddd5e1104c91733ac0413a3f6126968c4d4fda1f3ba220a` |
| `t/android-5.10/android-base.config` | `1299f2a7f997995eedd1597f064d70788b721ce58325ecf44f8ecec1aa5264b1` |
| `t/android-5.10/android-base-conditional.xml` | `717adfbbc09f1546a4f69ce158efbea2c654f42ec1914e1052616c28235a3025` |

E179 traces QPR2 FCM 7's system-matrix dependency to `kernel_config_t_5.10` with `minlts=5.10.107`. The device declares target FCM 4; no FCM 4 matrix was found in the checked QPR2 `hardware/interfaces` system-matrix set. The complete system_ext/product outputs remain unknown. Therefore T/5.10 is recorded below as a QPR2 source-profile comparison, not as a formal device VTS result or proven effective product matrix.

## Retained Huawei kernel source

E085 identifies the official Huawei MLR-W09 HarmonyOS 4.3.0 source archive by SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. E149 records a byte-for-byte match for its 89,679-file kernel subtree. The archive listing identifies HarmonyOS 4.3.0 but does not establish that the source corresponds to firmware `4.3.0.118(C301E3R1P2)`; that package-to-firmware mapping remains unknown.

The retained source tree's selected files were hashed during this offline review:

| Source file, relative to kernel root | SHA-256 |
|---|---|
| `arch/arm64/configs/merge_charlotte_defconfig` | `299e7fbe1a799bbb4da1d24e0529ac108ffa7ce00a2644039b8d24c34b3c65ba` |
| `drivers/android/Kconfig` | `a0682d9ace11ca5d16ba01ff23ff95a55f6f5442dc7d3aae15f0613a2e53a164` |
| `drivers/android/Makefile` | `89df697bd5f3e3496b1eaa3aa6e564ba5b5f6c295754740caf0d997f1f359816` |
| `drivers/android/binderfs.c` | `9206ae30c6d6b703aa2034237fabb1cc4dda4d61c11033492ddce9902bfcb316` |
| `kernel/cgroup/cgroup.c` | `51f9e2640ede84a3dc5114fdb6d8adc02c6fc56c6a2b29df325e7df67ac0c8c5` |
| `mm/memcontrol.c` | `7b0c47bfe86723a405e1e85c67a30f597792b6bcd1b31ff2fbe0252903bc1b90` |
| `drivers/dma-buf/Makefile` | `3e8f73392696fc3c3c1e1888f8aa5409c31486a5779556ee745a279f84b9e460` |
| `drivers/dma-buf/sync_file.c` | `fac188e6846ecce2d7aca3eee11d3aa4f01c16a54ee3ebea3ef2ff51c271c474` |
| `drivers/dma-buf/heaps/system_heap.c` | `3bab42e19af9308c6a09bddbcedd4dfb560c9611586befcb4b19eeb2d8f1b552` |
| `drivers/staging/android/ion/ion.c` | `075721b8f48cf277be6cafc5967200e9bb131cc15ba59542557e50ecb6347a84` |

These hashes identify selected source inputs, not a kernel build or the running firmware.

At the recorded hashes, `kernel/cgroup/cgroup.c` defines the cgroup2 filesystem type at line 2220 and registers it at line 5896. In `mm/memcontrol.c`, the default hierarchy attaches the memory control files at lines 6694–6766; `memory.swap.max` is defined at line 7665 and the swap files are registered in the default hierarchy at line 7722. This establishes source paths for these controls, subject to a successful build and runtime mount/activation.

## Interface inventory

| Area | Android 17 requirement or guidance | QPR2 T/5.10 source | Retained device evidence and conclusion |
|---|---|---|---|
| Binder | No Binder-specific kernel MUST was identified in the Android 17 CDD kernel section reviewed here. | Base config lists binder devices `binder,hwbinder,vndbinder`, Binder IPC=y and Binderfs=y. Huawei `merge_charlotte_defconfig` enables IPC and the same device list but explicitly disables Binderfs. The Binderfs Kconfig and source implementation are present. | E004 records live Binder IPC enabled. E163 reports that neither retained config used in its comparison has Binderfs enabled. This identifies a source defconfig gap relative to the QPR2 T/5.10 profile, while the implementation can be selected by configuration. It does not establish a runtime Binder failure. |
| Memory limits and cgroups | Android 17 Memory Limiter documentation says Android 17+ devices must support cgroup v2 and its `memory` controller, including `memory.high`, `memory.max`, `memory.swap.max`, per-process cgroup activation, and required file access. The guide also describes PSI and workingset-refault isolation. | QPR2 T/5.10 lists `CONFIG_CGROUPS=y`, `CONFIG_PSI=y`, `CONFIG_SHMEM=y` and `CONFIG_ASHMEM=y`. Huawei `merge_charlotte_defconfig` enables `CONFIG_CGROUPS`, `CONFIG_MEMCG`, `CONFIG_MEMCG_SWAP`, `CONFIG_PSI` and `CONFIG_ASHMEM`. Its cgroup v2 code registers `memory.high`, `memory.max` and `memory.swap.max` in the default hierarchy. | This establishes source-level config and code feasibility for the documented memory controls. E004/E163 do not establish that this defconfig produced firmware `.118`, that cgroup v2 is mounted, or that controllers, per-process activation and required file permissions are enabled at runtime. This is not an observed device failure or success. |
| DMA-BUF and ION | The Android 17 CDD does not specify a DMA-BUF heap config symbol in the reviewed kernel requirements. The DMA-BUF guide is explicitly limited to 5.4 kernels and marked deprecated. Android 17 release notes say ION is no longer supported and vendor code attempting ION use should fail. | Huawei `merge_charlotte_defconfig` enables `CONFIG_DMA_SHARED_BUFFER` and `CONFIG_ION`, and disables `CONFIG_DMABUF_HEAPS`. Generic `system_heap` and ION implementation source is present. The QPR2 T/5.10 base and conditional files contain no `CONFIG_DMABUF_HEAPS*` or `CONFIG_ION` assignment. | E122 records `libion.so` in the stock GLES `DT_NEEDED` list; linkage does not prove the driver calls ION. The source config presents a migration risk if vendor code uses ION. Generic heap code presence is not evidence that the selected config enables or the firmware uses it. E004/E163 do not establish runtime allocator state. |
| Graphics synchronization | AOSP's synchronization guide describes explicit graphics fences as kernel-space and calls for fence-aware drivers and fence parameters to HWC when that path is implemented. It does not define a universal CDD `CONFIG_SYNC_FILE` MUST. | Both QPR2 T/5.10 base config and Huawei `merge_charlotte_defconfig` list `CONFIG_SYNC_FILE=y`; the Huawei source includes `sync_file.c`. | This is positive source/config evidence for the kernel sync-file interface. E004/E163 do not establish that the defconfig produced firmware `.118`, that the running kernel enables `SYNC_FILE`, or that the GPU/display drivers use compatible fences. Runtime graphics synchronization remains unknown. |
| Per-process ZRAM writeback | Android 17 QPR2 documentation describes this as a feature with specific prerequisites: cached-app freezer support and `CONFIG_ZRAM_ANDROID_IOCTL`; dedicated backing storage is strongly recommended for production. | Huawei `merge_charlotte_defconfig` enables ZRAM but disables `CONFIG_ZRAM_WRITEBACK`. A source scan found no `CONFIG_ZRAM_ANDROID_IOCTL`, its per-process writeback ioctl identifiers, or `CONFIG_CACHED_APPS_FREEZER` in the retained source. The QPR2 T/5.10 profile also does not assert these feature settings. | E004/E163 do not establish ZRAM writeback support or backing storage. This is a feature-specific difference; the evidence does not show that the feature is enabled or required for baseline Android 17 operation. |
| Kernel security | Android 17 CDD MUSTs include seccomp-BPF, stack-overflow protection, strict kernel memory protection, API-level-conditional usercopy/PAN-equivalent controls, vulnerability-conditional page-table/branch hardening, and SELinux. CFI/SCS and kernel memory-error detection such as KFENCE are strongly recommended. | Huawei `merge_charlotte_defconfig` enables seccomp/filter, SELinux, strict kernel RWX and hardened usercopy, but disables strong stack protector, SCS and KFENCE. It enables generic ARM64 PAN while SW-PAN is disabled. QPR2 T/5.10 base/conditional lists these protections with launch-level conditions; `CONFIG_CFI_CLANG` is commented out in the conditional XML. | E004 records SELinux enabled; E163 records strong stack protector enabled in the live config but absent in the candidate config. This is direct evidence that the source defconfig differs from the retained live setting. SW-PAN absence alone is not a CDD failure because hardware PAN/PXN or equivalents can satisfy the requirement. The source package does not establish effective firmware `.118` settings, SELinux enforcing state, strict protection behavior or hardware equivalents. |

## Assessment

- **Observed:** The QPR2 T/5.10 profile contains concrete Binder, memory, synchronization, and security settings. E179 establishes that FCM 7 attaches this profile in the checked system-matrix source and that the profile's minimum is 5.10.107; the current device release is 5.10.43 and the target declares FCM 4.
- **Observed:** The retained Huawei source defconfig enables `CGROUPS`, `MEMCG`, and `MEMCG_SWAP`, and its kernel code registers the documented cgroup v2 memory controls. This establishes source-level feasibility for the Memory Limiter interfaces, not runtime activation or a match to firmware `.118`.
- **Observed:** The retained Huawei defconfig explicitly disables Binderfs and generic DMA-BUF heaps, while enabling ION and `SYNC_FILE`. The source includes Binderfs, generic heap, ION and sync-file implementations. These are source/config observations only; E004/E163 remain the evidence for live values.
- **Observed:** The Android 17 release note says ION is unsupported and vendor code attempting ION use should fail. E122 records `libion.so` in the stock GLES dependency list, which establishes a link dependency only. Runtime ION use, generic heap activation and graphics-fence behavior remain unknown. Per-process ZRAM writeback is a feature with separate prerequisites, not a baseline result in this evidence.
- **Inference:** The kernel cannot be called compatible from this evidence. The checked QPR2 system-matrix source lacks FCM 4; FCM 7 attaches a T/5.10 profile whose 5.10.107 minimum and settings are a higher-level source comparison, not a formal requirement for this FCM 4 target. The retained Huawei defconfig has source-profile gaps and the running firmware's memory-controller behavior remains unverified. These findings do not prove the kernel cannot boot or that a custom non-GKI kernel cannot be adapted.
- **Unknown:** Effective system/system_ext/product framework matrices; formal VTS/checkvintf result; cgroup v2 controller and permission state; Binder device nodes; DMA-BUF/ION runtime use; graphics fence implementation; ZRAM writeback configuration; and complete security behavior.
- **Not tested:** Kernel build, source/config modification, device access, VTS/CTS, boot, EGL/Vulkan startup, graphics workloads, or any state change.

## Reproduction and references

The three QPR2 files above were fetched as Gitiles `?format=TEXT`, base64-decoded in memory, and hashed. Git 2.54.0 and curl 8.7.1 were used, as in E179. The config names and absence claims were checked against the pinned base config and conditional XML. The Huawei source tree is tied to the official archive at the package level by E085 and E149; selected files were hashed as shown above. Defconfig values and source code were read as text, and only selected settings and file hashes are recorded. This source package is not confirmed to match firmware `.118`. Device-side state comes only from the sanitized E004/E061/E163 records; no private device config was opened or reproduced. No decoded output was written to the repository.

```sh
git ls-remote https://android.googlesource.com/kernel/configs refs/heads/android17-qpr2-release
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base.config?format=TEXT' | base64 --decode | shasum -a 256
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base-conditional.xml?format=TEXT' | base64 --decode | shasum -a 256
```

- [QPR2 T/5.10 module](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/Android.bp#L20-L25), [base config](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base.config), and [conditional requirements](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/t/android-5.10/android-base-conditional.xml).
- [Android 17 Memory Limiter requirements](https://source.android.com/docs/core/perf/memory-limiter#L71-L94), accessed 2026-12-05.
- [Android 17 QPR2 per-process ZRAM writeback prerequisites](https://source.android.com/docs/core/perf/zram-writeback#L87-L93), accessed 2026-12-05.
- [Android graphics synchronization framework](https://source.android.com/docs/core/graphics/sync#L102-L149), accessed 2026-12-05.
- [Android 17 ION release note](https://source.android.com/docs/whatsnew/android-17-release#L43-L46), accessed 2026-12-05.
- [Deprecated DMA-BUF guide, scoped to 5.4](https://source.android.com/docs/core/architecture/kernel/dma-buf-heaps#L99-L107), accessed 2026-12-05.
- [Android 17 CDD kernel security requirements](https://source.android.com/docs/compatibility/17/android-17-cdd#L6621-L6649), accessed 2026-12-05.
- [E004: selected live kernel config](2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md), [E061: first API level](2026-12-03-mlr-w09-launch-api-level.md), [E122: stock GLES dependencies](2026-12-04-stock-gles-elf-dependency-screen.md), [E163: sanitized kernel comparison](2026-12-04-g016-kernel-inclusive-vintf.md), [E173: QPR2 kernel-config comparison](2026-12-05-g050-qpr2-5-10-kernel-configs.md), and [E179: QPR2 matrix and VTS path](2026-12-05-g050-qpr2-kernel-matrix-vts-path.md).
- [E003: Huawei source-tree kernel inventory](2026-12-02-huawei-source-tree.md), [E085: official source archive provenance](2026-12-03-huawei-opensource-archive-comparison.md), and [E149: archived kernel subtree match](2026-12-04-g008-original-clang-archive-recovery.md).

- **Goal status:** G050 remains incomplete. The inventory identifies relevant QPR2 source-profile entries and Android 17 requirements, but cannot establish a formal matrix/VTS result or the unrecorded device interfaces.
- **Contributor:** GPT-6 Luna and Luna xhigh kernel research sub-agents; parent verified QPR2 source hashes and documentation. A separate kernel source sub-agent inspected the retained Huawei source tree.
- **Independent review:** GPT-6 Luna xhigh verified the QPR2 branch SHA, three QPR2 file hashes, and technical classifications. It requested clarifying that the excluded raw config was private device config; that wording was corrected. A second GPT-6 Luna xhigh review verified the Huawei source additions and other nine selected-file hashes, identified the corrected Binderfs hash above, and requested the cgroup source-line wording now used.
- **Human validation:** Not recorded.
- **Privacy and license:** Pinned AOSP source/documentation, selected hashes and settings from the retained Huawei source archive, and existing sanitized E004/E061/E163/E122 evidence only. No source code or binary was copied. Per-file Huawei source license terms were not re-reviewed in this step. No host details, raw device config, GSI, provider output, new device access or state change was used.
