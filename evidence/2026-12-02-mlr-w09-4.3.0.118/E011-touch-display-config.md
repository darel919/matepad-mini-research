# E011: Live touch and display configuration

**Capture date:** 2026-12-02

**Research question:** Do the candidate kernel sources identify the MLR-W09's touch controller or display panel, and do their selected touch and display flags match the running kernel?

**Device/build:** MLR-W09 / HWMLR, 4.3.0.118(C301E3R1P2).

**Authorization and scope:** Owner-authorized, read-only ADB. The host confirmed one ready target and checked model, device and build properties before queries. It read a filtered `/proc/config.gz`, inspected `dumpsys input` in memory, listed `/sys/class/input`, and attempted reads of its `name` attributes. No raw dump was saved. No elevated access or state change was used.

**Tools:** ADB 1.0.41, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Observations

The live config and `merge_charlotte_defconfig` have the same selected values for these symbols:

```text
# CONFIG_INPUT_TOUCHSCREEN is not set
CONFIG_HUAWEI_TS=y
CONFIG_HUAWEI_THP=y
CONFIG_HUAWEI_THP_SYNAPTICS=y
CONFIG_HUAWEI_THP_GOODIX=y
CONFIG_HUAWEI_THP_CHIPONE=y
CONFIG_HUAWEI_THP_RAYDIUM=y
# CONFIG_HUAWEI_TS_KIT is not set
# CONFIG_HUAWEI_TS_KIT_3_0 is not set
CONFIG_DKMD_DPU_VERSION=700
CONFIG_DKMD_DPU_MIPI_DSI=y
CONFIG_DKMD_DPU_PANEL=y
CONFIG_DKMD_DPU_COMPOSER=y
```

The Huawei THP Makefile wires the enabled controller options to Synaptics, Goodix, Chipone and Raydium implementation files. The DPU 700 panel Makefile builds a set of panel drivers, while the MIPI Makefile selects `config/v700/mipi_config.o`. These files list platform driver support. They do not identify the controller or panel fitted to the tablet.

The targeted `charlotte|csv2|kirin9010|9010b|mlr` search in `arch/arm64/boot/dts` returned no matching DTS/DTSI path. E003 also records no model-named device tree in the inspected source package.

`dumpsys input` yielded 11 device headers and eight `Sources:` fields in the sanitized host scan, but no `Name:` fields matching the parser. A token-only scan found generic `touch` (60 mentions), `stylus` (10) and `huawei` (18) text. This did not identify a physical controller; the raw dump was discarded.

`/sys/class/input` was listable and contained `input0` through `input6`. Ordinary ADB reads of `/sys/class/input/input0/name` through `input6/name` returned `Permission denied`. The ADB subcommand exit status was not captured because output was piped through the host filter. No elevated retry was attempted.

## Finding ledger

| Finding | Evidence type | Confidence and boundary |
|---|---|---|
| Selected Huawei touch and DPU flags match the candidate defconfig | Filtered live config and static defconfig | High for the captured build and selected symbols; exact source revision remains unknown |
| The candidate has several supported touch-controller families and multiple panel drivers | Static Makefile/Kconfig inspection | High for listed build wiring; does not identify the physical controller or panel |
| No matching product DTS/DTSI name was found | Bounded source search | High for the searched `arch/arm64/boot/dts` path and identifiers; does not prove no product data exists elsewhere |
| The physical touch-controller name remains unavailable | Sanitized `dumpsys` scan and sysfs permission denials | Direct controller identity unresolved; no access workaround attempted |

**Inference:** The source tree's Huawei touchscreen and DPU/MIPI settings match selected flags in the running kernel. The physical touch controller and display panel remain unidentified.

**Unknown:** Physical panel/controller part numbers, product-specific driver configuration outside the inspected source paths, and exact source-to-firmware correspondence.

**Not tested:** Input event reads, `getevent`, builds, panel operation, root access, special boot modes or device changes.

## Commands

The host confirmed one ready target and checked model, device and build before the live config and sysfs queries. The first host guard around the input-service query had a syntax error; after correcting it, the final `dumpsys input` scan rechecked the full target identity. The serial was not retained.

