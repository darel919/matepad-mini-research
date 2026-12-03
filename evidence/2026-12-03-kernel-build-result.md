# E107: Candidate kernel build result

**Capture date:** 2026-12-03

**Goal:** G008, compile a candidate kernel artifact from the published Huawei source without deploying it.

**Research question:** Does the checksum-verified MLR-W09 source archive produce an ARM64 kernel image through the source tree's Clang and LZ4 build path?

**Scope:** A case-sensitive extraction of the E085 source archive was used. The extracted kernel tree matched all 89,679 archived kernel files. Source and compiler mounts were read-only during the build; only the separate output directory was writable. The build ran in an offline Linux/amd64 container on the ARM64 host. No device query, image packaging, or device write occurred.

**Participants:** Collector: Codex agent (GPT-6-luna, max). A separate GPT-6-luna (max) agent reviewed the artifact and build record. No human validation was recorded.

## Inputs and build environment

| Input | Recorded value |
|---|---|
| Huawei source archive | SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, recorded in [E085](2026-12-03-huawei-opensource-archive-comparison.md) |
| Android Clang archive | SHA-256 `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`; Android Clang 12.0.7 based on `r416183b1`, build commit `c935d99d7cf2016289302412d708641d52d2f7ee` |
| Cross tools | AArch64 and ARM GNU GCC 12.2.0; GNU binutils 2.40-2 |
| Other build tools | Debian Bookworm container, GNU Make 4.3, LZ4 1.9.4 |
| Container image | Linux/amd64 image ID `sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf` |
| Container limits | Network disabled, root filesystem read-only, dropped capabilities, no new privileges, 2 CPUs, 3 GiB memory |
| Workspace mounts | Source and toolchain read-only; output directory read-write on a case-sensitive volume |

The compiler archive was inspected before extraction. It contained 5,557 regular files with no duplicate paths or archive-escaping symlinks. The extracted files matched the archive contents. The compiler version command ran in the offline container before source compilation.

## Configuration and commands

The kernel Makefile's default branch selects LLVM and the `clang-r416183b1` path. `merge_charlotte_defconfig` exited 0 and produced `.config` with SHA-256 `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144`. The resolved configuration includes `CONFIG_ARM64_LZ4=y` and `CONFIG_HVGR_V2XX=y`. ThinLTO and kernel code merging are disabled; `CONFIG_LTO_NONE=y`.

The container used these build variables:

```text
ARCH=arm64
LLVM=1
LLVM_IAS=1
CROSS_COMPILE=aarch64-linux-gnu-
CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
CLANG_PREBUILTS_PATH=/work/src/prebuilts/clang/host/linux-x86/clang-r416183b1/
KBUILD_BUILD_TIMESTAMP=2026-12-03T00:00:00Z
SOURCE_DATE_EPOCH=1796256000
KBUILD_BUILD_VERSION=1
KBUILD_BUILD_USER=research
KBUILD_BUILD_HOST=local-container
KCONFIG_NOTIMESTAMP=1
```

The make targets were:

```sh
make -C /work/src/Code_Opensource/kernel O=/work/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_COMPAT=arm-linux-gnueabi- CLANG_PREBUILTS_PATH=/work/src/prebuilts/clang/host/linux-x86/clang-r416183b1/ merge_charlotte_defconfig
make -C /work/src/Code_Opensource/kernel O=/work/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_COMPAT=arm-linux-gnueabi- CLANG_PREBUILTS_PATH=/work/src/prebuilts/clang/host/linux-x86/clang-r416183b1/ Image.lz4 -j2
```

The first build's console capture ended while compiling `kernel/sched/wait.o`. Docker later removed the `--rm` container, and the original `make` exit status was not captured. The output tree contains the final kernel artifacts listed below. A later invocation of the same `Image.lz4 -j2` target on that populated output tree returned exit status 0. Its log shows generated-file and consistency checks followed by normal make exit lines; it did not show a clean rebuild or rerun the LZ4 recipe. This confirms the target is current and the incremental make invocation succeeds. It does not establish a clean second build.

The defconfig run emitted 54 Kconfig warnings, mostly unsupported carriage returns, missing final newlines, and duplicate type declarations. The compiler log includes warnings in `init/init_task.c` and scheduler code, including pointer/integer conversion and distinct-pointer comparisons. The interrupted log does not contain the complete warning list.

## Artifacts

| Artifact | Size | SHA-256 | Format |
|---|---:|---|---|
| `arch/arm64/boot/Image` | 44,099,592 bytes | `693c03c4da643c605c54a6702f6d98e8179c2c8e7483e3a47b08829f59a6a56f` | ARM64 Linux kernel image, little-endian, 4 KiB pages |
| `arch/arm64/boot/Image.lz4` | 20,756,243 bytes | `8a6c11abce7610e2f177b810d012f9a06d326f193ad36ed06c3e89de8c0b9f69` | Kernel legacy LZ4 image with size footer |
| `vmlinux` | 580,588,928 bytes | `acec97a9071039ebf010226ca207fe1112baa45e4c385ad3c459b1ab6f69db44` | AArch64 ELF with debug information |

The kernel's `scripts/Makefile.lib` invokes LZ4 with `-l -12 --favor-decSpeed` and then appends the uncompressed size as a 32-bit little-endian value. The last four bytes of `Image.lz4` decode to `44,099,592`, the size of `Image`. `lz4 -dc` emitted exactly 44,099,592 bytes, and `cmp` found them identical to `Image`. The generic LZ4 CLI returned 1 after reporting the intentional size footer as trailing undecodable data, so its strict `-t` result is not recorded as a pass.

## Result and limits

**Observed:** The checksum-verified source tree produced an ARM64 `Image`, an LZ4-compressed candidate, and `vmlinux`. The compressed payload decodes byte-for-byte to `Image`. The later incremental `Image.lz4` make invocation returned 0.

**Inference:** The default Makefile branch and the selected defconfig form a workable candidate-only kernel build path in this captured environment.

**Unknown:** Whether the source archive matches firmware 4.3.0.118, whether Huawei used this compiler for that firmware, which image Huawei's packaging consumes, and whether this candidate can boot on any device.

**Not tested:** A clean independent rebuild, kernel image packaging, bootability, module installation, or any device operation. License coverage across all source components remains unresolved.

**Status:** G008's candidate compilation success criterion is met. Bit-for-bit clean reproducibility and firmware or boot compatibility are not established.

**Next:** Keep the candidate in private build storage. Continue offline work on the documented boot-packaging inputs; do not deploy or test it on the tablet.
