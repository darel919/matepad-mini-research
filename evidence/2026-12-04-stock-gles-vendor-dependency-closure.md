# E127: Stock GLES vendor-dependency DT_NEEDED closure screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, check whether the two nonstandard stock GLES dependencies declare further library names beyond E122's inventory.

**Research question:** Do `libc_secshared.so` or `libbishenggpucompiler_v200.so` declare direct dependencies outside E122's 15 `DT_NEEDED` names?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** E122's guarded GLES dependency inventory and E126's guarded locations and sizes for the two vendor libraries.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched the four E094 identity properties before streaming either file. It captured only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` into mode-0600 temporary files, parsed ELF dynamic metadata with GNU `readelf`, and removed the files afterward. It did not execute either binary or retain raw ELF output, serial, or file hashes.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; Python 3.14.4; macOS 27.2.1. Both guarded captures and both `readelf` calls exited 0; each `readelf` call had zero stderr bytes. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The ADB guard matched one ready device and all four E094 properties; the serial was not printed. Both captured file sizes match E126. `readelf --dynamic --wide` reported:

| Stock vendor library | SONAME | `DT_NEEDED` entries | RPATH/RUNPATH |
|---|---|---|---|
| `libc_secshared.so` | `libc_secshared.so` | `libc++.so`, `libc.so`, `libm.so`, `libdl.so` | None reported |
| `libbishenggpucompiler_v200.so` | `libbishenggpucompiler_v200.so` | `liblog.so`, `libc_secshared.so`, `libcutils.so`, `libc++.so`, `libm.so`, `libc.so`, `libdl.so` | None reported |

The union contains seven distinct names, all already present in E122's 15-entry GLES dependency inventory. Six names match the public VNDK inventories mapped in E123; the seventh is `libc_secshared.so`, the other captured vendor library. The `libbishenggpucompiler_v200.so` object directly declares `libc_secshared.so` as a dependency.

**Inference:** The declared direct dependency closure of these two nonstandard vendor libraries adds no library name beyond E122's recorded set. This reduces the chance that a newly named direct dependency explains E126's remaining unmatched base name, but does not exclude transitive lookup through the listed libraries or establish that any file is admitted to a GSI linker namespace.

**Limitations:** This screen covers only the two vendor libraries' `.dynamic` dependency entries and RPATH/RUNPATH tags. It does not inspect their own undefined symbols, verify locations or hashes for their dependencies, compare symbol versions, prove dependency loading order, evaluate Android linker namespaces, or establish GSI runtime behavior.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the seven declared dependency names are a subset of E122's 15 names, that six match E123's VNDK inventories and the seventh is the other vendor library, and that the report leaves namespace admission and runtime behavior unknown. It found no actionable issue. No edits were needed. No human validation was recorded.

## Reproduction

The wrapper ran `adb devices -l`, required exactly one ready device, and matched these guarded property reads to E094 before capture:

```sh
adb -s <private-serial> shell getprop ro.product.model
adb -s <private-serial> shell getprop ro.product.device
adb -s <private-serial> shell getprop ro.build.display.id
adb -s <private-serial> shell getprop ro.build.version.incremental
```

It streamed each named library with `adb -s <private-serial> exec-out cat <device-path>` into a mode-0600 temporary file, then ran:

```sh
/opt/homebrew/opt/binutils/bin/greadelf --dynamic --wide <private-ELF>
```

The sanitized results above are the only retained output. The collector kept no serial, raw binary, or full `readelf` output.

**Next:** E128 finds name matches for all non-weak undefined base names in the two vendor libraries against their declared direct-dependency export sets; 91 Bisheng imports match only weak definitions. Symbol-version compatibility and built-GSI resolution remain unknown. See [E128](2026-12-04-stock-gles-vendor-symbol-coverage.md).
