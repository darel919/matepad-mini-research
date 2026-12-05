# E175: QPR2 VNDK 31 provider inputs and GLES name candidates

**Capture date:** 2026-12-05  
**Goals:** G051, verify QPR2 VNDK 31 build inputs; G052, compare the stock Maleoon GLES imports with those provider snapshots.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.  
**Repository baseline:** `00350c2518c853f84e87b8f8ec565cc82129dd95`.

## Question and scope

Does the pinned Android 17 QPR2 source select the seven VNDK 31 providers used by the stock GLES dependency set, and do their prebuilt exports contain candidate names for the stock GLES imports? This is source-graph and static ELF metadata evidence. It does not establish a built APEX, generated namespace, ABI correctness or runtime loading.

## Pinned sources

| Repository | Commit | Use |
|---|---|---|
| `platform/prebuilts/vndk/v31` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` | ARM64 VNDK 31 provider modules and ELF snapshots |
| `platform/build/soong` | `dd2b84ae971545ef09410d658e19cc83722e4c9a` | `apex_vndk` provider collection |
| `platform/packages/modules/vndk` | `0016f0d25952b6a46be30a9ff8ce7d3afa6359f4` | `com.android.vndk.v31` declaration |
| `platform/bionic` | `1e1721d77f0129d8c097bc7a745c65cece499ae1` | libc, libdl and libm version-map labels |
| `platform/system/logging` | `c9c510f8657ae7a57295409d3c24301122c4105b` | liblog version-map label |
| `platform/frameworks/native` | `593e3052380a5890d9c5fcefcda1e7275f6a2c01` | libnativewindow version-map labels |

The manifest pin is documented in E166 and E170. `arm64/Android.bp` at the VNDK 31 pin has SHA-256 `033d154c2ba8e4f34bc55ae74baec5170728b2cb2d8fc90d14ba246ed00faa5b`. The five version-map files have the hashes below, computed after decoding their pinned Gitiles `?format=TEXT` responses.

| Version map | SHA-256 |
|---|---|
| `libc/libc.map.txt` | `bd567b22488cd517a99a0beb57c5053dc627454343af5b230fbb964f3d685bfe` |
| `libdl/libdl.map.txt` | `066e6d3f7ea4a46134f53265fa29b1eaa78a2acdb8163c9d90f790e5544db80f` |
| `libm/libm.map.txt` | `9110bf16eb2b73d1a3edb0e431c28e04f2c0161f071512d48b72a06365faa59e` |
| `liblog/liblog.map.txt` | `0f6863b6ac213350f96292402c0834c8fb89fa02042e960a80428304c0355019` |
| `libnativewindow/libnativewindow.map.txt` | `1f36382a7ffc5cf23e5813518981f10ab5f29ab8126f75756672c4dc250abf55` |

## Findings

- **Observed:** The pinned ARM64 `Android.bp` declares all seven dependencies as version 31 `vndk_prebuilt_shared` modules with `support_system_process: true`, sourced from `arch-arm64-armv8-a/shared/vndk-sp/`.
- **Observed:** QPR2 declares `com.android.vndk.v31` as an `apex_vndk` with `vndk_version: "31"`. Pinned Soong source gathers VNDK libraries and versioned list modules for the selected version. This establishes build-graph inputs, not that a product builds, packages or installs the APEX.
- **Observed:** The QPR2 source maps retain the version labels needed by E124: `LIBC` and `LIBC_N` for libc, `LIBC` for libdl and libm, `LIBLOG` for liblog, and `LIBNATIVEWINDOW` plus `LIBNATIVEWINDOW_PLATFORM` for libnativewindow. This checks label names in source maps only; it does not compare compiled QPR2 provider hashes or symbol definitions.
- **Observed:** A fresh read-only capture of `/vendor/lib64/egl/libGLES_v200.so` passed the four E094 identity-property guards and matched E122's SHA-256. The seven pinned VNDK 31 prebuilt providers were fetched from Gitiles into process memory and parsed with `scripts/elf_version_records/audit.py`. No binary was written to disk or executed.

| VNDK-SP provider | Source module lines | Provider SHA-256 | Unversioned import-name candidates | Non-weak | Weak-only |
|---|---:|---|---:|---:|---:|
| `android.hardware.graphics.common@1.0.so` | 3882–3940 | `f5afa1029e3e258d1f20679d581930505cd1bf69482df8a196f8d3c39784f7db` | 0 | 0 | 0 |
| `libc++.so` | 4754–4781 | `dfe00c553710df290c7dd0928ed6eafd906c276c68560c12be8bb97e137cbd98` | 71 | 30 | 41 |
| `libcutils.so` | 4805–4834 | `d03586f264eb85f9069653d45b85458fca045d6bf0eb77a2ba05b042b96de6e7` | 5 | 5 | 0 |
| `libion.so` | 5103–5129 | `abdcdaa78553907e33ab4156ea658fae3dd4ae9632e71d2d1d5997d640d93581` | 3 | 3 | 0 |
| `libutils.so` | 5236–5271 | `04ed727b5ca64b2b1599a37cd392bbb4e85e39e5288e475c9040d58ff2bebb52` | 1 | 1 | 0 |
| `libutilscallstack.so` | 5273–5308 | `b7db0c188dfed0547513519532396374ff85ccadfb5e94e40c2e34a62e691971` | 0 | 0 | 0 |
| `libz.so` | 5310–5335 | `68056ee2e644754f7693eb903b6fa51819b6655ff8a82a0c58e56aff3ff48e31` | 7 | 7 | 0 |

The seven-provider union has **87 distinct candidate import names**, 46 with at least one non-weak export and 41 with only weak exports. No candidate name appears in more than one of the seven providers. E125 records that all 270 normalized imported base names are unique, so these 87 names account for 87 of the 152 unversioned import entries in E162; the other 65 have no name candidate in this set. The 270-import consumer and its 118 versioned imports match E162's counts.

## Interpretation and limits

- **Inference:** The pinned QPR2 source can package these VNDK 31 snapshot inputs through the declared APEX build graph. Source availability does not prove a selected product includes them.
- **Inference:** The name candidates support further static comparison for 87 unversioned imports. A name match is not proof that the dynamic linker binds the import to this provider or that the calling ABI is compatible.
- The audit compares each unversioned imported name against eligible exports from all seven supplied provider files. It does not associate a name with a particular `DT_NEEDED` dependency or enforce linker search scope.
- **Unknown:** Provider resolution for the other 65 unversioned imports; generated QPR2 linker configuration; any built or installed VNDK 31 APEX; QPR2 compiled LLNDK provider symbols; EGL or Vulkan initialization; composer, mapper, allocator or gralloc operation; and rendering or acceleration.
- The zero candidate counts for `android.hardware.graphics.common@1.0.so` and `libutilscallstack.so` mean only that no eligible imported name matched their exports in this static comparison. Both remain direct `DT_NEEDED` dependencies in E122.
- The three `libion.so` name candidates do not show whether the driver calls ION APIs. E166 records Android 17's warning that vendor code using ION "should fail".
- This audit covers the 152 unversioned imports only. E171 records source-map label availability for the 118 versioned imports; per-symbol matching remains unavailable because the sanitized import records omit symbol identifiers.
- This step did not use the GSI artifact accessed earlier without completing the official agreement step. All findings derived from that artifact remain excluded from E168/E171. No GSI agreement decision is inferred.

## Reproduction and handling

From the repository root, run:

```sh
python3 scripts/elf_version_records/qpr2_vndk31_candidate_audit.py
```

The collector requires exactly one ready ADB target and the four exact E094 properties, reads only the E122 GLES path, and aborts unless its digest matches E122. It fetches only the seven pinned public AOSP provider paths with curl 8.7.1 using default TLS verification, checks their recorded SHA-256 digests, parses them in memory, and prints aggregate counts and digests without symbol names or device identifiers. It exits nonzero if the consumer, provider digests or aggregate candidate counts differ from this record. It rejects payloads above 128 MiB per ELF or 512 MiB total provider data; these are payload checks, not peak-memory guarantees. Tools: Python 3.14.4, curl 8.7.1, and Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141. No repository dependency was added. An initial Python `urllib` fetch failed certificate verification; the collector was changed to curl with default TLS verification, and the rerun succeeded.

**Privacy:** No serial, raw symbol names, private path, raw dump or binary is retained in this evidence. **License:** No binary is redistributed. The pinned Soong metadata assigns BSD, MIT and NCSA notices to `libc++`; Apache-2.0 notices to `libcutils`, `libutils` and `libutilscallstack`; and a Zlib notice to `libz`. `libion` and `android.hardware.graphics.common@1.0` have no explicit per-module `licenses` property or matching per-library notice in the checked revision; they inherit a broad package license set, so their exact attribution is unknown. This is not a license clearance.

**Evidence maturity:** L3 for pinned source build inputs and hash-anchored static candidate counts; the collector reproduced the recorded counts. GPT-6 Luna xhigh reviewed the scope, method and license wording and found the noted corrections resolved; the reviewer did not run the collector. No human validation recorded.  
**Goal status:** G051 advanced to source graph plus conditional linker admission; final package and namespace output remain unknown. G052 advanced to candidate-name matching only; provider ABI and graphics runtime remain unverified.

## Sources

- [E122: stock GLES dependency inventory](2026-12-04-stock-gles-elf-dependency-screen.md).
- [E123: Android 12 VNDK 31 dependency mapping](2026-12-04-stock-gles-vndk-name-mapping.md).
- [E124: stock GLES version labels](2026-12-04-stock-gles-version-label-screen.md).
- [E125: uniqueness and Android 12 provider-name comparison](2026-12-04-stock-gles-undefined-symbol-screen.md).
- [E162: per-symbol Android 12 ELF audit](2026-12-04-g020-per-symbol-elf-version-audit.md).
- [E166: QPR2 release target and manifest pin](2026-12-05-android17-release-target.md).
- [E170: VNDK 31 source preservation](2026-12-05-g051-vndk31-preservation.md).
- [E174: QPR2 VNDK 31 namespace route](2026-12-05-g051-qpr2-vndk31-linker-admission.md).
- [Pinned QPR2 VNDK 31 ARM64 modules](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp), especially lines 3882–3940, 4754–4781, 4805–4834, 5103–5129, 5236–5335.
- [Pinned package-wide license block](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/Android.bp#L8-L31).
- [Per-library license declarations for libc++](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/common/Android.bp#L29-L36), [libcutils](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/common/Android.bp#L92-L97), [libutils and libutilscallstack](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/common/Android.bp#L346-L359), and [libz](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/common/Android.bp#L370-L376).
- [Provider module license assignments and omissions](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L3882-L3940), [libc++](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L4754-L4781), [libcutils](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L4805-L4834), [libion](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L5103-L5129), [libutils](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L5236-L5271), [libutilscallstack](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L5273-L5308), and [libz](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/Android.bp#L5310-L5335).
- [VNDK 31 shared-library license notices](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/common/NOTICE_FILES/).
- [Pinned Soong `apex_vndk` collection](https://android.googlesource.com/platform/build/soong/+/dd2b84ae971545ef09410d658e19cc83722e4c9a/apex/vndk.go), lines 30–32, 76–98.
- [Pinned VNDK 31 APEX declaration](https://android.googlesource.com/platform/packages/modules/vndk/+/0016f0d25952b6a46be30a9ff8ce7d3afa6359f4/apex/Android.bp), lines 60–64.
- [QPR2 libc version map](https://android.googlesource.com/platform/bionic/+/1e1721d77f0129d8c097bc7a745c65cece499ae1/libc/libc.map.txt).
- [QPR2 libdl version map](https://android.googlesource.com/platform/bionic/+/1e1721d77f0129d8c097bc7a745c65cece499ae1/libdl/libdl.map.txt).
- [QPR2 libm version map](https://android.googlesource.com/platform/bionic/+/1e1721d77f0129d8c097bc7a745c65cece499ae1/libm/libm.map.txt).
- [QPR2 liblog version map](https://android.googlesource.com/platform/system/logging/+/c9c510f8657ae7a57295409d3c24301122c4105b/liblog/liblog.map.txt).
- [QPR2 libnativewindow version map](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/nativewindow/libnativewindow.map.txt).
