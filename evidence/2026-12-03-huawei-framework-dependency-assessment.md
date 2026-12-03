# E101: Huawei framework dependency assessment

**Capture date:** 2026-12-03

**Goal:** G005, Huawei framework dependencies.

**Research question:** What dependencies on Huawei-specific Android framework extensions are demonstrated by the available MLR-W09 vendor VINTF, runtime service, source-tree and public PHH/TrebleDroid evidence?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2).

**Scope:** Synthesis of existing owner-authorized read-only captures and bounded source screens. A standard-library parser counted Huawei namespace declarations in E001's sanitized main-manifest inventory. No new tablet query, source build, binary execution or device state change was performed. This is not a complete source or binary caller graph.

**Tools and review:** Python 3.14.4 standard library, ripgrep 15.2.0, macOS 27.2.1. Primary researcher: Codex GPT-6-luna (max). A second GPT-6-luna (max) independently audited the existing evidence. No human review was recorded.

## Findings

**Observed:** E001's main vendor VINTF manifest inventory contains 115 declaration rows. Of these, 86 rows use the `vendor.huawei.*` namespace, representing 85 unique package names and 108 qualified interface/instance names. All 86 rows use HIDL over HwBinder. The repeated `vendor.huawei.hardware.ai` package accounts for two declaration rows. E001 explicitly limits the inventory to the main vendor manifest; it does not cover every fragment or prove that a service is running or functional. The complete sanitized inventory remains in [E001 `hal-inventory.tsv`](2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv).

The Huawei namespace entries span these declared service families. The grouping is inferred from package and interface names; it does not identify callers or establish feature criticality.

| Service family | Examples from the main vendor manifest |
|---|---|
| AI and neural compute | `vendor.huawei.hardware.ai*`, `vendor.huawei.hardware.aonn` |
| Graphics and display | `vendor.huawei.hardware.graphics.*`, `vendor.huawei.hardware.hwdisplay*` |
| Camera and image processing | `vendor.huawei.hardware.camera.*`, `vendor.huawei.hardware.jpegdec` |
| Sensors, motion and input | `vendor.huawei.hardware.activity_recognition`, `hwairsensing*`, `motion`, `sensors`, `tp` |
| Radio and connectivity | `vendor.huawei.hardware.radio*`, `hisiradio`, `gnss`, `fusd`, `wifi*`, `bluetooth`, `nfc`, `sle*`, `vpeer*` |
| Biometrics and security | `vendor.huawei.hardware.biometrics.*`, `eid`, `libteec`, `smc`, `weaver`, `huawei_security_vnode`, `huaweiantitheft` |
| Power, performance and device management | `vendor.huawei.hardware.power`, `hwsched`, `iawareperf*`, `perfgenius`, `hyperhold`, `dubai`, `hwupdate`, `hwhiview`, `hwfactoryinterface` |

**Observed:** The stock device compatibility matrix has eight mandatory and three optional framework-side entries. E014 reports the eight mandatory entries with framework-manifest tags. E100's Android 12 `aosp_arm64-exp` app-testing image passes formal `checkvintf` against the captured MLR-W09 vendor/ODM metadata. The three absent entries (`IGpuCommon/gpucommon`, `ISurfaceFlingerConfigs/default`, and `IAiEngineService/default`) are optional in the device matrix. This result is for the separate app-testing image, not the running HarmonyOS framework or signed `gsi_arm64-user` compliance image.

**Observed:** The captured vendor manifest declares ConfigStore 1.2 `ISurfaceFlingerConfigs/default`, Huawei AI `IAiEngineService/hiaiserver` 1.3 and Huawei AI 2.1 `IAIService_hidl/hiaiserver_v2` and `IModelManagerService_hidl/hiaiserver_modelmanager`. It does not declare the optional framework-side `IAiEngineService/default` instance. These vendor-side declarations do not supply framework-manifest instances for the E005 device matrix.

