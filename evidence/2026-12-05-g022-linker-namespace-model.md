# E165: Android linker namespace model for stock GLES

**Evidence date:** 2026-12-05  
**Capture date:** 2026-12-04, as recorded in the filtered capture  
**Goal ID:** G022  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental `104.3.0.118C301`.

## Research question

Can the guarded stock linker configuration and pinned Android 12 source establish namespace-policy admission for the stock 64-bit GLES dependency graph, while keeping provider-file presence, ELF symbol evidence and runtime resolution separate?

## Method and provenance

The previously owner-authorized read-only ADB flow required exactly one ready target and matched the four MLR-W09/HWMLR/build properties recorded in E094 before reading `/linkerconfig/ld.config.txt`. The 141,666-byte stream had SHA-256 `e94f38dfc7de30036dbc27cd16df7416738439ac81dfa6bd416246010eab24a9`. The collector parsed only the allowlisted namespace fields in memory and retained the filtered metadata privately. The raw linker configuration was not stored in Git. No device state changed.

A second guarded read-only query searched the E122 dependency names under `/odm/lib64`, `/vendor/lib64`, `/vendor/lib64/egl` and `/vendor/lib64/hw`. Only `libc_secshared.so` and `libbishenggpucompiler_v200.so` had same-namespace file matches, both under `/vendor/lib64`. The query recorded no permission-denied result; this directory-bounded lookup does not establish global absence for the other names.

The pinned Android 12 GSI linkerconfig source is commit `f64a744a148895c0fbc824f717785e0d68d560b9`. Its `sphal.cc`, `vndk.cc` and `systemdefault.cc` define the namespace paths and link classes used in the candidate source model. Android's linker-namespace documentation describes namespace fallback, shared-library allowlists, path isolation and boot-time generation of `/linkerconfig/ld.config.txt`. The generated candidate file is not available, so E165 compares shared source-level rules and the captured stock `[system]` section rather than claiming an exact generated candidate config.

The stock GLES ELF and its direct dependencies come from E122/E127. Android 12 VNDK classifications come from E123. Per-symbol and version evidence comes from E160–E162, including the compiled `libnativewindow.so` in E161's official `aosp_arm64-exp` app-testing image. No vendor binary was executed. A private binary-copy attempt ran out of host storage, so the follow-up symbol/API inspection used the guarded stream in memory; no raw ELF or symbol names were retained.

## Captured stock configuration and Android 12 source model

| `[system]` `sphal` field | Guarded stock capture | Pinned Android 12 source model | Match |
|---|---|---|---|
| `isolated` / `visible` | `true` / `true` | `true` / `true` for the standard system section | Yes |
| `search.paths` | `/odm/${LIB}`, `/vendor/${LIB}`, `/vendor/${LIB}/egl`, `/vendor/${LIB}/hw` | Same ordered paths | Yes |
| `permitted.paths` | `/odm/${LIB}`, `/vendor/${LIB}`, `/system/vendor/${LIB}` | Same ordered paths | Yes |
| `links` | `rs`, `default`, `vndk`, `com_android_neuralnetworks` | Same order in the system-section profile | Yes |

For a 64-bit process, `${LIB}` expands to `lib64`. The stock `default` namespace searches `/system/${LIB}` first. The stock and source-model `vndk` search paths match in order: `/odm/${LIB}/vndk-sp`, `/vendor/${LIB}/vndk-sp`, `/apex/com.android.vndk.v31/${LIB}`, `/odm/${LIB}`, `/vendor/${LIB}`. The pinned `systemdefault.cc` puts `/system/${LIB}` first; later default paths can depend on the generated runtime/product configuration.

The model in [`scripts/linker_namespace/model.py`](../scripts/linker_namespace/model.py) reads a private filtered capture, preserves `=` and `+=` ordering, models isolated search and permitted paths, checks link allowlists, and keeps target-file presence as a separate field. Its candidate profile models the E122 dependency names against the pinned Android 12 `sphal` source and E123's VNDK 31 classes. It does not reconstruct every generated namespace or runtime-selected path.

## Dependency graph and namespace admission

```text
libGLES_v200.so [sphal]
├── 6 LLNDK names ── shared_libs allowlist ──> default
├── 7 VNDK-SP names ─ shared_libs allowlist ─> vndk
└── 2 vendor-private names ─ local search path ─> sphal

libbishenggpucompiler_v200.so ──> libc_secshared.so
libc_secshared.so ─────────────> libc++.so, libc.so, libm.so, libdl.so
libbishenggpucompiler_v200.so ──> liblog.so, libcutils.so, libc++.so,
                                  libm.so, libc.so, libdl.so
```

All 15 direct `DT_NEEDED` names pass the relevant route and name-filter checks under both the observed stock `[system]` rules and the pinned source model. For linked namespaces, this is conditional on a provider file being present in that namespace's search or permitted paths. The two vendor-private names are found in the local `/vendor/lib64` search path. The other 13 pass the `sphal` link's shared-library filter: six through `default` and seven through `vndk`. E127's eleven transitive edges target names already present in the 15-entry direct set.

| Class and names | Route and policy result | Physical evidence |
|---|---|---|
| LLNDK, 6: `libsync.so`, `liblog.so`, `libnativewindow.so`, `libm.so`, `libc.so`, `libdl.so` | `sphal` → `default`; all six pass the captured and candidate-model LLNDK name filter | E161 confirms candidate `/system/lib64/libnativewindow.so` is present in the app-testing image and inside the `default` search path. The other five candidate provider files were not checked here. Their stock-target files were not part of the guarded directory query. |
| VNDK-SP, 7: `android.hardware.graphics.common@1.0.so`, `libion.so`, `libc++.so`, `libcutils.so`, `libutils.so`, `libutilscallstack.so`, `libz.so` | `sphal` → `vndk`; all seven pass the captured and candidate-model VNDK-SP name filter | Candidate provider-file presence was not checked. |
| Vendor-private, 2: `libc_secshared.so`, `libbishenggpucompiler_v200.so` | Same `sphal` namespace; both paths are under a direct search directory | Both were found on the stock target under `/vendor/lib64`. They belong to the vendor partition and are not supplied by the app-testing system image. |

