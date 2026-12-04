# E130: Stock vendor ELF version-record hash screen

**Capture date:** 2026-12-04

**Goal:** G010 and G007, compare the six vendor version-needs records identified in E129 with their direct providers' version definitions.

**Research question:** For each required version label, do the ELF `Verneed` and provider `Verdef` records have the same version name and hash?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`, incremental `104.3.0.118C301`, matched to E094.

**Inputs:** The two guarded vendor ELFs and direct-dependency mapping in E127, the six version-label matches in E129, and the six pinned ARM64 v31 stubs in E123.

**Authorization and scope:** E070 records owner authorization for read-only ADB probes. The collector required exactly one ready device and matched the four E094 identity properties before capturing either vendor file. It streamed only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` to mode-0600 temporary files, parsed `.gnu.version_r` and `.gnu.version_d` records, fetched six pinned public stubs, and removed all temporary files. No serial, raw binary, version label, hash value, symbol name, or full `readelf` output was retained. No binary was executed.

**External sources:** Six ARM64 LLNDK/VNDK-SP stubs from Android `prebuilts/vndk/v31` commit `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`, listed in E123.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726 from Homebrew `binutils` 2.47; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The wrapper exited 0; all eight `readelf` calls and six curl requests exited 0 with zero stderr bytes. No repository dependency changed.

**Collector:** Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The guarded device check matched one ready device and all four E094 properties. GNU `readelf --version-info --wide` exited 0 for both vendor files and all six stubs. A one-off Python standard-library parser read the ELF64 little-endian section tables, followed each `Verneed.vn_aux` offset to its `Vernaux` chain, and read each required label from `Vernaux.vna_name` with `Vernaux.vna_hash`. It followed each provider's `Verdef.vd_aux` offset to its `Verdaux` chain and used the primary `Verdaux.vda_name` together with `Verdef.vd_hash`. For each required label, it compared the names and record hashes, then checked both hash fields against the SysV ELF hash computed from that label. Record chains were followed using their `vn_next`, `vna_next`, `vd_next`, and `vda_next` offsets. The one-off parser code and raw record values were not retained.

| Target vendor ELF | Required records | Name matches | `vna_hash` = provider `vd_hash` | Hash fields match SysV ELF hash of name | Missing/mismatched records |
|---|---:|---:|---:|---:|---:|
| `libc_secshared.so` | 1 | 1 | 1 | 2/2 fields | 0 |
| `libbishenggpucompiler_v200.so` | 5 | 5 | 5 | 10/10 fields | 0 |
| **Total** | **6** | **6** | **6** | **12/12 fields** | **0** |

All six version-requirement hashes match their provider definitions by name and value. No hash values or version-label strings were retained.

**Inference:** The six version requirements in these two vendor files have matching ELF version-record names and hashes in the selected direct-provider definitions. This removes a static version-record mismatch for the inspected labels only.

**Limitations:** This does not check per-symbol version indices and relocations, exact provider build identities, symbol ABI compatibility beyond these version records, generated GSI linker namespaces, or runtime loading. The result does not address E126's one GLES undefined base name absent from the selected exports. The one-off parser is described but not retained as a reusable script; the raw record values are also private.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the `Vernaux` and primary `Verdaux` fields, offset-chain description, SysV ELF hash check, six-record arithmetic, and limits on per-symbol/GSI claims. It found no actionable issue. The reviewer can verify the documented method and aggregate arithmetic, but could not independently reproduce the checks because the one-off parser and raw record values were not retained. No edits were needed. No human validation was recorded.

## Reproduction

The wrapper ran `adb devices -l`, required exactly one ready device, and matched `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` to E094. It streamed only the two vendor libraries with `adb -s <private-serial> exec-out cat <device-path>`, fetched six E123-pinned stubs from Gitiles, and ran `/opt/homebrew/opt/binutils/bin/greadelf --version-info --wide` on each file. The standard-library parser matched version records by name, compared `vna_hash` with `vd_hash`, and checked both against the ELF hash of the label. It retained only aggregate counts and removed temporary files.

**Next:** E132 and E133 complete the static GLES/vendor version-record hash comparisons and reusable-parser check. Further progress on GSI compatibility needs identified generated-image provider artifacts; until then, per-symbol compatibility and runtime loading remain unknown.
