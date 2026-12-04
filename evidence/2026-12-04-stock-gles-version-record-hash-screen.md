# E132: Stock GLES version-record hash screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, compare the stock GLES library's ELF version-needs hashes with the selected Android 12 v31 provider-stub definitions.

**Research question:** For each version requirement in E122's `libGLES_v200.so`, does the corresponding pinned provider stub contain a same-named version definition with an equal ELF hash, where that stub has version definitions?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094. It streamed only `/vendor/lib64/egl/libGLES_v200.so` into process memory and required its size and SHA-256 to match E122 before parsing. No serial, raw binary, version label, hash value, or full tool output was retained. Five pinned public v31 stubs were fetched and checked against E124's digests. No binary was executed and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The new parser is [scripts/elf_version_records/audit.py](../scripts/elf_version_records/audit.py); synthetic tests are in [scripts/test_elf_version_records.py](../scripts/test_elf_version_records.py). No repository dependency changed.

## Method

The parser accepts ELF64 little-endian files, reads the section table and linked string tables, and follows the `Verneed.vn_next` record chain separately from each `Verneed.vn_aux` / `Vernaux.vna_next` auxiliary chain. It likewise follows `Verdef.vd_next` separately from `Verdef.vd_aux` / `Verdaux.vda_next`. It compares each required name/hash pair with the primary name/hash in the corresponding provider definition and computes the SysV ELF hash for the required and matched provider names. Its output contains only aggregate counts and provider library basenames.

The first parser attempt treated `vn_next` as if it had to skip past the associated auxiliary entries. A sanitized boundary check on the E122-verified file found five top-level version-needs records and seven auxiliary records; four nonterminal `vn_next` links ended before the associated auxiliary chain. The parser was corrected to follow the two offset chains independently, consistent with the ELF version-record layout in the [Linux Foundation LSB Core 5.0 specification](https://refspecs.linuxfoundation.org/LSB_5.0.0/LSB-Core-generic/LSB-Core-generic.pdf#page=42). Synthetic fixtures now include separated top-level and auxiliary chains.

## Findings

**Observed:** The read-only capture matched E122's 6,875,640-byte size and SHA-256. All five provider stubs were fetched from the pinned Android `prebuilts/vndk/v31` commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`; each decoded file matched its E124 SHA-256. All five curl requests exited 0 with empty stderr. The parser found seven version requirements:

| Provider library | Requirements | Same-name provider definitions with equal hashes | Requirements without a stub definition |
|---|---:|---:|---:|
| `libc.so` | 2 | 2 | 0 |
| `libdl.so` | 1 | 1 | 0 |
| `liblog.so` | 1 | 1 | 0 |
| `libm.so` | 1 | 1 | 0 |
| `libnativewindow.so` | 2 | 0 | 2 |
| **Total** | **7** | **5** | **2** |

The five requirements with provider definitions have equal requirement/provider hashes. All seven required hash fields and all five matched provider-definition hash fields equal the SysV ELF hash of their respective version names: 12/12 field checks pass. All five provider files were present; no duplicate candidate definition or hash mismatch was found. The two requirements without a stub definition are from `libnativewindow.so`; E124 found that its selected LLNDK stub is unversioned and that Android 12's `libnativewindow.map.txt` source defines both labels. E132 does not infer a binary provider hash from that source map.

**Observed:** `python3 -m unittest scripts.test_elf_version_records` initially failed during import because the repository's sibling-import test files are run directly. The established direct-script form, `python3 scripts/test_elf_version_records.py`, then ran eight synthetic tests and passed.

**Inference:** The selected v31 stubs provide version-record hash matches for the `libc.so`, `libdl.so`, `liblog.so`, and `libm.so` requirements. The two nativewindow requirements have source-level labels in E124 but no version-definition records in the selected unversioned stub. This static result does not establish which exact libraries a generated GSI contains or how its dynamic linker will resolve the GLES library.

**Unknown:** Per-symbol version assignment and compatibility, exact provider build identity, runtime resolution in a built GSI, graphics initialization, and acceleration.

**Limitations:** The comparison uses the Android 12 v31 stubs as selected static metadata. It does not inspect a built GSI's provider files or linker namespace, compare versioned symbol relocations, link the ELF, or boot a GSI. E130's original vendor-library hash parser and raw values remain unavailable; E132 does not claim to have reproduced E130's vendor counts.

**Sources:** [E122](2026-12-04-stock-gles-elf-dependency-screen.md), [E124](2026-12-04-stock-gles-version-label-screen.md), [E130](2026-12-04-stock-gles-vendor-version-hash-screen.md), [Android v31 stub pin](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/llndk-stub/), and the [LSB Core 5.0 ELF versioning specification](https://refspecs.linuxfoundation.org/LSB_5.0.0/LSB-Core-generic/LSB-Core-generic.pdf#page=42) (accessed 2026-12-04).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the requirement/provider arithmetic, independent record/auxiliary chain handling, SysV hash fields, and the limits on per-symbol and built-GSI claims. It identified an untrusted-provider-path issue in the parser CLI; E134 records the containment fix and regression tests. A follow-up review confirmed the fix. No human validation was recorded.

**Next:** E133 reproduces E130 with the retained parser, and E134 addresses the parser's provider-path risk. The static hash checks are complete; further GSI compatibility work needs identified generated-image provider artifacts, while per-symbol compatibility and runtime loading remain unknown.
