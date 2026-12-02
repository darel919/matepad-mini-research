# E009: Huawei package build notes

**Capture date:** 2026-12-02

**Research question:** Do the supplied package's README files establish a model-specific, verified build or boot procedure for the MLR-W09?

**Scope:** Read-only inspection of the three package README files. No README commands, build scripts, toolchain downloads, builds, unlocks or device changes were performed.

**Tools:** macOS 27.2.1, shell `cat`. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Results

`README_Kernel.txt` describes a generic arm64 kernel build using `aarch64-linux-android-4.9` and `clang-r353983c`, and says the output is `Image.gz`. `README_Version.txt` says the package is for phone software version `2026-03-18`, refers to `zImage`, and says to match the phone software version. Its note describes generating/replacing a boot image and says a device with secboot enabled must first have that feature decrypted or unlocked. The README material does not name MLR-W09 or its 4.3.0.118(C301E3R1P2) firmware.

The source config metadata examined in E003 records Clang 12.0.7; E004 reports Clang/LLD 15.0.4 on the tablet. These do not match the older Clang package named by `README_Kernel.txt`.

**Observed:** The package contains generic phone-oriented build and boot-image replacement notes, and its README files use different kernel output names. They do not establish a safe or model-specific MatePad Mini procedure.

**Inference:** The README build guidance is insufficient to identify the toolchain and boot artifacts that produced the MLR-W09 firmware. It does not provide a verified boot path for this research target.

**Not tested:** The README commands, toolchain acquisition, compilation, packaging, unlocking or any device change.

## Reproduction

From the extracted package root:

```sh
cat README_Kernel.txt README_MODULE.txt README_Version.txt
```

The command completed without reported errors. The README text was read as data only.
