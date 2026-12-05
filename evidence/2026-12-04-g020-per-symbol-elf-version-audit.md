# E162: G020 per-symbol ELF version compatibility audit

**Goal ID:** G020  
**Capture date:** 2026-12-04  
**Repository baseline:** `f96502bfb23d92d3b0b250d5590961a1bd3aa64a`  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental `104.3.0.118C301`.

## Research question

Can each eligible undefined symbol in the guarded stock GLES ELF be associated with its required GNU ELF symbol version and classified against the selected Android 12 provider set?

## Inputs and provenance

The consumer was the 6,875,640-byte stock GLES ELF recorded in E122. Its SHA-256 matched `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`.

The private provider directory contained 15 ELF files: five selected LLNDK stubs, seven VNDK-SP prebuilt providers, the two stock vendor dependencies listed in E123/E126, and the compiled `libnativewindow.so` extracted from the official Android 12 `aosp_arm64-exp` image in E065/E161 in place of the unversioned LLNDK stub. The 12 fetched LLNDK/VNDK-SP files came from the E123-pinned `prebuilts/vndk/v31` commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`. Four versioned LLNDK stub hashes matched E124. The two stock vendor files were recaptured only after the E094 four-property guard matched; their sizes matched E126. The compiled nativewindow provider matched E161's recorded digest. All binaries remained in mode-restricted private temporary storage and were not executed.

**Tools:** Python 3.14.4 standard library; curl 8.7.1; Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; macOS 27.2.1. No repository dependency changed.

## Method

The retained standard-library parser in `scripts/elf_version_records/audit.py` now parses ELF64 little-endian dynamic symbol tables and their linked GNU symbol-version tables. It maps each undefined symbol's version index through its own ELF's version-needs records, and each defined provider symbol's index through that provider's version definitions. It compares version names and hashes, not indices across different ELF files. The parser records symbol binding, type, visibility, weak version flags, and the Versym hidden bit. Defined index-0 symbols are excluded from export candidates; an undefined index-0 symbol remains an unversioned import.

An import is optional when its ELF binding is weak or its version-need flags include `VER_FLG_WEAK`. Provider exports must be defined `GLOBAL`, `WEAK` or `GNU_UNIQUE` symbols with default or protected visibility. A versioned import is compared with the library named by its version-needs record. The eight classifications are exact symbol/version candidate, name match with unresolved version, version mismatch, weak-only provider candidate, multiple ambiguous provider candidates, missing provider, unversioned import and insufficient metadata.

The `--symbols` CLI scans only top-level provider ELF files in the selected directory, rejects provider symlinks, limits each ELF to 128 MiB, and caps the directory at 256 files and 512 MiB total. It prints aggregate counts only; names and temporary paths stay in process memory or private storage. The previous library-level CLI remains available.

Reproduction from the repository root:

```sh
python3 scripts/elf_version_records/audit.py --symbols <private-consumer-ELF> <private-provider-directory>
python3 scripts/test_elf_version_records.py
```

The first command exited 0 with empty stderr. The second ran 24 synthetic tests and passed. `git diff --check` and Python bytecode compilation also passed. A module-form unittest invocation failed during import because the repository's sibling-import test files are run directly; the direct-script invocation above passed.

The provider fetches used `curl --http1.1 --retry 4 --retry-all-errors -fsSL` on the pinned Gitiles `?format=TEXT` files. The two vendor captures used `adb -s <private-serial> exec-out cat` on the E126 allowlisted paths after `adb devices -l` and the four E094 property checks. Each final fetch and capture exited 0 with empty stderr; the captured vendor file lengths matched E126. A first fetch attempt stopped at a Gitiles request and left a private partial stage; the resumed fetch completed before the ADB target guard ran.

## Observed

The analyzer classified all 270 eligible stock GLES undefined imports. All 270 are required imports; none is weak-only at the import or version-need level.

| Classification | Imports |
|---|---:|
| Exact symbol and version candidate | 118 |
| Unversioned import | 152 |
| Name match with unresolved version | 0 |
| Version mismatch | 0 |
| Weak-only provider candidate | 0 |
| Multiple ambiguous provider candidates | 0 |
| Missing provider | 0 |
| Insufficient metadata | 0 |

The 118 exact candidates divide across the required provider libraries as follows: 103 from `libc.so`, 4 from `libdl.so`, 2 from `liblog.so`, 5 from `libm.so`, and 4 from the compiled app-testing `libnativewindow.so`. All 152 remaining imports have no per-symbol version requirement and receive the `unversioned import` classification. The CLI reported 15 provider files, zero provider parse errors, and `all_imports_classified: true`.

## Inference

For this selected provider set, every versioned stock GLES import has one exact symbol-name, version-label and version-hash candidate in its named provider. The tool assigns a defensible classification to every eligible import without treating an unversioned import as a version match. E161's compiled Android 12 app-testing provider supplies the four nativewindow candidates, including the import classified by G019.

## Limitations and unknowns

This is a static ELF metadata comparison. It does not establish function or object ABI compatibility, calling convention, relocation compatibility, provider SONAME identity, Android linker search order, namespace admission, dependency load order, successful linking, runtime loading, GLES initialization or graphics acceleration. The other provider artifacts are selected VNDK 31 prebuilt providers and stock vendor files; their presence in a generated or signed compliance image is not established. The compiled nativewindow provider is from the app-testing image, not the separately identified signed compliance target.

The 152 unversioned imports are not assigned to a specific `DT_NEEDED` provider by this audit. This result does not replace G022's namespace and search-scope model.

## Independent review

A separate GPT-6-Luna reviewer audited the parser and tests, independently ran the synthetic suite, and reproduced the sanitized 270-import result. It found that a defined symbol with Versym index 0 could be considered a candidate. The parser now excludes that local-version definition, and a regression fixture verifies it classifies as missing. The reviewer rechecked the fix and confirmed the counts remain unchanged: 24/24 tests pass, 118 exact version candidates, 152 unversioned imports, zero optional imports and no provider parse errors. No human validation is recorded.

**Evidence maturity:** L4 for the bounded, independently audited static classification of this consumer and provider set.  
**Privacy assessment:** Public results contain aggregate counts only. Raw symbol names, ADB serial, provider binaries, complete tool output and private temporary paths were not published.  
**Goal status:** Complete for the scoped per-symbol static compatibility analysis. Android linker and runtime compatibility remain untested.  
**Next:** Use E162 as input to G022; retain G016/G017 as independent VINTF tasks.

## Sources

- [E122: stock GLES dependency screen](2026-12-04-stock-gles-elf-dependency-screen.md)
- [E123: pinned Android 12 VNDK inventory](2026-12-04-stock-gles-vndk-name-mapping.md)
- [E124: version-needs labels and LLNDK hashes](2026-12-04-stock-gles-version-label-screen.md)
- [E126: stock vendor export screen](2026-12-04-stock-gles-vendor-export-screen.md)
- [E160: G019 unmatched-import classification](2026-12-04-g019-gles-unmatched-import.md)
- [E161: compiled Android 12 nativewindow provider](2026-12-04-g021-nativewindow-provider.md)
- [E175: QPR2 VNDK 31 provider inputs and GLES name candidates](2026-12-05-g051-qpr2-vndk31-provider-candidates.md)
- [LSB Core 5.0 ELF symbol-version specification, page 42](https://refspecs.linuxbase.org/LSB_5.0.0/LSB-Core-generic/LSB-Core-generic.pdf#page=42), accessed 2026-12-04.
- [LLVM ELF constants at pinned commit](https://llvm.googlesource.com/llvm-project/llvm/%2B/b4656fe19c50f9b0c8af4366cea0d887d956bf52/include/llvm/BinaryFormat/ELF.h), accessed 2026-12-04.
- [GNU binutils ELF version constants at pinned commit](https://gnu.googlesource.com/binutils-gdb/%2B/37f7f684de0e53c8add5ff43d73082bf98985321/include/elf/common.h), accessed 2026-12-04.
- [LLVM LLD handling of Versym index 0 at pinned commit](https://fuchsia.googlesource.com/third_party/llvm-project/%2B/c61ea75c026b80da141fcfec024faf896fd5c05a/lld/ELF/InputFiles.cpp), accessed 2026-12-04.
