# E128: Stock vendor ELF direct-dependency symbol-name screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, statically compare each nonstandard stock GLES vendor dependency's undefined dynamic-symbol base names with exports from its declared direct dependencies.

**Research question:** Do the two vendor ELF files' own undefined base names occur in the selected standard v31 stub exports and, for Bisheng, the `libc_secshared.so` export set it declares as a dependency?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** The direct dependency lists in E127; the six corresponding Android 12 VNDK 31 stubs in E123; and the two stock vendor libraries captured under E126/E127.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched the four E094 identity properties before streaming either vendor file. It captured only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` to mode-0600 temporary files, verified their `DT_NEEDED` lists still matched E127, parsed `.dynsym` statically, and removed the files afterward. It fetched six pinned public stubs and used only those stubs plus `libc_secshared.so` as direct-dependency export sets. No serial, raw binary, symbol name, or full `readelf` output was retained. No binary was executed.

**External sources:** Six ARM64 LLNDK/VNDK-SP stubs from Android `prebuilts/vndk/v31`, pinned at commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` and identified in E123.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4; macOS 27.2.1. The final wrapper exited 0; all 10 `readelf` calls and six curl requests exited 0 with zero stderr bytes. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The guarded ADB check matched one ready device and all four E094 properties. Both vendor captures matched E126's recorded sizes. The collector parsed the two `DT_NEEDED` lists and stopped if either differed from E127. It fetched the four LLNDK stubs (`libc.so`, `libdl.so`, `liblog.so`, `libm.so`) and two VNDK-SP stubs (`libc++.so`, `libcutils.so`) from the pinned VNDK commit.

The parser removed `@version` suffixes and compared unique dynamic-symbol base names with `GLOBAL`, `WEAK`, or `GNU_UNIQUE` binding. For undefined imports it applied the binding filter without a visibility filter; for defined provider symbols it required default or protected visibility. It separated imports and provider definitions by weak versus non-weak binding. Each target was compared only with exports from its declared direct dependencies:

| Target vendor ELF | Direct dependency count | Non-WEAK undefined names | WEAK undefined names | Non-WEAK export-name matches | Weak-only matches | No name match |
|---|---:|---:|---:|---:|---:|---:|
| `libc_secshared.so` | 4 | 26 | 0 | 26 | 0 | 0 |
| `libbishenggpucompiler_v200.so` | 7 | 333 | 0 | 242 | 91 | 0 |

For `libc_secshared.so`, providers were the four pinned public stubs matching its dependencies. For Bisheng, providers were the six pinned public stubs and `libc_secshared.so`, matching its seven declared dependencies. All 333 Bisheng imports have at least one base-name match; 91 match only weak definitions in those provider sets. No raw names were retained.

An initial analysis also required default/protected visibility for undefined rows. Inspection found that E125 applies only a binding filter to undefined rows, so the comparison was rerun using that same rule. The corrected pass produced the same counts shown above.

The first wrapper attempt stopped before parsing because a local function name shadowed the `readelf` executable path. The second attempt parsed the vendor files but failed to fetch the first stub because the Gitiles path omitted a slash; curl exited 56. The URL was corrected to E123's exact pinned form and the final run succeeded. Temporary files were removed on each attempt. These failures made no device changes and produced no retained artifacts.

**Inference:** Under the selected direct-dependency export-name comparison, neither vendor ELF has an unmatched undefined base name. This removes one static name-coverage concern for the two vendor libraries but does not establish compatible symbol versions, ABI or actual Android linker resolution.

**Limitations:** The comparison strips symbol versions and does not compare hashes, symbol types, size, relocation semantics, library version identity, or generated GSI namespace membership. The 91 weak-only Bisheng matches are name candidates only. No target linker processed these files, and no GSI was booted.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the binding-only undefined-symbol filter, visibility-filtered definitions, direct-dependency mapping, and count reconciliation: 26/26 non-weak matches for `libc_secshared.so`, and 242 non-weak plus 91 weak-only matches for Bisheng. It found no actionable issue and confirmed that compatibility and runtime resolution remain unknown. No edits were needed. No human validation was recorded.

## Reproduction

The wrapper ran `adb devices -l`, required exactly one ready device, and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` against E094. It streamed only the two `/vendor/lib64` libraries using `adb -s <private-serial> exec-out cat <device-path>`, then ran GNU `readelf --dynamic --wide` and `readelf --dyn-syms --wide` on each private file. It fetched six stub files from E123's pinned Gitiles path with `curl -fsSL <pinned-stub-url>?format=TEXT`, decoded them to private mode-0600 temporary files, parsed their dynamic symbols, and removed all temporary files. The parser output only the aggregates above and exited 0.

**Next:** E129 finds six vendor version-needs label names in their corresponding direct-provider definitions. Version-record hashes, ABI compatibility, and built-GSI loading remain unchecked. See [E129](2026-12-04-stock-gles-vendor-version-label-screen.md).
