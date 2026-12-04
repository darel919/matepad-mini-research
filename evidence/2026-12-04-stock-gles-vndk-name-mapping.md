# E123: Stock GLES dependency names against Android 12 VNDK lists

**Capture date:** 2026-12-04

**Goal:** G010 and G007, classify E122's static dependency names against the Android 12 VNDK 31 package and pinned GSI `sphal` namespace source.

**Research question:** Which E122 `DT_NEEDED` names appear in the pinned LLNDK, VNDK-SP, and VNDK-core inventories, and how does Android 12's `sphal` generator link those classes?

**Inputs:** The 15 dependency names and five version-needs library names recorded in [E122](2026-12-04-stock-gles-elf-dependency-screen.md). No vendor ELF, ADB output, or private artifact was read in this step.

**External sources:** The Android `prebuilts/vndk/v31` repository `HEAD` resolved to commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` on 2026-12-04. The three checked directories are [`llndk-stub`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/llndk-stub/), [`vndk-sp`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/vndk-sp/), and [`vndk-core`](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/vndk-core/). The pinned Android 12 GSI [`sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/sphal.cc) is also used; E076 records its vendor search paths and the matching live stock configuration.

**Tools:** Git 2.54.0, curl 8.7.1, Python 3.14.4 standard library, macOS 27.2.1. No device query ran.

## Findings

**Observed:** `git ls-remote https://android.googlesource.com/platform/prebuilts/vndk/v31 HEAD` exited 0 and returned the commit above. Gitiles directory JSON was retrieved with curl and parsed in memory. Exact filename intersections with E122's `DT_NEEDED` set were:

| Pinned v31 directory | File entries | E122 matches |
|---|---:|---|
| `llndk-stub` | 22 | 6: `libc.so`, `libdl.so`, `liblog.so`, `libm.so`, `libnativewindow.so`, `libsync.so` |
| `vndk-sp` | 38 | 7: `android.hardware.graphics.common@1.0.so`, `libc++.so`, `libcutils.so`, `libion.so`, `libutils.so`, `libutilscallstack.so`, `libz.so` |
| `vndk-core` | 96 | 0 |
| No match in these three directories | — | 2: `libc_secshared.so`, `libbishenggpucompiler_v200.so` |

All five E122 version-needs library names (`libc.so`, `libdl.so`, `liblog.so`, `libm.so`, `libnativewindow.so`) match filenames in `llndk-stub`. This compares library names only; the version labels or required symbols were not compared with stub exports.

In the pinned `sphal.cc`, the APEX-binary branch requires `:vndksp` and links `LLNDK_LIBRARIES_VENDOR` to the system namespace when VNDK is available. The non-APEX branch links that LLNDK vendor set to the system namespace and links `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` through `vndk`. E076 separately records `/vendor/${LIB}/egl` among the namespace search paths, matching the location of the E122 GLES file.

**Inference:** Thirteen E122 names are present in the selected Android 12 VNDK 31 inventories: six LLNDK stub names and seven VNDK-SP names. Two names have no exact match in the three checked directories. The source-level link structure and filename matches are consistent with the standard LLNDK/VNDK-SP dependency classes used by the GSI `sphal` namespace.

**Independent review:** A separate GPT-6-luna (max) reviewer reproduced the pinned Gitiles counts and intersections, confirmed the `sphal.cc` branch description, and found no actionable issue with the claim boundaries or privacy handling. No reviewer edits were needed. No human validation was recorded.

**Limitations:** The directory comparison does not prove that a particular GSI image contains these libraries or generates linker lists containing these exact names. No symbol or version-label compatibility was checked. The two unmatched names are not identified by this comparison. No dependency was resolved from the target's live linker configuration, and no GSI boot, driver load, or graphics workload ran.

## Reproduction

The VNDK repository pin was checked with:

```sh
git ls-remote https://android.googlesource.com/platform/prebuilts/vndk/v31 HEAD
```

The exact-match script used for the three Gitiles `?format=JSON` responses was:

```python
import json
import subprocess

base = "https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/arch-arm64-armv8-a/shared/"
needed = {
    "android.hardware.graphics.common@1.0.so", "libion.so", "libc++.so",
    "libc_secshared.so", "libcutils.so", "libutils.so", "libutilscallstack.so",
    "libsync.so", "libz.so", "liblog.so", "libnativewindow.so",
    "libbishenggpucompiler_v200.so", "libm.so", "libc.so", "libdl.so",
}
for category in ("llndk-stub", "vndk-core", "vndk-sp"):
    url = f"{base}{category}/?format=JSON"
    raw = subprocess.run(["curl", "-fsSL", url], check=True, capture_output=True, text=True).stdout
    data = json.loads(raw[raw.index("\n") + 1:])
    files = {entry["name"] for entry in data["entries"] if entry["type"] == "blob"}
    print(category, len(files), sorted(needed & files))
```

The sanitized counts and intersections are shown above; raw responses were not retained. The pinned `sphal.cc` was retrieved with `curl --http1.1 --retry 2 -fsSL 'https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/sphal.cc?format=TEXT'`, base64-decoded in memory, and inspected around its `ctx.IsVndkAvailable()`, `LLNDK_LIBRARIES_VENDOR`, and `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` branches. The binary was not fetched or executed.

**Next:** E124 compares E122's per-library version-needs labels with the selected v31 stub metadata and Android 12 nativewindow source map. Keep imported-symbol coverage and dependency resolution in a built GSI open.
