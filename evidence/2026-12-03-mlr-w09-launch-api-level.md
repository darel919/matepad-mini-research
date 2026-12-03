# E061: MLR-W09 first API level and GSI profile

**Capture date:** 2026-12-03

**Research question:** Does the connected MLR-W09 report the product first API level needed to select the Android compliance GSI profile?

**Target:** The sole ready ADB target matched `ro.product.model` containing `MLR-W09` and `ro.product.device=HWMLR`. Its serial was not retained, so this capture cannot be tied to the physical unit in E001.

**Scope:** Owner-authorized ordinary read-only ADB. Checked the target count and model/device properties before querying a fixed allowlist of read-only build properties. The first guard also required `ro.build.version.incremental` to equal E001's consumer-facing firmware label; that assumption stopped the first attempt before the API properties were read. A corrected model/device guard completed the property query. A follow-up text search checked the extracted Huawei tree for a source-side property assignment. No raw display ID, serial or full property dump was retained. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guarded query returned `ro.product.first_api_level=31`, `ro.build.version.sdk=31`, `ro.build.version.release=12`, and an empty `ro.board.first_api_level`. The additional properties were `ro.build.version.emui=EmotionUI_15.0.0` and `ro.build.version.incremental=104.3.0.118C301`. The raw `ro.build.display.id` was suppressed. A later in-memory check found that this property contains the full E001 firmware label `4.3.0.118(C301E3R1P2)`, including `C301E3R1P2`; only boolean matches and the 29-character length were retained. The different `incremental` format is not a contradiction.

**Observed:** A read-only ripgrep scan of the extracted Huawei tree found one reference to `ro.product.first_api_level`, in `external/autotest/server/hosts/cros_host.py:1571`, where a generic host helper reads it from ARC build info. No property assignment or `ro.product.first_api_level=31` text was found. The scan does not cover generated product files absent from the extracted tree; see [E003](../evidence/2026-12-02-huawei-source-tree.md) for package scope.

**External:** AOSP CTS guidance defines `ro.product.first_api_level` as the product's first commercial-launch API level. Android API-level documentation maps API 31 to Android 12. AOSP's GSI table selects signed `gsi_$arch-user` as the compliance target for Android 12 launches; on this arm64 device, the target variant is `gsi_arm64-user` for the `gsi_arm64` product. AOSP separately defines `ro.board.first_api_level` as an SoC/vendor-image property, not the device's commercial launch level. These references were accessed 2026-12-03 and are listed in [docs/sources.md](../docs/sources.md).

**Inference:** The connected MLR-W09 reports first API level 31 and its build display ID contains E001's firmware label. The first property points to an Android 12 commercial launch and makes signed `gsi_arm64-user` the relevant AOSP compliance-profile candidate. These remain device-reported values, not independent launch-history or firmware records, and do not establish GSI compatibility.

**Unknown:** Whether this is the same physical unit as E001; whether the build display ID is the same version string presented in Settings; independent confirmation of the launch OS; and complete GSI VINTF compatibility.

**Not tested:** Product build, VINTF assembly, `checkvintf`, VTS/CTS, bootability, firmware installation or any device state change.

## Reproduction

The collector first ran `adb devices`, required exactly one ready target, and then checked `ro.product.model` and `ro.product.device`. It queried only the following properties through `adb -s <private-serial> shell getprop <property>`:

`ro.product.model`, `ro.product.device`, `ro.build.version.incremental`, `ro.product.first_api_level`, `ro.board.first_api_level`, `ro.build.version.sdk`, `ro.build.version.release`, `ro.build.version.emui`, and `ro.build.display.id`.

The initial strict guard compared the incremental property against the consumer-facing E001 string. That guard failed because the property uses a different format; it did not establish a firmware change. The corrected guard matched model/device and the launch-API query succeeded. A follow-up compared the full E001 label and its sub-build token against `ro.build.display.id` in memory; both matched, and only match flags plus the value length were retained. The serial and raw display ID were not saved.

For source-side corroboration, the collector ran `rg -l --hidden --no-ignore --glob '!.git/**' -F 'ro.product.first_api_level' .`, `rg -l --hidden --no-ignore --glob '!.git/**' -F 'ro.product.first_api_level=' .` and `rg -l --hidden --no-ignore --glob '!.git/**' -F 'ro.product.first_api_level=31' .` from the extracted source root. The respective file counts were 1, 0 and 0; the sole hit is a generic getter, not a product assignment. No source lines were retained.

**Next:** Treat API 31 as the device-reported launch profile and the display-ID match as a build-label correlation; keep physical-unit identity and final manifest compatibility unresolved.
