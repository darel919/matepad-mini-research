# E129: Stock vendor ELF version-needs label screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, compare the two nonstandard stock GLES vendor dependencies' version-needs labels with definitions in their declared direct dependencies.

**Research question:** Do the version labels required by `libc_secshared.so` and `libbishenggpucompiler_v200.so` occur in the version-definition sections of the direct providers identified in E127?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** E127's `DT_NEEDED` lists, E128's direct-provider mapping, and the six public Android 12 VNDK 31 stubs pinned in E123.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched the four E094 identity properties before streaming either vendor ELF. It captured only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` to mode-0600 temporary files, required their `DT_NEEDED` lists to match E127, parsed version-needs and version-definition labels statically, and removed the files afterward. It fetched six pinned public stubs and retained only per-library label counts. No serial, raw binary, version label values, symbol names, or full `readelf` output were retained. No binary was executed.

**External sources:** The six ARM64 LLNDK/VNDK-SP stubs are pinned to Android `prebuilts/vndk/v31` commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` and listed in E123.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4; macOS 27.2.1. The wrapper exited 0; all 10 `readelf` calls and six curl requests exited 0 with zero stderr bytes. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The guard matched one ready device and all four E094 properties. Both captured file sizes matched E126, and both `DT_NEEDED` lists matched E127. `readelf --version-info --wide` found version needs in three libraries:

| Target vendor ELF | Dependency label source | Required labels | Name matches in direct provider definitions | No name match |
|---|---|---:|---:|---:|
| `libc_secshared.so` | `libc.so` | 1 | 1 | 0 |
| `libbishenggpucompiler_v200.so` | `libc.so` | 3 | 3 | 0 |
| `libbishenggpucompiler_v200.so` | `liblog.so` | 1 | 1 | 0 |
| `libbishenggpucompiler_v200.so` | `libm.so` | 1 | 1 | 0 |
| **Total** | 3 libraries | **6** | **6** | **0** |

No version-needs library was absent from the target's `DT_NEEDED` list.

**Inference:** All six parsed version-label names occur in the version-definition names of the corresponding declared providers. This establishes name-level label correspondence only.

**Limitations:** This comparison does not compare ELF `Verneed`/`Verdef` hash values, symbol version indices and hashes for individual imports, exact provider build identities, ABI details, or generated GSI linker namespace membership. It does not establish successful linking or runtime loading.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the six-label total, including one requirement for `libc_secshared.so` and five for Bisheng, and confirmed that each provider is a direct dependency listed in E127. It found no actionable issue and confirmed the report leaves version hashes, ABI compatibility, and GSI runtime loading unknown. No edits were needed. No human validation was recorded.

## Reproduction

The wrapper ran `adb devices -l`, required exactly one ready device, and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094. It streamed only the two `/vendor/lib64` vendor ELFs with `adb -s <private-serial> exec-out cat <device-path>`, checked their `DT_NEEDED` lists against E127, then ran GNU `readelf --version-info --wide` on each. It fetched the six E123-pinned stubs with `curl -fsSL <pinned-stub-url>?format=TEXT` and parsed their version-definition sections. The parser kept only the aggregate library/label counts above and removed all temporary files.

**Next:** E130 compares all six vendor version-needs records with their direct provider definitions and finds matching names and hashes. This does not establish full ABI or built-GSI compatibility. See [E130](2026-12-04-stock-gles-vendor-version-hash-screen.md).