The last two names are outside the checked LLNDK and VNDK-SP inventories. Namespace path admission only says Bionic can search those local files. It does not establish that the dependencies satisfy the Android SP-HAL VNDK contract, which expects SP-HAL dependencies to use LL-NDK or VNDK-SP interfaces. This remains a compatibility concern for the vendor-private libraries.

## Lookup order, symbols, ABI and dynamic loading

For `DT_NEEDED` and `dlopen` requests, Android documents lookup in the caller's namespace first, followed by configured linked namespaces in link order. A link can filter names with `shared_libs`, and fallback links are not recursively traversed. Isolated namespaces accept files from their search directories or permitted paths; permitted paths allow explicit paths but do not add search directories. In this capture, the `sphal` link order is `rs`, `default`, `vndk`, then `com_android_neuralnetworks`.

The static helper also models ordered symbol candidates, exact version-label/hash checks, ELF class/data/machine equality, strong unresolved imports as errors, and unresolved weak imports as allowed with relocation-type-specific handling. Ten synthetic tests cover `+=` order, link filters and order, non-transitive fallback, search versus permitted paths, version/hash selection, architecture mismatch, and weak versus strong unresolved symbols. This helper is not a full Bionic symbol-scope or relocation simulator.

E122 identifies the consumer as ELF64, little-endian, AArch64. E161's compiled Android 12 `libnativewindow.so` provider has the same ELF ABI and matching version nodes/hashes and default-version exports for the four GLES imports assigned to it. E162 classifies all 270 eligible GLES imports: 118 exact versioned candidates and 152 unversioned imports; all 270 are strong, with no weak import. This static evidence does not prove which object Bionic loads or how its complete runtime lookup scope resolves each relocation.

The guarded GLES ELF metadata imports `dlopen` and `dlsym`; it does not import `android_dlopen_ext` or `android_get_exported_namespace`. No literal dynamic library targets or call-flow evidence were identified. Any dependency edges created by computed `dlopen` arguments remain unresolved. The visible `sphal` namespace and the source-level SP-HAL loading path do not show that this particular file was loaded.

## Reproduction and tests

With the private filtered capture available, run:

```sh
python3 scripts/linker_namespace/model.py <private-filtered-capture.json>
python3 -m unittest discover -s scripts/linker_namespace -p 'test_*.py'
```

The model run exited 0 and reported: shared `sphal` properties match; stock and source-model `vndk` search paths match; all 15 names pass their route/name-filter checks; all 11 transitive names are within the direct inventory; candidate `libnativewindow.so` and its `default` search path are confirmed; and other candidate provider files remain unchecked. The synthetic test suite passed 10/10.

**Operational limitation:** The host did not have the `debugfs` command available for an extra provider-file scan. This left candidate file presence beyond the E161 `libnativewindow.so` extraction unverified. No package or dependency was installed to retry that scan.

## Limits and goal status

E165 establishes source-level namespace policy eligibility and an ELF dependency graph. It does not prove exact candidate `/linkerconfig/ld.config.txt` generation, file availability for most candidate providers, a running process's namespace assignment, load-group ordering, successful relocations, dynamic `dlopen` targets, boot, GLES initialization, acceleration or runtime compatibility. The app-testing image is not the signed compliance image. The two vendor-private dependencies remain outside the checked LLNDK/VNDK-SP inventories.

**Primary researcher:** Codex GPT-6-luna (max). **Independent review:** none recorded. **Human validation:** not recorded.  
**G022 status:** Complete as a reproducible, source-backed static namespace model; candidate file presence and runtime behavior remain unresolved.

## Sources

- [E076: live vendor search paths](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md)
- [E122: stock GLES ELF dependency screen](2026-12-04-stock-gles-elf-dependency-screen.md)
- [E123: Android 12 VNDK name mapping](2026-12-04-stock-gles-vndk-name-mapping.md)
- [E127: vendor dependency closure](2026-12-04-stock-gles-vendor-dependency-closure.md)
- [E160: G019 unmatched import](2026-12-04-g019-gles-unmatched-import.md)
- [E161: compiled Android 12 nativewindow provider](2026-12-04-g021-nativewindow-provider.md)
- [E162: per-symbol ELF version audit](2026-12-04-g020-per-symbol-elf-version-audit.md)
- Pinned Android 12 linkerconfig [`sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/sphal.cc), [`vndk.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/vndk.cc), and [`systemdefault.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/f64a744a148895c0fbc824f717785e0d68d560b9/contents/namespace/systemdefault.cc), accessed 2026-12-05.
- Pinned Android 12 Bionic [`linker.cpp`](https://android.googlesource.com/platform/bionic/+/refs/tags/android-12.0.0_r34/linker/linker.cpp), [`linker_namespaces.cpp`](https://android.googlesource.com/platform/bionic/+/refs/tags/android-12.0.0_r34/linker/linker_namespaces.cpp), and [`linker_relocate.cpp`](https://android.googlesource.com/platform/bionic/+/refs/tags/android-12.0.0_r34/linker/linker_relocate.cpp), accessed 2026-12-05.
- [Android linker namespace documentation](https://source.android.com/docs/core/architecture/vndk/linker-namespace) and [Android VNDK documentation](https://source.android.com/docs/core/architecture/vndk), accessed 2026-12-05.
