# E017: Runtime display modes and input endpoints

**Capture date:** 2026-12-02

**Research question:** Does ordinary ADB expose display modes and input names found in the owner-supplied Huawei kernel source?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, read-only ADB. Before each probe batch, the host confirmed exactly one ready ADB target and checked the model, device and build properties. The serial was not retained. `getevent -lp` listed input device names and capabilities; it did not stream touch events. Output was filtered in memory. No raw dump or personal data was saved.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Observations

`getevent -lp` exited 0 and listed seven input devices. Its stdout had 75 lines. Four stderr lines matched a driver-version query message; none contained a permission-denied message. The two relevant endpoints were:

| Event node | Runtime input name | Sanitized capabilities |
|---|---|---|
| `event1` | `input_mt_wrapper` | `BTN_TOUCH`, `ABS_X`, `ABS_Y`, `ABS_MT_POSITION_X`, `ABS_MT_POSITION_Y` |
| `event2` | `huawei,ts_pen` | `BTN_TOUCH`, `ABS_X`, `ABS_Y`; no `ABS_MT_POSITION_X/Y` or `BTN_TOOL_PEN` reported |

`dumpsys input` exited 0 and produced eight identifier blocks, but the output contained no parsed bus, vendor, product or version values. Ordinary-shell reads of `/sys/class/input/event1/device/id/{bustype,vendor,product,version}` and the corresponding `event2` files all returned `Permission denied` with exit 1. No elevated retry was attempted.

The candidate source tree recorded in [E003](../2026-12-02-huawei-source-tree.md) defines the same input names. `huawei_thp_mt_wrapper.h` defines `THP_INPUT_DEVICE_NAME` as `input_mt_wrapper` and `TS_PEN_DEV_NAME` as `huawei,ts_pen`; `huawei_thp_mt_wrapper.c` assigns those names to the touch wrapper and pen input device. The `3_0/huawei_ts_kit_platform.h` and `3_0/huawei_ts_kit_core.c` paths define and assign the same report and pen names. These matches connect the live endpoints to the candidate source's Huawei THP/TS Kit input stack. E003 leaves the exact source-to-firmware revision unverified.

The read-only display queries returned:

| Query | Result |
|---|---|
| `wm size` | Physical size `1600x2560`; no override size was reported |
| `wm density` | Physical density 380 dpi; override density 322 dpi |
| `dumpsys display` | One display-device record; mode ID 1 at `1600x2560`, 60.000004 fps; mode ID 2 at `1600x2560`, 90.0 fps; mode ID 3 at `1600x2560`, 120.00001 fps; active mode ID 1 |

Huawei's [global MatePad Mini specifications](https://consumer.huawei.com/en/tablets/matepad-mini/specs/), accessed 2026-12-02, list an 8.8-inch flexible OLED display at `2560 × 1600`, 343 PPI. The live `1600x2560` dimensions have the same pixel count with the axes rotated. Huawei cautions that specifications may vary by market.

## Assessment

**Inference:** The live input names and capabilities match the naming and assignment paths in the candidate Huawei touch source. The physical touch-controller silicon remains unknown. The live display metadata reports 60, 90 and 120 Hz modes with mode 1 active. Its pixel dimensions agree with Huawei's published resolution after rotation. The sources do not identify the fitted panel part number.

**Unknown:** Touch-controller vendor/product IDs, exact display-panel part number, whether the candidate source is the exact firmware revision, and whether every reported display mode operates correctly under another OS.

**Not tested:** Touch or stylus event values, panel operation, changing refresh rate, build/boot behavior, or any device state change.

## Execution notes

An initial host parser over-escaped its whitespace pattern and reported zero input-name fields and zero recognized `wm` metrics. A corrected parser read the names, capabilities and metrics listed above. An initial source search used the broad substring `ts_pen` and returned 55 files; that result was too noisy to use. A fixed-string search for `input_mt_wrapper` and `huawei,ts_pen` found four source files and the assignments described above. No source code was copied into this repository.

## Reproduction

Commands below omit the selected serial. They were run only after confirming one ready target and the exact model/build above.

```sh
adb devices
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.display.id
adb shell getevent -lp
adb shell wm size
adb shell wm density
adb shell dumpsys display
adb shell dumpsys input
adb shell cat /sys/class/input/event1/device/id/bustype
adb shell cat /sys/class/input/event1/device/id/vendor
adb shell cat /sys/class/input/event1/device/id/product
adb shell cat /sys/class/input/event1/device/id/version
adb shell cat /sys/class/input/event2/device/id/bustype
adb shell cat /sys/class/input/event2/device/id/vendor
adb shell cat /sys/class/input/event2/device/id/product
adb shell cat /sys/class/input/event2/device/id/version
```

The `getprop`, `getevent`, `wm`, `dumpsys display` and `dumpsys input` commands exited 0. The eight sysfs reads for `bustype`, `vendor`, `product` and `version` on `event1` and `event2` each returned `Permission denied` and exit 1. The serial, raw `getevent` output, raw `dumpsys` output and event data were not retained.

The source-name search was run from the extracted source-tree root:

```sh
rg -l -F --hidden --no-ignore -g '!**/.git/**' -g '*.c' -g '*.h' -g '*.hpp' -g '*.cc' -g '*.cpp' -g '*.cxx' -g '*.java' -g '*.hal' -g '*.aidl' -g '*.xml' -g '*.mk' -g '*.bp' -g '*.rc' -g '*.md' -g '*.txt' -g 'Makefile' -g 'Kconfig*' -e 'input_mt_wrapper' -e 'huawei,ts_pen' .
rg -n -F -e 'TS_PEN_DEV_NAME' -e 'THP_INPUT_DEVICE_NAME' -e 'TS_INPUT_REPORT_NAME' kernel/drivers/devkit/tpkit
```

The fixed-string search found four files. The selected results were the definitions in `hostprocessing/huawei_thp_mt_wrapper.h` and `3_0/huawei_ts_kit_platform.h`, and their assignments in `hostprocessing/huawei_thp_mt_wrapper.c` and `3_0/huawei_ts_kit_core.c`.
