# E117: G008 clean artifact rebuild from pinned AOSP Clang

**Capture date:** 2026-12-04

**Goal:** G008, reproduce the candidate kernel artifacts from the public Huawei source without deploying them.

**Research question:** Does a clean build from the checksum-matched Huawei kernel source and an immutable AOSP Clang tree reproduce E107's recorded output hashes?

**Scope:** Re-fetched the current Huawei MLR-W09 HarmonyOS 4.3.0 source archive and the AOSP `clang-r416183b1` subtree at a pinned Gitiles commit. Verified both archive hashes before extracting or running build tools. Extracted only the kernel subtree and Clang prebuilt into a private case-sensitive APFS image. The source and toolchain were mounted read-only. The build ran offline in a fresh output directory in E107's recorded image. No device was queried, and no image was packaged or deployed.

**Participants:** Collector: Codex agent (GPT-6). A separate GPT-6-luna (max) reviewer assessed the alternate-package rebuild and its evidentiary limits. No human validation was recorded.

## Inputs

| Input | Verified value |
|---|---|
| Huawei source archive | 612,454,394 bytes; SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, matching E085. The listing returned the MLR-W09 HarmonyOS 4.3.0 row with displayed size `584.08 MB`. Its linked archive endpoint returned HTTP 200 with Content-Length `612454394`. |
| Extracted kernel tree | 89,679 regular files and 7,981 directories; 1,257,926,916 regular-file bytes. Thirteen case-fold collision groups are preserved on the case-sensitive filesystem. Every extracted file matched its archive member digest. |
| Pinned AOSP Clang tree | Gitiles commit `42276f8be3ab82a9a71957ca4943872498bdcdee`; subtree tree ID `17266c320961f151d880715c07ef963aa2e0b572`. |
| Pinned Clang archive | 446,458,053 bytes; SHA-256 `a30db27307099378f42caddf8e3abc6f40fd58c1c69f458f6eaeec0bf09e3b38`. It contains 5,557 regular files, 380 directories, and 31 non-escaping symlinks. Names are unique and contain no case-fold collisions or traversal paths. Every extracted regular file matched its archive member digest. |
| Clang version | Android Clang 12.0.7 based on `r416183b1`, build 7485623. `manifest_7485623.xml` pins `toolchain/llvm-project` to `c935d99d7cf2016289302412d708641d52d2f7ee`. |
| Docker image | `sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf`, Linux/amd64, matching E107. |

The pinned Clang archive SHA differs from E107's recorded archive SHA `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`. A download from the moving `android12-release` branch resolved to commit `3f17560d9bd078537f29294c2bcf80b591821a09` and SHA-256 `6d8aa55a470e55d310b7288fc9c771a4692b4dafbe480681c31cbfbab636529b`; that archive was not used. At E117 capture, the exact archive from E107 remained unrecovered.

## Toolchain and build environment

| Tool | Version | SHA-256 |
|---|---|---|
| `aarch64-linux-gnu-gcc` | 12.2.0 | `c7b8890354c8ddc0364addfeb8968597e197627bd1e338fb6ed705b578803846` |
| `arm-linux-gnueabi-gcc` | 12.2.0 | `0e4198ebd6250049c0ca133db71e973a8873ed6db41443f497aa2a6590077c9f` |
| `aarch64-linux-gnu-ld.bfd` | Binutils 2.40-2 | `e09a889c78a75e73ed096c9fa28905599e6813298b9ac839d10b02ffa96e7b08` |
| `arm-linux-gnueabi-ld.bfd` | Binutils 2.40-2 | `55cd477aaf049f0a5942016670df64bfaa707c2f679c5d119fd5f35249a59674` |
| `aarch64-linux-gnu-as` | Binutils 2.40-2 | `49b906db048bd4be400bc885e3aed84e778cffa48a426fe5b9716bd80ea88e47` |
| `arm-linux-gnueabi-as` | Binutils 2.40-2 | `52090e053d03511c362617a0e567755fbc9cf2892341f02433c95018bc8448a8` |
| `lz4` | 1.9.4-1 | `d7958b8fa6659cb45852d061dcecd84a897f26a0f98a8b52d787b35db3791dbb` |
| `clang` | Android Clang 12.0.7 | `ae6563787cea688eb98c27c0f82b05c070dc1c9addbf8b07e7fb1946ba885917` |
| `ld.lld` | LLD 12.0.7 | `4098949b56b126cbc4dd7482be490f7baae993530c545459a612d862b0cc48b` |
| GNU Make | 4.3 | `00b2c2071bf57aa52559a91bf8a4ddcd0fcfd4718da2f83100593a45896c1fec` |

