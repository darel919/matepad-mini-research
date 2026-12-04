# E160: G019 stock GLES unmatched-import classification

**Goal ID:** G019  
**Capture date:** 2026-12-04  
**Repository baseline:** `f96502bfb23d92d3b0b250d5590961a1bd3aa64a`  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental `104.3.0.118C301`.

## Research question

What is the ELF metadata and provider-name status of the one stock GLES undefined base name that E126 did not find in the 13 selected Android 12 stubs or the two inspected stock vendor dependencies?

## Inputs and provenance

The guarded read-only collector required exactly one ready ADB target and matched the four target properties recorded in E094 before reading the three previously examined libraries. The GLES capture was 6,875,640 bytes and matched E122 SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`. The two vendor dependency captures matched E126's recorded sizes, 60,728 and 48,202,128 bytes.

The 13 Android 12 ARM64 LLNDK/VNDK-SP stubs were fetched from the `prebuilts/vndk/v31` Gitiles revision pinned in E123 (`1a059a5a203352d3e0c2fd3ccff5719cc37fc340`). A follow-up digest check read the five expected hashes from E124 and matched all five corresponding LLNDK stubs. The vendor binaries and fetched stubs were kept in mode-0600 temporary files and removed after analysis. No binary was executed. No serial, raw symbol name, raw binary, or full `readelf` output was retained.

**Tool versions:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU readelf 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1.

## Method and commands

After `adb devices -l` and the four exact-model/build `getprop` guards, the collector streamed only the three E122/E126 library paths using `adb -s <private-serial> exec-out cat <allowlisted-path>`. It fetched the 13 pinned stub files with `curl --http1.1 --retry 2 -fsSL <pinned-Gitiles-URL>?format=TEXT`, decoded the responses, and inspected dynamic symbols with `greadelf --dyn-syms --wide <private-ELF>`. It inspected the GLES version-need table with `greadelf --version-info --wide <private-GLES-ELF>`.

The one-off Python wrapper enforced the exact target guard, file size and digest checks, and the E125/E126 normalization rules. It compared unique base names after removing ELF version suffixes. Provider exports were limited to `GLOBAL`, `WEAK`, or `GNU_UNIQUE` symbols with default or protected visibility. The Python wrapper was not retained as a reusable project tool.

**Commands and status:** The target guard, three ADB streams, 13 Gitiles fetches, 16 dynamic-symbol reads, and one version-info read exited 0. The three stream stderr lengths, 13 curl stderr lengths, and 17 readelf stderr lengths were zero. The five-stub E124 hash recheck matched all five hashes.

## Observed

- The normalized undefined-symbol set contains 270 unique names and reproduces E125's set digest `6123429dc7af991d64ba54d8c795a5edf08adef89dbf6d6704a01c33daaaedf0` when sorted names are joined with newline characters and no trailing newline.
- All 270 undefined imports are strong; no weak undefined import rows were found.
- The 13 standard stubs match 205 names: 164 through non-weak exports and 41 only through weak exports. The other 65 names remain absent from that stub union.
- The two stock vendor dependencies add 64 non-weak name matches among those 65. Their match set has no overlap; one of the 270 imports has no base-name match in the combined 15 inspected export sets. Combined coverage is 269/270 by name.
- The remaining import is dynamic-symbol-table entry 257: `FUNC`, `GLOBAL`, `DEFAULT`, `UND`. It appears once and has a version requirement with label `LIBNATIVEWINDOW_PLATFORM`, version index 8, mapped by the ELF version-needs table to `libnativewindow.so`. Its `GLOBAL` binding makes it a strong import.
- E124 records that the selected v31 `libnativewindow.so` LLNDK stub is unversioned, while the pinned Android 12 source version map defines `LIBNATIVEWINDOW_PLATFORM`. The exact stub hash matched E124 in this capture.

## Inference

The remaining GLES import is a strong function requirement associated with `libnativewindow.so`; its base name is absent from the inspected stub and stock vendor export sets. G019 classifies it as absent from the examined provider set. E124's source map shows that Android 12 source declares the version label. The generated system image's export and linker behavior remain unknown.

## Unknown and not tested

The raw symbol name remains private. The actual generated `libnativewindow.so` provider, exact symbol-version hash/definition, GSI namespace eligibility, dynamic linker resolution, GLES initialization, and graphics acceleration remain unknown. No GSI was linked or booted, and no vendor binary was executed.

## Limitations and corrections

The result covers static names and ELF metadata. ABI compatibility, provider ordering, linker namespace visibility, runtime loading, and GPU operation remain untested. E127 bounds the two vendor libraries' declared direct dependency names; other runtime providers remain possible.

An initial digest pass added a final newline and did not match E125; the corrected newline-join convention, without a trailing newline, reproduced E125's digest. A separate five-stub digest check initially used a mistyped expected literal; the follow-up loaded the reference hashes directly from E124 and verified all five. Neither issue changed the symbol coverage result.

**Evidence maturity:** L4 for this bounded, independently reproduced offline static classification.  
**Independent review:** A separate GPT-6-Luna reviewer independently repeated the exact target guard and fresh read-only capture, reproduced the GLES digest, 270-import set digest, provider counts and unmatched-symbol metadata, and found no actionable corrections. No human validation recorded.  
**Privacy assessment:** The report omits the raw import name, serial, raw ELF files, and full tool output.  
**Goal status:** Complete for the bounded G019 static classification; generated-provider and runtime compatibility remain unresolved.  
**Next:** Continue with G021 by inspecting an attributable, legally available Android 12 `libnativewindow.so` provider; then use G020 to formalize per-symbol version association.

## Sources

- [E122: stock GLES dependency screen](2026-12-04-stock-gles-elf-dependency-screen.md)
- [E123: VNDK 31 dependency inventory](2026-12-04-stock-gles-vndk-name-mapping.md)
- [E124: GLES version-needs labels](2026-12-04-stock-gles-version-label-screen.md)
- [E125: GLES undefined-symbol screen](2026-12-04-stock-gles-undefined-symbol-screen.md)
- [E126: vendor export-name screen](2026-12-04-stock-gles-vendor-export-screen.md)
- [E127: vendor dependency closure](2026-12-04-stock-gles-vendor-dependency-closure.md)
- [E128: vendor dependency symbol coverage](2026-12-04-stock-gles-vendor-symbol-coverage.md)
