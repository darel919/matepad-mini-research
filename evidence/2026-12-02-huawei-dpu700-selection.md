# E007: DPU 700 source selection

**Capture date:** 2026-12-02

**Research question:** Does the owner-supplied Huawei source tree contain versioned DPU 700 code selected by both its candidate defconfig and the running MLR-W09 kernel config?

**Scope:** Offline source-tree text inspection and hashes. No source scripts or binaries were executed, and no build was attempted. The source tree remains outside Git.

**Tools:** macOS 27.2.1, ripgrep 15.2.0, Apple `shasum`. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Results

`arch/arm64/configs/merge_charlotte_defconfig` sets `CONFIG_DKMD_DPU_VERSION=700`. The display resource-manager Makefile selects `config/v$(CONFIG_DKMD_DPU_VERSION)/dpu_config.o`, which resolves to the v700 source path under that setting. The v700 implementation's `dpu_config_get_version()` returns `DPU_ACCEL_DPUV700`. The composer Makefile also has branches that select v700-specific objects. E004 independently records `CONFIG_DKMD_DPU_VERSION=700` in the live tablet config.

**Inference:** The candidate source tree contains a DPU implementation corresponding to the display-version value exposed by the tablet. This strengthens the platform-family match. The source was not built, and this does not prove its exact revision or complete correspondence to firmware 4.3.0.118.

**Not tested:** Kconfig resolution, compilation, display operation, or device changes.

## Commands and selected hashes

Commands were run from the extracted kernel root:

```sh
rg -n '^CONFIG_DKMD_DPU_VERSION=' arch/arm64/configs/merge_charlotte_defconfig
sed -n '1,18p' drivers/video/fbdev/dkmd/Kconfig
sed -n '1,12p' drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/Makefile
sed -n '407,413p' drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/config/v700/dpu_config.c
rg -n 'CONFIG_DKMD_DPU_VERSION|v700' drivers/video/fbdev/dkmd/dpu/begonia/composer/Makefile
shasum -a 256 drivers/video/fbdev/dkmd/Kconfig drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/Makefile drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/config/v700/dpu_config.c drivers/video/fbdev/dkmd/dpu/begonia/composer/Makefile
```

All listed commands exited 0. Selected SHA-256 values:

| File | SHA-256 |
|---|---|
| `drivers/video/fbdev/dkmd/Kconfig` | `5eaff02ff0906bd4b2b28a7e4aebd80fc45a5a655f10d0df9537aa39c09d3b3d` |
| `drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/Makefile` | `29f464a89edb9c09072aa8cd65568aafcc30ba74274e5c8547dd8a5d6ad44808` |
| `drivers/video/fbdev/dkmd/dpu/begonia/res_mgr/config/v700/dpu_config.c` | `f59a5722f7f05d301d5df0224ccb3d4b6ecd5cdc3802e51997703b3087a10e0c` |
| `drivers/video/fbdev/dkmd/dpu/begonia/composer/Makefile` | `1800fd559ae0e6d40edc4edee0c51ab0ec067b274a7369a8742be10abafcd8d5` |
