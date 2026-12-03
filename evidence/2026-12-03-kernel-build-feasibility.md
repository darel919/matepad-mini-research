# E104: MLR-W09 kernel build feasibility

**Capture date:** 2026-12-03

**Goal:** G008, compile a candidate kernel artifact without deploying it.

**Research question:** Does the checksum-verified MLR-W09 source archive provide one coherent, reproducible kernel-only build recipe for this host?

**Scope:** Streamed the official archive directly to inspect its README files, kernel Makefile and build configs. Re-read E003, E037, E039, E041, E062, E069 and E085. No archive member was extracted or executed, no compiler was downloaded, and no build or device operation was attempted.

**Tools:** Python 3.14.4 standard library, `file`, Docker Desktop, browser-backed primary-source review. Collector: Codex agent (GPT-6-luna, max). A separate GPT-6-luna (max) agent reviewed the build path; no human review was recorded.

## Findings

**Observed:** The archive SHA-256 matches E085: `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. E085 records 61 case-fold collision groups and mismatches in the existing APFS extraction; that tree cannot represent every archived path. Do not build from it.

**Observed:** The archive presents conflicting build instructions:

| Input | Toolchain or setting | Image declaration |
|---|---|---|
| `README_Kernel.txt` | Android GCC `aarch64-linux-android-4.9` and Clang `r353983c` | `Image.gz` |
| `README_Version.txt` | No toolchain pin | `zImage` |
| `kernel/Makefile` default branch | `LLVM=1`, `LLVM_IAS=1`, and Clang path `clang-r416183b1`; CFI, ThinLTO and BiSheng conditions select other paths | Adds the configured ARM64 default target |
| `kernel/build.config.common` | `BRANCH=android12-5.10`, Clang `r416183b`, `HERMETIC_TOOLCHAIN=1` | Generic Android kernel build config |
| `kernel/build.config.aarch64` | `LLVM_IAS=1`, `CROSS_COMPILE=aarch64-linux-gnu-`, `CROSS_COMPILE_COMPAT=arm-linux-gnueabi-` | `Image` and modules |

The package has no `build.config.charlotte` or `kernel/build/` wrapper directory. The Makefile expects Linux LZ4 at `tools/open_source/lz4/lz4-1.9.4`, which is absent at that path. The defconfig selects `Image.lz4` for the ARM64 `all` target; the Makefile separately declares `Image.gz` as `KBUILD_IMAGE`, and the inspected target list has no `zImage` target ([E039](2026-12-03-huawei-arm64-image-targets.md)). E041 found no selected vendor/external packaging reference that identifies the image consumed by Huawei's boot-image build.

**External:** AOSP's Android 12 release branch contains a `clang-r416183b1` directory, while the Android Clang README identifies `clang-r353983c` as Android Q and lists `clang-r416183b` for Android S. The AOSP GCC prebuilt repository also contains `aarch64-linux-android-4.9`. These public entries confirm the named prebuilts exist, but do not resolve which compiler Huawei intended for this archive. Accessed 2026-12-03: [Android 12 Clang README](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/refs/heads/android12-release/README.md), [Android 12 `clang-r416183b1` tree](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/refs/heads/android12-release/clang-r416183b1/), [Clang prebuilt version list](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/master/README.md), and [AOSP GCC prebuilts](https://android.googlesource.com/platform/prebuilts/gcc/linux-x86/).

**Observed:** A current host check reports macOS ARM64 with 15.67 GiB free on the host filesystem. Docker provides a Linux ARM64 environment with two CPUs and about 3.8 GiB RAM; its available VM disk space was not measured. E100's Linux/amd64 checker container proves that one ordinary host tool ran under emulation, not that the compiler or kernel build will run within these limits.

**Inference:** The kernel Makefile's default branch plus `build.config.aarch64` suggests a candidate kernel-only path: use a case-sensitive Linux workspace, select `merge_charlotte_defconfig`, stage the Linux Clang and cross-tools, then request `Image.lz4` in a separate output directory. This is not a reproducible recipe yet because the compiler revisions disagree, required cross-tool versions and Linux LZ4 are not pinned, Docker storage is unknown, and the README image names do not match the ARM64 target rules.

**Unknown:** Which toolchain configuration corresponds to the published firmware; whether this archive matches `.118`; the cross-binutils and LZ4 revisions; the actual boot packaging input; and the license/redistribution terms for every included source component.

**Not tested:** Compiler download or execution, extraction into a fresh Linux filesystem, configuration, compilation, image assembly, candidate image hash, boot authorization or device changes.

**Status:** G008 remains open. No candidate kernel artifact has been compiled.

**Next:** Pin the intended compiler and cross-tools from the source, verify Docker's available disk, and use a fresh case-sensitive Linux workspace. Keep the original extraction untouched and do not package or deploy the candidate.
