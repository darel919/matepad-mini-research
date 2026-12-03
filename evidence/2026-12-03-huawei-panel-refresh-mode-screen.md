# E082: Huawei panel refresh-mode source screen

**Capture date:** 2026-12-03

**Research question:** Does the resolution-matched HX83121 profile explain the MLR-W09's reported 90 Hz display mode, or do other source profiles account for the source-level 90 Hz matches?

**Target context:** E017 records 60, 90 and 120 Hz display modes. E080 identifies the extracted DPU 700 HX83121 profile as a 1600×2560 resolution match, while leaving the live panel selection unknown.

**Scope:** Offline, read-only text inspection of the HX83121, NT37800A and VXN 6P69 panel sources, their build inclusion and the bounded refresh-rate declarations in the panel directory. No source program or binary was run, no device data was read and no source code was copied into this repository.

**Tools:** ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** In `panel_tcl_hx83121.c`, `panel_of_device_setup` assigns a base rate of 120 Hz when `DSC_1_1_EN` is enabled and 60 Hz otherwise. It does not declare an explicit 90 Hz rate or a supported-rate sequence in the inspected file.

**Observed:** The same panel directory contains two bounded 90 Hz matches. `panel_boe_nt37800a.c` assigns a base resolution of 1344×2772 and selects a 90 Hz base rate when `DFR90` is defined. `panel_vxn_6p69.c` assigns 1216×2688 and declares a dynamic-rate sequence of 120, 90, 72, 60 and 30 Hz. The Makefile includes the NT37800A and HX83121 implementations in the non-740/741 branch, which includes DPU 700; VXN 6P69 is included in the common object list. See [E082 source reproduction](#reproduction).

**Inference:** The 90 Hz declarations found in those other profiles do not match E017's 1600×2560 resolution. They do not explain which panel is fitted. The HX83121 source remains a resolution-matched candidate, but the inspected profile does not account for the reported 90 Hz mode.

**Unknown:** Whether HX83121 supports 90 Hz through source paths outside its inspected panel file, whether these files correspond to the running firmware and which profile is selected on MLR-W09.

**Not tested:** Live compatible values, panel operation, compilation, booting or device changes.

## Reproduction

Run from the extracted kernel source root:

```sh
rg -n 'base\.(xres|yres|fps)|fps_sup_seq' \
  kernel/drivers/video/fbdev/dkmd/connector/panel/panel_tcl_hx83121.c \
  kernel/drivers/video/fbdev/dkmd/connector/panel/panel_boe_nt37800a.c \
  kernel/drivers/video/fbdev/dkmd/connector/panel/panel_vxn_6p69.c
rg -n -i 'fps[^\n]{0,40}90|90[^\n]{0,40}fps|refresh[_ -]?rate|switch[^\n]{0,30}fps|fps[^\n]{0,30}switch' \
  kernel/drivers/video/fbdev/dkmd/connector/panel
sed -n '1,52p' kernel/drivers/video/fbdev/dkmd/connector/panel/Makefile
```

The searches returned the declarations summarized above. These bounded text searches do not establish the complete runtime display-mode path.

**Next:** Keep HX83121 as a resolution-matched source candidate, with its 90 Hz behavior unresolved. Do not use the other profiles to identify the fitted panel.
