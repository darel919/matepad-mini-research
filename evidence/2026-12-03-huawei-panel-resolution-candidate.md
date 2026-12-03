# E080: Huawei kernel panel resolution candidate

**Capture date:** 2026-12-03

**Research question:** Does the owner-supplied Huawei kernel tree contain a DPU 700 panel profile whose configured resolution matches the MLR-W09 display metadata?

**Target context:** E017 records the tablet's 1600×2560 display modes and Huawei's published MatePad Mini specification of 8.8 inches, 2560×1600 and 343 PPI. E007 records DPU version 700 in both the candidate defconfig and the live tablet config. E003 leaves the extracted tree's exact firmware correspondence unknown.

**Scope:** Offline text inspection of the extracted kernel's DPU version, panel Makefile, panel match table and `panel_tcl_hx83121.c`. No source script or binary was run, no device data was read, and no source code was copied into this repository.

**Tools:** ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** `merge_charlotte_defconfig` sets `CONFIG_DKMD_DPU_VERSION=700`, matching the live value recorded in E007. The panel Makefile includes `panel_tcl_hx83121.o` in its non-740/741 branch, which includes version 700. `panel_drv.c` maps `DTS_COMP_PANEL_HX83121` to `hx83121_panel_info`; `panel_mgr.h` defines that compatible as `dkmd,panel_hx83121`.

**Observed:** `panel_tcl_hx83121.c` is the only panel implementation in the inspected panel directory that sets `xres=1600` and `yres=2560`. It sets `width=166` and `height=265`, both with `FIXME` annotations. `DSC_1_1_EN` is defined as 1, so the setup assigns a base refresh rate of 120 Hz; the alternate branch assigns 60 Hz.

**Inference:** The candidate tree contains a DPU 700 panel profile with the same pixel resolution as the tablet. This is a source-level candidate, not proof that the tablet uses the HX83121 panel. The code does not establish the device-tree compatible selected on MLR-W09, and the extracted source's exact firmware relationship remains unknown. E079 records that ordinary-shell recursion could not read compatible-file paths.

The profile's 166×265 size values are an additional caveat. If interpreted as millimeters, their diagonal is about 12.3 inches, unlike Huawei's 8.8-inch specification. The struct does not document units, and both source values are marked `FIXME`, so this is not a reliable device mismatch finding. The source setup also does not explain E017's reported 90 Hz mode.

**Unknown:** Whether the HX83121 profile is selected by the running firmware, the panel's physical vendor/model, the meaning and accuracy of the source dimensions, and whether the reported 90 Hz mode is supported by this profile.

**Not tested:** Live panel compatible values, panel identification, hardware operation, compilation, booting or device changes.

## Reproduction

Run from the extracted source-tree root:

```sh
rg -n '^CONFIG_DKMD_DPU_VERSION=' kernel/arch/arm64/configs/merge_charlotte_defconfig
sed -n '20,40p' kernel/drivers/video/fbdev/dkmd/connector/panel/Makefile
rg -n 'DTS_COMP_PANEL_HX83121|hx83121_panel_info' kernel/drivers/video/fbdev/dkmd/connector/panel/panel_drv.c kernel/drivers/video/fbdev/dkmd/connector/panel/panel_mgr.h
rg -n '^#define DSC_1_1_EN|pinfo->base\.(xres|yres|width|height|fps)' kernel/drivers/video/fbdev/dkmd/connector/panel/panel_tcl_hx83121.c
rg -n 'pinfo->base.xres = 1600' kernel/drivers/video/fbdev/dkmd/connector/panel
```

All five source searches returned matches and exited 0. They read source text only.

**Next:** Keep HX83121 as a resolution-matched source candidate. Do not identify the fitted panel without a permitted live compatible value or an exact source-to-firmware link.