**Observed:** The main vendor inventory includes standard Android HAL endpoints and proprietary Huawei extensions. For graphics it lists standard composer, mapper and allocator interfaces, and Huawei's `vendor.huawei.hardware.graphics.hwcinterface::IHwcInterface/default`. E072 separately records Huawei-named gralloc, composer and Vulkan library files. E071 reports the Maleoon 910 renderer string; E074 finds that the Android 12 loader would derive a vendor Vulkan filename matching the listed file, but the ordinary-shell process-map read was denied. These observations establish declarations and names, not a working GSI graphics path or a caller edge to `IHwcInterface`.

**Observed:** E015's bounded source-text screen found no exact source declarations for the three optional E005 tuples. Its only `hiaiserver` text hit was in a kernel NPU comment. E056/E057 likewise screen selected AOSP sources and product inputs without finding an `IGpuCommon` or Huawei AI framework implementation in their stated scope. E085 records that the extracted Huawei source tree has case-colliding paths and cannot be treated as a complete exact match for firmware `.118`.

**External:** The pinned PHH/TrebleDroid Android 12 sources in E087 show older Huawei fingerprint, touchscreen, NFC, charger and property handling, plus workarounds for older Kirin devices. The inspected target list does not include Kirin 9010/9010B. Its SurfaceFlinger overlay toggle does not replace the vendor composer or gralloc, and the historical damage-region patch is not selected by the inspected Android 12 manifest.

## Candidate dependency graph

Solid arrows show a declaration or contract recorded in the evidence. Dashed arrows mark relationships for which the available source does not establish a caller, startup or implementation edge.

```mermaid
flowchart LR
  Matrix["MLR-W09 device compatibility matrix<br/>8 mandatory; 3 optional framework tuples"] -->|requires matching declarations| AppFramework["aosp_arm64-exp app-testing framework manifest<br/>checkvintf: COMPATIBLE"]
  VendorManifest["Captured vendor and ODM VINTF manifests"] -->|declare standard and Huawei HIDL services| HalApi["HIDL service API surface<br/>85 Huawei package names in main vendor manifest"]
  StockFramework["HarmonyOS framework and system clients"] -.->|callers and vendor-service dependencies unknown| HalApi
  HalApi -.->|init order and binary implementation mapping incomplete| VendorImpl["Vendor userspace implementations"]
  VendorImpl -.->|driver and feature edges incomplete| Hardware["Huawei kernel drivers and hardware"]
  PHH["PHH/TrebleDroid Android 12 workarounds<br/>older Huawei targets in screened sources"] -.->|no Kirin 9010B support found| Candidate["AOSP Android 12 framework"]
```

**Inference:** The evidence demonstrates a broad proprietary vendor service surface, but not how much the closed HarmonyOS framework depends on it. The captured manifests and `lshal` output show declared services, not which framework processes call them, what init services start them, or which features fail when a service is absent. The exact firmware/source correspondence is also unverified.

## Criticality classification

| Interface group | Classification | Evidence-backed meaning |
|---|---|---|
| Eight mandatory E005 framework-side tuples | Essential to the captured VINTF contract; boot criticality not established | E014 shows matching framework declarations in the stock runtime; E100 reports all eight satisfied by the separate app-testing image. |
| Three optional E005 framework-side tuples | Optional for the VINTF check; feature criticality unresolved | The app-testing image omits them and still passes `checkvintf`. This does not prove their associated stock features are optional. |
| 85 unique `vendor.huawei.*` package names in E001 | Unresolved for boot, startup and feature criticality | They are declared in the main vendor manifest, but the available evidence has no complete framework caller graph or source-backed service dependency map. |
| Huawei graphics extensions and vendor graphics libraries | Unresolved for GSI graphics compatibility | Standard graphics HAL declarations, Huawei filenames, a stock renderer string and global Vulkan load counters are observed. Exact GSI load, vendor-extension calls, graphics workloads and behavior under a candidate framework are untested. |
| Huawei AI/NPU services | Unresolved for AI feature criticality; not a mandatory E005 framework dependency | `hiaiserver` services are declared on the vendor side; the optional framework `default` instance is absent. No searched source establishes their stock framework callers or boot role. |
| PHH/TrebleDroid Huawei workarounds | No target-specific workaround requirement established | The inspected workarounds target older Huawei platforms and do not provide Kirin 9010B graphics or replace vendor graphics components. |

