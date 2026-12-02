# E039: Huawei source ARM64 image targets

**Capture date:** 2026-12-03

**Research question:** Which kernel image names do the extracted source tree's ARM64 rules declare for `merge_charlotte_defconfig`, and do they support the package README's `Image.gz` and `zImage` statements?

**Scope:** Read-only inspection of the ARM64 Makefiles and candidate defconfig. No `make`, Kconfig, or package-supplied script or binary was run. No compilation or device operation was attempted.

**Tools:** macOS 27.2.1, ripgrep 15.2.0, shell `sed` and `rg`. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** `merge_charlotte_defconfig` sets `CONFIG_ARM64_LZ4=y`. In `arch/arm64/Makefile`, the `all` target adds `Image.lz4` when `CONFIG_ARM64_LZ4` is defined; otherwise it adds `Image.gz`. The same Makefile separately sets `KBUILD_IMAGE` to `arch/arm64/boot/Image.gz`. In `arch/arm64/boot/Makefile`, the declared compressed targets include `Image.gz` and `Image.lz4`, but not `zImage`. Its `zinstall` rule selects `Image.lz4` when the LZ4 option is enabled.

The README's `Image.gz` name agrees with `KBUILD_IMAGE`, but not with the `all` target selected by this defconfig. The version note's `zImage` name is not declared in the inspected ARM64 boot target list. This is a source-rule comparison only; no generated output exists from this inspection.

**Inference:** The candidate source rules indicate `Image.lz4` as the default ARM64 `all` target for the supplied defconfig. The two package README statements do not consistently describe that target. The `Image.gz` KBUILD_IMAGE setting and `Image.lz4` all target remain distinct declarations, so the actual package build/boot-image input cannot be established without a reviewed build or more specific Huawei packaging instructions.

**Unknown:** Whether the MLR-W09 firmware build overrides the default target, consumes `Image.gz`, `Image.lz4` or another artifact, or uses a separate vendor packaging step; whether this source tree is the exact `.118` source.

**Not tested:** Make target execution, generated image properties, packaging, booting or device changes.

## Reproduction

From the extracted package root:

```sh
sed -n '158,172p' kernel/arch/arm64/Makefile
sed -n '19,54p' kernel/arch/arm64/boot/Makefile
rg -n '^CONFIG_ARM64_LZ4' kernel/arch/arm64/configs/merge_charlotte_defconfig
rg -n '(^|[^[:alnum:]_])zImage([^[:alnum:]_]|$)' kernel/arch/arm64 kernel/Makefile
```

The final `rg` search returned no match; its exit status was not captured. One initial attempt to read this repository's E037 file while the shell was in the extracted source root returned `No such file or directory` (exit 1); source reads were then completed from their correct roots. No files were changed in the extracted tree.
