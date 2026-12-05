# E125: Stock GLES undefined-symbol screen against Android 12 provider files

**Capture date:** 2026-12-04

**Goal:** G010 and G007, screen the stock GLES ELF's undefined dynamic symbol names against the Android 12 VNDK 31 LLNDK stubs and VNDK-SP prebuilt providers matched in E123.

**Research question:** How many distinct required symbol names appear in the selected standard Android 12 provider exports?

**Inputs:** The E122 GLES ELF, identified by SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`, and the 13 pinned v31 LLNDK/VNDK-SP provider files mapped in [E123](2026-12-04-stock-gles-vndk-name-mapping.md).

**Authorization and scope:** The collector required exactly one ready ADB device and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094. It streamed only `/vendor/lib64/egl/libGLES_v200.so`, required its digest to match E122, and parsed `.dynsym` statically. The serial and symbol names were not retained. No binary was executed.

**External sources:** Android `prebuilts/vndk/v31` at commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`; the same pinned [`llndk-stub`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/llndk-stub/) and [`vndk-sp`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/vndk-sp/) directories used by E123.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4; macOS 27.2.1. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The guarded stream exited 0, returned 6,875,640 bytes, and matched E122's SHA-256. GNU `readelf --dyn-syms --wide` found 270 global undefined symbol rows, all strong and unique after normalization; no weak undefined symbols were found. The 13 pinned public provider files were downloaded from Gitiles into mode-0600 temporary files, inspected with the same command, and removed. An initial pass counted only non-weak definitions and found 164 names. A corrected pass included weak definitions; E125 reports the corrected result.

The corrected Python wrapper exited 0. All 14 `readelf` invocations exited 0 with zero stderr bytes, and all 13 curl fetches exited 0 with zero stderr bytes.

For the comparison, the parser kept globally or weakly bound undefined GLES names and default/protected defined provider names with `GLOBAL`, `WEAK`, or `GNU_UNIQUE` binding, removed any `@version` suffix, and compared unique base names. The LLNDK and VNDK-SP rows count matches with any eligible definition, including weak definitions; the combined totals separate non-weak matches from weak-only matches.

| Provider set | Files | Unique eligible export names | Non-weak matches | Weak-only matches | Any-binding matches |
|---|---:|---:|---:|---:|---:|
| LLNDK | 6 | 1,809 | 118 | 0 | 118 |
| VNDK-SP | 7 | 2,799 | 46 | 41 | 87 |
| Union of all 13 | 13 | Not counted separately | 164 | 41 | 205 of 270 |
| Not found in the selected union | — | — | — | — | 65 of 270 |

The normalized set of 270 imported base names has SHA-256 `6123429dc7af991d64ba54d8c795a5edf08adef89dbf6d6704a01c33daaaedf0`. No target name matched both stub classes. The names and full `readelf` output remain private. The two E122 dependencies without standard v31 inventory matches (`libc_secshared.so` and `libbishenggpucompiler_v200.so`) have no corresponding stub in this comparison.

**Inference:** 205 required base names match one or more of the selected standard provider files; 41 of those names match only weak definitions. The other 65 are absent from this 13-file export union; this does not show that they are unresolved.

**Limitations:** The comparison does not assign an import to a particular `DT_NEEDED` library, compare symbol versions or hashes, inspect the two unmatched libraries, or include other GSI/system/vendor libraries that could provide a symbol. The results do not establish successful linking or runtime loading. No GSI boot or graphics workload ran.

**Independent review:** A separate GPT-6-luna (max) reviewer requested explicit per-category binding counts, precise wording for weak-only matches, and correction of the next-step count. A follow-up rerun separated LLNDK and VNDK-SP non-weak/weak-only matches, found no cross-category overlap, and produced 164 non-weak, 41 weak-only, and 65 absent names. The reviewer confirmed that the updated categories and aggregate totals reconcile and that providers for the 65 absent names remain unknown. No reviewer edits were made. No human validation was recorded.

## Reproduction

The read-only ADB guard and digest comparison repeat E122's process; the raw ELF was held in a mode-0600 temporary file and removed after inspection. GNU `readelf --dyn-syms --wide` was run on that file and each matched public v31 provider file. The Gitiles responses were fetched with curl `?format=TEXT`, base64-decoded in memory, and written to private temporary files. The parser normalized symbol names by removing version suffixes, filtered on ELF binding, visibility, and `UND` index, counted set intersections, and hashed the sorted newline-joined GLES undefined-name set. It emitted only aggregate counts and the digest; it did not save or print the names.

**Next:** E126 compares those 65 names with exports from the two guarded stock vendor dependencies absent from the selected VNDK inventories. It finds 64 non-weak base-name matches with no overlap and leaves one name absent from the 15 scanned export sets; this does not establish resolution. See [E126](2026-12-04-stock-gles-vendor-export-screen.md).