## Compatibility-layer assessment

**Inference:** No custom Huawei compatibility shim is justified by the present VINTF result. The app-testing image already satisfies the eight mandatory entries, and the other three E005 entries are optional for that check. This does not resolve HarmonyOS-specific framework behavior, private service consumers, or vendor feature compatibility.

Before specifying a shim, the research needs an exact, lawfully available `.118` framework source/build artifact or a safe offline way to map framework clients to the declared Huawei HIDL services, their init declarations and their binary dependencies. For graphics, the service/API and library load paths need independent validation; the PHH overlay toggle is not a substitute for the vendor composer or gralloc. No candidate-framework caller or graphics validation was run on the owner's tablet.

**Unknown:** Which Huawei HIDL services are called by stock framework processes; which are necessary for boot, lockscreen, display, camera, connectivity, AI or other features; whether a candidate AOSP framework retains compatible private behaviors; and whether downstream PHH patches outside the screened commits add relevant support.

**Not tested:** Full source or binary caller analysis, init/service startup tracing, VTS/CTS, candidate GSI boot, service failure injection, feature use under AOSP, or any device state change.

## Reproduction

The inventory counts can be recalculated from the sanitized E001 TSV without device access:

```sh
python3 - <<'PY'
import csv
from pathlib import Path

path = Path("evidence/2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv")
with path.open(newline="") as source:
    rows = list(csv.DictReader(source, delimiter="\t"))
huawei = [row for row in rows if row["name"].startswith("vendor.huawei.")]
packages = {row["name"] for row in huawei}
interfaces = sum(len([name for name in row["fqnames"].split(",") if name]) for row in huawei)
print(f"main_manifest_rows={len(rows)}")
print(f"huawei_rows={len(huawei)} unique_huawei_packages={len(packages)} huawei_interface_instances={interfaces}")
print(f"transports={sorted({row['transport'] for row in huawei})}")
PY
```

Expected sanitized output: `main_manifest_rows=115`; `huawei_rows=86 unique_huawei_packages=85 huawei_interface_instances=108`; `transports=['hwbinder']`. The source searches and runtime observations are reproducible under their original scopes in E014, E015, E018, E056, E057 and E087.

## Sources

- [E001 baseline and `hal-inventory.tsv`](2026-12-02-mlr-w09-4.3.0.118/README.md): main vendor manifest inventory and scope limits.
- [E003 Huawei source-tree inventory](2026-12-02-huawei-source-tree.md) and [E085 archive/extraction comparison](2026-12-03-huawei-opensource-archive-comparison.md): source provenance and completeness limits.
- [E005 device compatibility matrix](2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), [E014 runtime HIDL listing](2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) and [E018 runtime VINTF XML](2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md).
- [E015 Huawei source search](2026-12-02-mlr-w09-4.3.0.118/E015-huawei-source-tree-hal-search.md), [E056 Android 12 framework HAL source screen](2026-12-03-android12-gsi-framework-hal-source-screen.md), [E057 Android 12 product closure](2026-12-03-android12-gsi-arm64-product-closure.md), and [E087 PHH/TrebleDroid workaround screen](2026-12-03-phh-android12-huawei-workaround-screen.md).
- [E100 formal app-testing VINTF result](2026-12-03-android12-checkvintf-offline-result.md).

**Privacy and safety:** No raw VINTF XML, serial, private path, service log or binary is included. No Huawei contact or device state change occurred.