```sh
adb devices
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.display.id
adb exec-out cat /proc/config.gz | gzip -dc | rg -N '^(CONFIG_(INPUT_TOUCHSCREEN|HUAWEI_TS|HUAWEI_TS_KIT|HUAWEI_TS_KIT_3_0|HUAWEI_THP|HUAWEI_THP_SYNAPTICS|HUAWEI_THP_GOODIX|HUAWEI_THP_CHIPONE|HUAWEI_THP_RAYDIUM|DKMD_DPU_VERSION|DKMD_DPU_PANEL|DKMD_DPU_MIPI_DSI|DKMD_DPU_COMPOSER)=|# CONFIG_(INPUT_TOUCHSCREEN|HUAWEI_TS_KIT|HUAWEI_TS_KIT_3_0) is not set)'
adb shell ls -ld /sys/class/input
adb shell ls -1 /sys/class/input
adb shell cat /sys/class/input/input0/name /sys/class/input/input1/name /sys/class/input/input2/name /sys/class/input/input3/name /sys/class/input/input4/name /sys/class/input/input5/name /sys/class/input/input6/name
```

The ADB identity and config queries exited 0. The input-directory listings exited 0. The `cat` output showed permission errors for each of the seven `name` attributes; the ADB pipeline exit status was not captured. An earlier wildcard attempt against `/sys/class/input/input*/name` reported `No such file or directory`; the subsequent directory listing showed the `input0` through `input6` entries, so no absence was inferred from that failed glob.

`dumpsys input` was streamed to an in-memory host filter that retained only field counts and allowlisted word counts:

```sh
adb shell dumpsys input | python3 -c 'import re,sys
text=sys.stdin.read()
headers=len(re.findall(r"(?m)^\s*Device[^\r\n]*:",text))
names=len(re.findall(r"(?mi)^\s*Name:",text))
sources=len(re.findall(r"(?mi)^\s*Sources:",text))
print(f"device_headers={headers} name_fields={names} source_fields={sources}")
for term in ("touchscreen","touchpad","touch","stylus","synaptics","goodix","chipone","raydium","huawei"):
    count=len(re.findall(re.escape(term),text,re.I))
    if count:
        print(f"{term}_mentions={count}")'
```

The final filtered scan exited 0 after the target identity check. It printed counts only; it did not retain any device name or identifier.

The first host-side identity guard had a missing test bracket and printed a shell `command not found` error for the build string. The guard was corrected and the device/build identity was rechecked before the completed queries. No device state was changed.

Static source inspection and hashes were run from the extracted kernel root:

```sh
rg -n '^CONFIG_(INPUT_TOUCHSCREEN|HUAWEI_TS|HUAWEI_THP|HUAWEI_THP_SYNAPTICS|HUAWEI_THP_GOODIX|HUAWEI_THP_CHIPONE|HUAWEI_THP_RAYDIUM|DKMD_DPU_VERSION|DKMD_DPU_PANEL|DKMD_DPU_MIPI_DSI|DKMD_DPU_COMPOSER)=|^# CONFIG_(INPUT_TOUCHSCREEN|HUAWEI_TS_KIT|HUAWEI_TS_KIT_3_0) is not set' arch/arm64/configs/merge_charlotte_defconfig
sed -n '1,100p' drivers/devkit/tpkit/hostprocessing/Kconfig
sed -n '1,45p' drivers/devkit/tpkit/hostprocessing/Makefile
sed -n '1,45p' drivers/video/fbdev/dkmd/connector/panel/Makefile
sed -n '1,50p' drivers/video/fbdev/dkmd/connector/mipi/Makefile
rg -l -i --glob '*.dts' --glob '*.dtsi' 'charlotte|csv2|kirin9010|9010b|mlr' arch/arm64/boot/dts
shasum -a 256 arch/arm64/configs/merge_charlotte_defconfig drivers/huawei_platform/touthscreen/Kconfig drivers/devkit/tpkit/hostprocessing/Makefile drivers/video/fbdev/dkmd/connector/panel/Makefile drivers/video/fbdev/dkmd/connector/mipi/Makefile
```

The DTS/DTSI search exited 1 with no matches. Selected file hashes:

| File | SHA-256 |
|---|---|
| `arch/arm64/configs/merge_charlotte_defconfig` | `299e7fbe1a799bbb4da1d24e0529ac108ffa7ce00a2644039b8d24c34b3c65ba` |
| `drivers/huawei_platform/touthscreen/Kconfig` | `d3968548c36e51db4d7cf1a34b84a69a28b9dcf85c7ec30979088a5319f59a42` |
| `drivers/devkit/tpkit/hostprocessing/Makefile` | `14469ee05737e2f336a6d7e5baa485f621363498c7c720192866be9583ad8485` |
| `drivers/video/fbdev/dkmd/connector/panel/Makefile` | `3bf67f130879e4d3110d05c33125045f4dc81afb2e5a17091dd0a70864e126c4` |
| `drivers/video/fbdev/dkmd/connector/mipi/Makefile` | `cc0c009b0799b54393cf9eeab44f8f5e1df63f9f8c60fc81d0a1e3f81ff20a56` |
