# E126: Stock GLES vendor-dependency export-name screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, check the two E122 stock dependencies that do not occur in the selected Android 12 VNDK inventories for base names absent from E125's standard-stub comparison.

**Research question:** Do the stock `libc_secshared.so` and `libbishenggpucompiler_v200.so` exports contain any of the 65 undefined base names absent from E125's selected LLNDK/VNDK-SP stub union?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** E122's GLES `DT_NEEDED` inventory, E123's pinned Android 12 VNDK 31 inventory, and E125's normalized set of 270 strong undefined base names. The two vendor libraries are the only E122 dependencies absent from E123's three checked VNDK directories.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094 before querying paths or reading files. A filename-only listing of E076's four `sphal` search directories found both vendor libraries under `/vendor/lib64`. The collector streamed only those two files and `/vendor/lib64/egl/libGLES_v200.so` to mode-0600 temporary files, required the GLES digest to match E122, parsed `.dynsym` statically, and removed the files afterward. No serial, raw binary, symbol name, or full `readelf` output was retained. No binary was executed.

**External sources:** The 13 public Android 12 VNDK 31 stubs are pinned to commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` and are listed in E123. No new public source was used.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4; macOS 27.2.1. All 16 `readelf` calls and 13 curl requests exited 0 with zero stderr bytes; the wrapper exited 0. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The guarded device check matched one ready device and all four E094 properties; the serial was not printed. The captured GLES file was 6,875,640 bytes and matched E122's digest. `ls -ln` reported `libc_secshared.so` at 60,728 bytes and `libbishenggpucompiler_v200.so` at 48,202,128 bytes.

The parser compared unique normalized dynamic-symbol base names. It removed `@version` suffixes and included default/protected defined symbols with `GLOBAL`, `WEAK`, or `GNU_UNIQUE` binding. All vendor matches below are non-`WEAK` definitions.

| Stock vendor dependency | Bytes | Eligible unique export names | Matches among E125's 65 absent names |
|---|---:|---:|---:|
| `libc_secshared.so` | 60,728 | 51 | 12 |
| `libbishenggpucompiler_v200.so` | 48,202,128 | 223 | 52 |
| Distinct union | — | — | 64; no overlap |

E125's target contained 270 strong undefined base names. The 13 selected public stubs matched 205; the two vendor files match 64 more by name, leaving one name absent from the combined export sets of the 13 stubs and two vendor files. None of the 64 vendor matches was weak-only. The raw symbol names and vendor-file hashes were not retained.

**Inference:** The two stock vendor ELF files provide export-name candidates for 64 of the 65 names absent from E125's selected public stub union. The remaining name has no base-name match in the 15 scanned export sets. This narrows the static inventory gap but does not establish which library satisfies any particular import or whether Android's linker resolves it.

**Limitations:** This is a base-name comparison only. It drops symbol version suffixes and does not compare version hashes, assign individual imports to a `DT_NEEDED` library, check every transitive dependency, or model the built GSI's generated linker namespace. A name match does not prove compatible type, version, visibility in the target namespace, or successful runtime resolution. The one absent name may be provided by an unscanned transitive or other library. No GSI image was linked or booted; no graphics workload ran.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the 12 + 52 = 64 match arithmetic, zero overlap, and 269/270 aggregate count. It found no actionable issue and confirmed that the remaining provider and runtime resolution stay unknown. No edits were needed. No human validation was recorded.

## Reproduction

The guarded command sequence was `adb devices -l`, followed by these identity queries using the privately held serial:

```sh
adb -s <private-serial> shell getprop ro.product.model
adb -s <private-serial> shell getprop ro.product.device
adb -s <private-serial> shell getprop ro.build.display.id
adb -s <private-serial> shell getprop ro.build.version.incremental
```

After those four values matched E094, the collector ran `adb -s <private-serial> shell ls -1 <E076-search-directory>` for each of `/odm/lib64`, `/vendor/lib64`, `/vendor/lib64/egl`, and `/vendor/lib64/hw`, then `adb -s <private-serial> shell ls -ln /vendor/lib64/libc_secshared.so` and `adb -s <private-serial> shell ls -ln /vendor/lib64/libbishenggpucompiler_v200.so`. It captured only the three named files with `adb -s <private-serial> exec-out cat <device-path>` into private temporary files. The GLES digest had to match E122 before symbol parsing. The 13 E123-pinned stubs were fetched from Gitiles `?format=TEXT` and GNU `readelf --dyn-syms --wide` was run on the private files. The sanitized result is in Findings; all capture, readelf, and curl operations exited 0, with zero stderr bytes reported for readelf and curl. The parser retained only counts and removed all temporary files. It did not print or save symbol names.

**Next:** E127 finds no direct dependency name beyond E122's 15-entry inventory in either vendor library. The one unmatched GLES base name still has no identified provider; keep built-GSI resolution unknown. See [E127](2026-12-04-stock-gles-vendor-dependency-closure.md).
