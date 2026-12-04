# E133: Stock vendor ELF version-record hash reproducibility check

**Capture date:** 2026-12-04

**Goal:** G010 and G007, re-run E130's stock vendor version-record hash comparison with E132's retained parser.

**Research question:** Does the reusable parser reproduce E130's six matching vendor requirement/provider version hashes and 12 SysV ELF-hash field checks on fresh guarded captures?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** Fresh captures of the two vendor ELFs, E126's recorded sizes, the provider mapping in E127/E129, the Android 12 v31 commit pinned in E123, and E124's hashes for the required provider stubs.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The wrapper required exactly one ready device and matched all four E094 identity properties before reading either vendor file. It captured only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` into process memory, required their sizes to match E126, fetched only the three required LLNDK providers (`libc.so`, `liblog.so`, and `libm.so`), checked each provider's SHA-256 against E124, and passed the bytes to E132's parser. No raw binary or ELF record was written to disk. The wrapper retained only aggregate parser output; it did not print or retain a serial, version label, record hash, or full tool output. No binary was executed and no device state changed.

**External sources:** Three ARM64 LLNDK stubs from Android `prebuilts/vndk/v31` commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`. Each fetched file matched the corresponding SHA-256 in E124.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The guarded wrapper exited 0. Both ADB captures and all three curl requests exited 0 with empty stderr. No repository dependency changed.

## Findings

**Observed:** The one-ready-device check and four-property identity guard passed. Both fresh vendor captures matched E126's recorded sizes. The three fetched provider files matched E124's SHA-256 values. E132's parser reported:

| Target vendor ELF | Provider library | Requirements | Same-name provider definitions with equal hashes | Required and provider fields matching SysV ELF hash |
|---|---|---:|---:|---:|
| `libc_secshared.so` | `libc.so` | 1 | 1 | 2/2 |
| `libbishenggpucompiler_v200.so` | `libc.so` | 3 | 3 | 6/6 |
| `libbishenggpucompiler_v200.so` | `liblog.so` | 1 | 1 | 2/2 |
| `libbishenggpucompiler_v200.so` | `libm.so` | 1 | 1 | 2/2 |
| **Total** | 3 provider files | **6** | **6** | **12/12** |

The parser reported zero missing provider files, missing definitions, ambiguous definitions, hash mismatches, and SysV-hash mismatches. The result reproduces E130's aggregate counts with the retained parser. E130's original vendor record values and target-file hashes were not retained, so this is not a byte-for-byte comparison with its earlier inputs.

**Inference:** On fresh captures from the guarded target, the retained parser independently reproduces the six version-record name/hash matches and all 12 available SysV ELF-hash checks reported in E130.

**Limitations:** The provider stubs are selected static Android 12 v31 artifacts, not proven members of a generated GSI. This check does not compare per-symbol version indices, relocations, symbol ABI, exact device provider builds, linker namespace membership, or runtime loading. Matching version-record hashes do not establish successful linking or graphics operation.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the E130/E133 arithmetic is consistent and the report does not claim per-symbol compatibility or runtime loading. The parser path issue found in the same review was corrected and rechecked in E134. No human validation was recorded.

**Sources:** [E123](2026-12-04-stock-gles-vndk-name-mapping.md), [E124](2026-12-04-stock-gles-version-label-screen.md), [E126](2026-12-04-stock-gles-vendor-export-screen.md), [E127](2026-12-04-stock-gles-vendor-dependency-closure.md), [E129](2026-12-04-stock-gles-vendor-version-label-screen.md), [E130](2026-12-04-stock-gles-vendor-version-hash-screen.md), and [E132](2026-12-04-stock-gles-version-record-hash-screen.md).

**Next:** The static version-record reproducibility check is complete. Further GSI compatibility assessment needs a specific generated image and provider artifacts; it does not authorize sending or installing an image on the tablet.
