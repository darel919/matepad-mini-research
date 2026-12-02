# E003: Huawei source tree inventory

**Capture date:** 2026-12-02

**Research question:** Does the owner-supplied Huawei source tree match the MLR-W09 kernel and platform closely enough to identify it as the exact source for firmware 4.3.0.118?

**Scope:** Offline listing, text inspection and selected file hashes only. No source scripts or binaries were run, and no build was attempted. The extracted tree remains outside Git; no source code was copied into this repository.

## Provenance and limits

The owner reports downloading and extracting this tree from the [Huawei Open Source Software portal](https://consumer.huawei.com/en/opensource/detail/?siteCode=worldwide&productCode=Smartphones&fileType=openSourceSoftware&pageSize=10&curPage=1). The first text fetch returned a generic search-results page without package entries. A later read-only portal query found the exact-model `MLR-W09_ HarmonyOS4.3.0` listing; see [E019](2026-12-02-huawei-mlr-w09-source-listing.md). This matches the model and major OS line, but does not verify that the supplied extracted tree came from that row or matches firmware `4.3.0.118`.

The extracted tree was about 2.3 GB. Its root contained `kernel`, `external`, `vendor` and README files; no Android framework or device product tree was present at the root. No `.git` directory or `.gitmodules` file was found through depth 3. The inspected directory contained no original archive. The archive filename, format and SHA-256 are unknown. Those are optional package-level provenance details; the extracted tree is sufficient for continued source inspection. Hashes below cover selected text files only; they do not verify the full tree's origin or integrity.

Host: macOS 27.2.1, ripgrep 15.2.0. Collector: Codex agent (GPT-6-luna). The owner provided the tree; no separate human review of this inventory was recorded.

## Observed source metadata

The package README says it is for phone software version `2026-03-18` and directs builds to use `merge_charlotte_defconfig`. The kernel Makefile identifies Linux `5.10.43`, product/platform `charlotte`, and chip type `csv2`. The config file is labeled Linux/arm64 `5.10.43` and records Android Clang `12.0.7`.

The package's generic README build notes name `aarch64-linux-android-4.9` and `clang-r353983c`, and its README files disagree on the output image name (`Image.gz` versus `zImage`). The version note describes phone boot-image replacement and a secboot unlock/decrypt prerequisite, but does not identify the MLR-W09 or its firmware. See [E009](2026-12-02-huawei-package-build-notes.md). None of those instructions were run; they do not establish a safe or model-specific build or boot method.

The defconfig enables `CONFIG_HW_F2FS_FS`, `CONFIG_HW_F2FS_CHIP_KIRIN`, `CONFIG_EROFS_FS`, `CONFIG_DM_VERITY`, `CONFIG_DM_SNAPSHOT`, Android Binder, SELinux and device-tree support. It sets `CONFIG_DKMD_DPU_VERSION=700` and leaves generic `CONFIG_F2FS_FS` unset. Kconfig and Makefiles wire `CONFIG_HW_F2FS_FS` to Huawei's separate `fs/hw_f2fs` implementation. The root, UFS, display and camera Makefiles also contain branches keyed to `charlotte` or `csv2`.

A targeted search across C, header, DTS/DTSI, defconfig, Makefile and Kconfig files in `kernel`, `external` and `vendor` found no literal matches for `MLR-W09`, `Mclaren`, `Kirin9010` or `9010B`. The only arm64 config candidate listed was `merge_charlotte_defconfig`. The `arch/arm64/boot/dts/hisilicon` inventory contains HiSilicon reference files such as `hi3660`, `hi3670` and `hip05` through `hip07`; no MLR-named device tree was found in that directory.

## Comparison with E001

| Property | Source tree | MLR-W09 capture |
|---|---|---|
| Kernel base | Linux 5.10.43 | Linux 5.10.43, built 2026-09-03 |
| Platform marker | `charlotte`, `csv2` | `ro.product.vendor_dlkm.device=charlotte`; SoC `Kirin9010B_csv2` |
| Storage and verified boot | Huawei Kirin F2FS, EROFS, dm-verity and dm-snapshot enabled in defconfig | userdata F2FS, system/vendor EROFS, dynamic `super`, AVB green/locked, verity enforcing |
| Compiler metadata | Config records Clang 12.0.7 | Device build reports BiSheng Mobile CPU STD 202.0.0.B043, Clang/LLD 15.0.4 |
| Software version marker | README says phone software version `2026-03-18` | MLR-W09 firmware 4.3.0.118(C301E3R1P2) and kernel build date 2026-09-03 |

**Inference:** The kernel base, `charlotte`/`csv2` markers and storage/security config make this a strong candidate for the same platform family. They do not establish that this is the exact source revision, generated configuration or complete device source for the MLR-W09 firmware.

The live config check in [E004](2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md) confirms the selected Kirin F2FS, EROFS, verified-boot and DPU 700 flags on the tablet. The full active config is not byte-identical to this defconfig.

The DPU 700 source-selection path is recorded in [E007](2026-12-02-huawei-dpu700-selection.md). A filename-only license/notice inventory is recorded in [E008](2026-12-02-huawei-license-marker-inventory.md); it does not establish component coverage.

The source-level search for the three E005 framework HALs missing framework-manifest tags in E014 is recorded in [E015](2026-12-02-mlr-w09-4.3.0.118/E015-huawei-source-tree-hal-search.md). It found no exact package/interface declarations in the searched files. The only `hiaiserver` hit was in a kernel NPU driver.

**Unknown:** Whether the extracted tree changed after download, whether it is the E019 portal package, correspondence to the September 2026 device build, buildability, and license coverage across `external` and `vendor`. The original archive and its hash are optional provenance details, not prerequisites for inspecting this extracted tree.

**Not tested:** Compilation, packaging, booting, or device changes.

## Reproduction notes

Commands below are normalized to the extracted tree root to omit the owner's private absolute path.

```sh
du -sh <source-tree>
cat README_Kernel.txt README_MODULE.txt README_Version.txt
sed -n '1,28p' kernel/Makefile
sed -n '1,120p' kernel/arch/arm64/configs/merge_charlotte_defconfig
rg -n -C 2 'config HW_F2FS_FS|config HW_F2FS_CHIP_KIRIN|CONFIG_HW_F2FS_FS|CONFIG_HW_F2FS_CHIP_KIRIN' .
rg -n '^(CONFIG_BLK_DEV_DM|CONFIG_DM_LINEAR|CONFIG_DM_SNAPSHOT|CONFIG_DM_VERITY|CONFIG_DM_VERITY_FEC|CONFIG_EROFS_FS|CONFIG_HW_F2FS_FS|CONFIG_HW_F2FS_CHIP_KIRIN)=|^# CONFIG_F2FS_FS is not set' arch/arm64/configs/merge_charlotte_defconfig
rg -n --glob 'Makefile' --glob 'Kconfig*' --glob '*.mk' 'charlotte|csv2' .
sed -n '1,45p' fs/Kconfig
sed -n '1,35p' fs/hw_f2fs/Kconfig
sed -n '125,140p' fs/Makefile
sed -n '1,34p' fs/hw_f2fs/Makefile
rg -n -i --glob '*.c' --glob '*.h' --glob '*.dts' --glob '*.dtsi' --glob '*.defconfig' --glob 'Makefile' --glob 'Kconfig*' 'MLR[-_ ]?W09|Mclaren|Kirin9010B?|9010B' kernel external vendor
find -P kernel/arch/arm64/boot/dts/hisilicon -type f
find -P <source-tree> -maxdepth 3 \( -name .git -o -name .gitmodules \) -print
shasum -a 256 README_Kernel.txt README_Version.txt kernel/Makefile kernel/arch/arm64/configs/merge_charlotte_defconfig
```

The search exited 1 with no matches. The `cat`, `sed`, `find`, version and hash commands completed without reported errors. The package READMEs were read as data; none of their build commands were run.

Host tool output:

```text
rg --version: ripgrep 15.2.0 (rev e89fff89ac)
sw_vers -productVersion: 27.2.1
```

Selected file SHA-256 values:

| File | SHA-256 |
|---|---|
| `README_Kernel.txt` | `b731bec5fdaeded306e4532ff5b775c8f60ea7b94b12257bcbdc803f94e59ba0` |
| `README_Version.txt` | `75eb9273357732077428582017cfc7c6f44e718b7d3d48305d878ac8debbe174` |
| `kernel/Makefile` | `cd8bce277aa9cc2150bde27c35b3d3d5ad42149a058faaee8e12fcd81d1dbb2d` |
| `kernel/arch/arm64/configs/merge_charlotte_defconfig` | `299e7fbe1a799bbb4da1d24e0529ac108ffa7ce00a2644039b8d24c34b3c65ba` |
