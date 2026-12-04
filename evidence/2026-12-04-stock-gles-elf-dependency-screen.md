# E122: Stock GLES ELF dependency screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, capture static dependency metadata for the listed MLR-W09 GLES library without executing it.

**Research question:** What ELF identity and `DT_NEEDED` entries does the stock `libGLES_v200.so` declare?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. Before reading the file, the collector found exactly one connected device and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id` and `ro.build.version.incremental` to E094. It streamed only `/vendor/lib64/egl/libGLES_v200.so` through `adb exec-out cat` into a private mode-0600 file. No serial was saved. The ELF remained outside Git and was never executed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; Python 3.14.4; macOS 27.2.1. Homebrew installed `binutils` and upgraded its dependencies `lz4` from 1.10.0 to 1.11.1 and `zstd` from 1.5.7_1 to 1.6.0. No repository dependency changed.

## Findings

**Observed:** The guarded `adb exec-out cat` exited 0. The private ELF is 6,875,640 bytes with SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`. GNU `readelf -h -d -V --wide` exited 0 with empty stderr.

| ELF field | Result |
|---|---|
| Class and data | ELF64, little-endian |
| Type and machine | `DYN` shared object, AArch64 |
| SONAME | `libGLES_v200.so` |
| RPATH/RUNPATH | No tag reported |
| `DT_NEEDED` count | 15 |

The `DT_NEEDED` entries are:

```text
android.hardware.graphics.common@1.0.so
libion.so
libc++.so
libc_secshared.so
libcutils.so
libutils.so
libutilscallstack.so
libsync.so
libz.so
liblog.so
libnativewindow.so
libbishenggpucompiler_v200.so
libm.so
libc.so
libdl.so
```

The version-needs section names five libraries (`libc.so`, `libdl.so`, `liblog.so`, `libm.so`, and `libnativewindow.so`) and five distinct version labels (`LIBC`, `LIBC_N`, `LIBLOG`, `LIBNATIVEWINDOW`, `LIBNATIVEWINDOW_PLATFORM`).

**Inference:** E103's listed stock GLES file now has a recorded static dependency list and ELF identity. The metadata gives a concrete input for Android 12 linker-namespace and VNDK-SP review.

**Independent review:** A separate GPT-6-luna (max) reviewer found the ADB guard, read-only scope, privacy handling and `readelf` interpretation consistent. It confirmed the 15 dependency names and the limits on availability, namespace, ABI and runtime claims. It requested clearer time-scoping for E103's earlier no-ELF statements and clearer README wording about what remains unknown. Those edits were made. No reviewer edits or human validation were recorded.

**Limitations:** This inventory covers one 64-bit GLES library. It does not establish that each dependency is present in the target Android 12 image, allowed in the GSI `sphal` namespace, ABI-compatible, or loaded at runtime. The imported symbol table was not inventoried. No GSI boot or graphics workload ran. The binary and full `readelf` output remain private.

## Reproduction

The ELF remains in private temporary storage. With the same guarded device and a private output path, the read-only capture and static inspection were:

```sh
adb -s <private-serial> exec-out cat /vendor/lib64/egl/libGLES_v200.so > <private-output>
/opt/homebrew/opt/binutils/bin/greadelf -h -d -V --wide <private-output>
```

The captured output was parsed in memory for the header, SONAME, `DT_NEEDED`, RPATH/RUNPATH and version-needs fields. The binary was not run. No tests were run because this evidence-only step changed no project code.

**Next:** E123 compares the 15 dependency names with pinned Android 12 LLNDK, VNDK-SP, and VNDK-core inventories and reviews the GSI `sphal` link branches. E124 maps the five version-needs libraries and labels to v31 stub metadata and the Android 12 nativewindow source map. E125 finds 205 of 270 imported symbol names in the selected 13-stub union, including 41 weak-only matches; providers for the other 65 names and built-GSI dependency resolution remain unknown. Keep all vendor binaries and raw symbol names private.
