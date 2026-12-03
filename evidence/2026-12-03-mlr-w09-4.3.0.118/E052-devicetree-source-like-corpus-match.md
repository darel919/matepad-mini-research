# E052: Device-tree root string scan across source-like files

**Capture date:** 2026-12-03

**Research question:** Do the live device-tree root `model` or `compatible` strings occur literally anywhere in the extracted Huawei source tree's source, configuration or documentation files?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard found exactly one ready target and matched the expected model, device and firmware.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Read only `/sys/firmware/devicetree/base/model` and `/sys/firmware/devicetree/base/compatible`, then compared the NUL-delimited values in memory with files selected by source, configuration and documentation suffixes and known build/readme filenames. The scan excluded `.git` directories. Property values and raw device output were not printed, saved or passed to child processes. No source or device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Ripgrep listed 154,138 files in the extracted tree. The collector scanned 132,407 source-like, configuration and documentation files; there were no read errors. Both guarded device-tree reads succeeded. Neither live property string occurred literally in the scanned corpus.

**Inference:** The scanned text-like files provide no literal root-property match to link the live device tree to this source tree. This extends E051 beyond DTS/DTSI files but does not establish exact source-revision correspondence.

**Unknown:** Whether the live values are generated, macro-expanded, encoded differently or present only in an omitted file format; exact source revision and product overlay.

**Not tested:** Binary DTBs, compressed archives, generated/preprocessed sources, files outside the fixed text-like suffix/name allowlist, compilation or device changes.

## Reproduction notes

After `adb devices -l`, the collector checked `ro.product.model`, `ro.product.device` and `ro.build.display.id`, then read:

```sh
adb -s <target> exec-out cat /sys/firmware/devicetree/base/model
adb -s <target> exec-out cat /sys/firmware/devicetree/base/compatible
rg --files --hidden --no-ignore --null --glob '!**/.git/**' <owner-supplied-extracted-tree>
```

A Python standard-library collector applied a fixed extension/name allowlist to the path list, read each selected file and performed exact byte comparisons in memory. It printed counts only because there were no matches; no property value or source line was retained. The host collector's exit status was not retained separately.

The suffix allowlist, compared case-insensitively, was `.c`, `.h`, `.cc`, `.hh`, `.cpp`, `.hpp`, `.cxx`, `.hxx`, `.S`, `.s`, `.dts`, `.dtsi`, `.dtso`, `.mk`, `.bp`, `.bzl`, `.xml`, `.json`, `.json5`, `.txt`, `.md`, `.rst`, `.yaml`, `.yml`, `.toml`, `.config`, `.cfg`, `.sh`, `.py`, `.pl`, `.java`, `.kt`, `.rc`, `.conf`, `.te`, `.prop`, `.lds`, `.inc`, `.cmake`, `.gradle`, `.go`, `.rs`, `.properties`, `.ini`, `.service`, `.desktop`, `.csv`, `.tsv`, `.proto`, `.aidl`, `.sql`, `.html`, `.htm`, `.tmpl`, `.template`, `.control`, `.diff`, `.patch`, `.list`, `.def`, `.idl`, `.ts`, `.js`, `.m`, `.mm` and `.in`. It also included files named `Makefile`, `GNUmakefile`, `Kconfig`, `Kconfig.debug`, `Kconfig.platform`, `Kbuild`, `MAINTAINERS`, `OWNERS`, `Android.mk`, `CMakeLists.txt`, `meson.build`, `SConstruct`, `SConscript`, `BUILD`, `BUILD.bazel`, `WORKSPACE`, `Config.in`, `COPYING` or `LICENSE`, plus case-insensitive `README*` names.
