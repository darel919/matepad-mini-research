# E124: Stock GLES version-needs label screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, map the E122 version-needs labels to their libraries and compare them with Android 12 VNDK 31 LLNDK stub metadata and the pinned `libnativewindow` source map.

**Research question:** Which libraries and version labels does the stock GLES ELF require, and are those labels represented in the selected Android 12 source and stub metadata?

**Inputs:** E122's private ELF digest and recorded version-needs label set. The source-level dependency names were collected again from the same guarded path and required to match E122's SHA-256 before parsing. No raw ELF or `readelf` output was retained.

**External sources:** Android `prebuilts/vndk/v31` at commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`, resolved from `HEAD` on 2026-12-04. The five checked ARM64 [`llndk-stub` objects](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/llndk-stub/) correspond to the five version-needs libraries. Android 12 GSI [`libnativewindow.map.txt`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/libs/nativewindow/libnativewindow.map.txt) and [`Android.bp`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/libs/nativewindow/Android.bp) show its version labels and LLNDK stub configuration. The `platform/build/soong` `android12-gsi` branch resolved to commit `237255bdd398a46bdeb3f3c16e4385bbdc46ede1` on 2026-12-04; its [`llndk_library.go`](https://android.googlesource.com/platform/build/soong/+/237255bdd398a46bdeb3f3c16e4385bbdc46ede1/cc/llndk_library.go) and [`library.go`](https://android.googlesource.com/platform/build/soong/+/237255bdd398a46bdeb3f3c16e4385bbdc46ede1/cc/library.go) define and apply the `Unversioned` setting. The framework files are pinned to the `platform/frameworks/native` commit recorded in `docs/sources.md`.

**Tools:** Git 2.54.0; Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4; macOS 27.2.1. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The collector required exactly one ADB device entry in the ready state, then matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094 before reading `/vendor/lib64/egl/libGLES_v200.so`. The serial was not printed or retained. The read-only stream exited 0, returned 6,875,640 bytes, and matched E122's SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`. GNU `readelf -V --wide` exited 0 with empty stderr. Its version-needs entries are:

| Required library | E122 version labels required |
|---|---|
| `libc.so` | `LIBC`, `LIBC_N` |
| `libdl.so` | `LIBC` |
| `liblog.so` | `LIBLOG` |
| `libm.so` | `LIBC` |
| `libnativewindow.so` | `LIBNATIVEWINDOW`, `LIBNATIVEWINDOW_PLATFORM` |

The five public LLNDK stub files were retrieved from the pinned v31 commit, held in mode-0600 temporary files, inspected with `readelf -V --wide`, and then removed. The `libc.so`, `libdl.so`, `liblog.so`, and `libm.so` stubs define each label required by E122. The `libnativewindow.so` LLNDK stub reports no version information. The stub file SHA-256 values were:

```text
libc.so            d57577969ed1325f6231810c29d97172529945de5dd7a0b244d2c6d3417e0a37
libdl.so           bddd6f05f1c922fd66bfb8f36f5933dabd9db648f3bd6943ea569d8340bdb30b
liblog.so          e0099f476029f7443ba1829daa7100becd03ae08a3e3cd957034add9003c6eae
libm.so            c421a7ae7bd48f7485ff71df6763190dc2d830ca15c277c4755f9e9832735eae
libnativewindow.so 0e2bfc61db8b5603e270e5677ca9b71e80fcfae53f678bd380846de47475ed5c
```

The Android 12 GSI `libnativewindow.map.txt` source defines both `LIBNATIVEWINDOW` and `LIBNATIVEWINDOW_PLATFORM`. Its `Android.bp` applies that file as the library's `version_script` and sets `llndk.unversioned: true` for the LLNDK stub. The pinned Soong source documents `Unversioned` as whether the system library uses symbol versions and omits the generated version script from the LLNDK stub when the property is true. This matches the stub's lack of version definitions while the Android 12 library source declares both labels.

**Inference:** E122's version-needs labels have source-level matches in the selected Android 12 ABI metadata: the four other LLNDK stubs define the required names, while the nativewindow source version map defines both nativewindow names. The unversioned LLNDK stub is not evidence that those nativewindow labels are absent from the Android 12 library implementation.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the guarded digest match, per-library label mapping, v31 stub definitions, and the explanation for the unversioned nativewindow LLNDK stub. It found no actionable issue and confirmed that E124 does not claim runtime compatibility. No reviewer edits were needed. No human validation was recorded.

**Limitations:** This is a version-label name comparison. It does not compare imported symbol names or symbol-version hashes, inspect the target or GSI's runtime `libnativewindow.so`, or establish that a specific built GSI exports these labels. The source branch snapshots do not identify the exact source used for a particular built image. It does not establish dependency resolution or graphics runtime behavior. The two E122 dependencies unmatched to standard VNDK inventories remain unidentified.

## Reproduction

The guarded ADB read repeated E122's device-count and four-property checks and required the read file's SHA-256 to equal the E122 digest before analysis. The temporary ELF was mode 0600 and removed after `readelf -V --wide` returned the five library-to-label mappings above. No serial, raw binary, or full `readelf` output was saved.

Each v31 LLNDK stub was retrieved from its pinned Gitiles path with `?format=TEXT`, base64-decoded into a mode-0600 temporary file, and inspected with GNU `readelf -V --wide`. `git ls-remote https://android.googlesource.com/platform/build/soong refs/heads/android12-gsi` returned commit `237255bdd398a46bdeb3f3c16e4385bbdc46ede1`. The Android 12 GSI `libnativewindow.map.txt`, `Android.bp`, and pinned Soong sources were retrieved with Gitiles `?format=TEXT` and inspected in memory. No downloaded file was executed.

**Next:** E125 compares normalized imported dynamic symbol names with the matched LLNDK/VNDK-SP stub exports. It leaves provider identity for unmatched names and runtime loading unknown.