**Tools:** macOS 27.2.1 build 26B131, Docker 29.10.1, curl 8.7.1, Python 3.14.4. Docker Engine ran on an aarch64 host. The pinned image ran as Linux/amd64.

The container had no network, a read-only root filesystem, all capabilities dropped, no-new-privileges, two CPUs, and 3 GiB of memory. Source and compiler mounts were read-only. A fresh output mount was read-write. The case-sensitive APFS image held the extracted inputs and output. A 512 MiB `/tmp` tmpfs was needed because Clang could not create temporary files when the root filesystem was read-only and `/tmp` had no writable mount.

## Commands and results

The container used the same build variables and make targets as E107:

```sh
make -C /work/src/Code_Opensource/kernel O=/work/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_COMPAT=arm-linux-gnueabi- CLANG_PREBUILTS_PATH=/work/src/prebuilts/clang/host/linux-x86/clang-r416183b1/ merge_charlotte_defconfig
make -C /work/src/Code_Opensource/kernel O=/work/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_COMPAT=arm-linux-gnueabi- CLANG_PREBUILTS_PATH=/work/src/prebuilts/clang/host/linux-x86/clang-r416183b1/ Image.lz4 -j2
```

The initial defconfig attempt exited 2 with `clang-12: error: unable to make temporary file: Read-only file system`. It ran without a writable `/tmp`. Its partial output was left separate. The retry used a fresh output directory and the bounded `/tmp` tmpfs. Defconfig then exited 0, and the clean `Image.lz4 -j2` build exited 0. The private logs contain the complete stdout and stderr. The build log includes source and linker warnings; no fatal error was reported.

| Artifact | E107 SHA-256 | Clean build SHA-256 | Match |
|---|---|---|---|
| `.config` (234,929 bytes) | `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144` | `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144` | Yes |
| `arch/arm64/boot/Image` (44,099,592 bytes) | `693c03c4da643c605c54a6702f6d98e8179c2c8e7483e3a47b08829f59a6a56f` | `693c03c4da643c605c54a6702f6d98e8179c2c8e7483e3a47b08829f59a6a56f` | Yes |
| `arch/arm64/boot/Image.lz4` (20,756,243 bytes) | `8a6c11abce7610e2f177b810d012f9a06d326f193ad36ed06c3e89de8c0b9f69` | `8a6c11abce7610e2f177b810d012f9a06d326f193ad36ed06c3e89de8c0b9f69` | Yes |
| `vmlinux` (580,588,928 bytes) | `acec97a9071039ebf010226ca207fe1112baa45e4c385ad3c459b1ab6f69db44` | `acec97a9071039ebf010226ca207fe1112baa45e4c385ad3c459b1ab6f69db44` | Yes |

**Observed:** All four artifact hashes match E107. The clean make invocation exited 0 after linking `vmlinux`, writing `Image`, and compressing `Image.lz4`.

**Inference:** The candidate outputs are reproducible at the artifact level from the checksum-matched Huawei kernel source, the pinned official AOSP Clang tree, the recorded Docker image, and the hashed cross tools. The Clang archive bytes used for this run differ from E107's recorded archive bytes.

**Unknown:** Whether the Huawei source corresponds to firmware `4.3.0.118(C301E3R1P2)`, which packaged image consumes this kernel, and whether any artifact can boot on the target device.

**Not tested:** Firmware packaging, bootability, module installation, or any device operation. E107's original make exit status remains unavailable.

**Independent review:** The separate Luna reviewer agreed that a matching clean output from the immutable AOSP tree establishes artifact-level reproducibility. E149 later verified that the extracted tree matches E107's recovered archive member for member, although the compressed archive hashes differ.

**Sources:** [E019](2026-12-02-huawei-mlr-w09-source-listing.md), [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E107](2026-12-03-kernel-build-result.md), [E113](2026-12-03-g008-rebuild-input-preflight.md), [E116](2026-12-03-g008-container-metadata-preflight.md), [pinned AOSP commit](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/42276f8be3ab82a9a71957ca4943872498bdcdee), and [Clang build manifest](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/42276f8be3ab82a9a71957ca4943872498bdcdee/clang-r416183b1/manifest_7485623.xml), and [E149](2026-12-04-g008-original-clang-archive-recovery.md).

**Next:** E149 resolves E107's Clang archive identity and confirms E117's compiler-tree equivalence. The exact firmware mapping and packaging input remain unknown. Keep this candidate off the tablet.
