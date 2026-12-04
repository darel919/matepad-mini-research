# MatePad Mini Research

**An open, AI-assisted research diary toward custom ROM support for the Huawei MatePad Mini (Mclaren).**

> Status: Research only. No bootloader unlock, root, custom recovery, bootable GSI or custom ROM has been demonstrated by this project. Nothing here is a flashing guide.

## Why this exists

The MatePad Mini is compelling hardware limited by its software ecosystem. Our global Wi-Fi unit (MLR-W09) remains on HarmonyOS 4.3.0.118, with an Android 12 compatibility base, while newer Chinese HarmonyOS versions move away from the Android application stack. This project explores whether owners can eventually run an alternative operating system and extend the useful lifetime of their hardware. Our observed build is not a claim about every region's latest available update.

We are publishing the journey, including failures and inconclusive experiments, so other owners and developers can build on real evidence rather than repeat the same work. There is no guarantee that an unlock or a usable ROM will ever be possible.

## Who maintains this?

This project is intended to be maintained primarily by AI agents and large language models (LLMs), with a human device owner providing physical access, validating findings, reviewing changes and deciding what experiments are acceptable. AI-generated hypotheses are not hardware results. We welcome human expertise, corrections and independently reproduced findings.

## Starting point (2026-12-02)

| Item | Observed status |
|---|---|
| Device | MLR-W09 / HWMLR, Mclaren family |
| SoC | Kirin 9010B (`Kirin9010B_csv2`) |
| OS | HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 / API 31 |
| Kernel | Linux 5.10.43 aarch64 |
| Treble / VNDK | true / 31 |
| Dynamic partitions | enabled; `super` observed |
| Bootloader / AVB | locked / 1.2, green, enforcing |
| OEM unlock allowed | 0 |
| Kernel source | Owner-supplied tree aligns on selected config/platform markers; exact source revision unknown (E003/E004/E007) |
| Boot authorization | Blocked; no model-specific authorized unlock or verified recovery path documented (E010/E038) |
| GSI / custom ROM | untested; no working public port verified in initial search |

Treble and vendor separation are promising, not proof of GSI compatibility. Boot authorization is the principal known blocker. A stock-vendor GSI is a possible future milestone, not an install recommendation.

## Read the research

- [Research diary](journal/2026-12-02-initial-investigation.md) — first entry and subsequent dated updates.
- [Device baseline](docs/device-baseline.md) — technical findings and uncertainties.
- [Sources and prior art](docs/sources.md) — primary references and related work.
- [Roadmap](docs/roadmap.md) — milestones with evidence gates.
- [Evidence E001](evidence/2026-12-02-mlr-w09-4.3.0.118/README.md) — selected diagnostic artifacts.
- [Evidence E002](evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) — read-only OTA slot property probe.
- [Evidence E003](evidence/2026-12-02-huawei-source-tree.md) — offline inventory of the owner-supplied Huawei source tree.
- [Evidence E004](evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md) — filtered live config comparison with the Huawei defconfig.
- [Evidence E005](evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md) — stock vendor compatibility-matrix HIDL entries: eight mandatory and three optional.
- [Evidence E006](evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md) — read-only sysfs size-query permissions.
- [Evidence E007](evidence/2026-12-02-huawei-dpu700-selection.md) — DPU 700 source-selection match.
- [Evidence E008](evidence/2026-12-02-huawei-license-marker-inventory.md) — filename-only license/notice inventory.
- [Evidence E009](evidence/2026-12-02-huawei-package-build-notes.md) — generic, unverified package build notes.
- [Evidence E010](evidence/2026-12-02-gsi-unlock-prerequisite.md) — external GSI unlock requirements and current boot authorization blocker.
- [Evidence E011](evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md) — live touch and display flags; physical controller remains unidentified.
- [Evidence E012](evidence/2026-12-02-mlr-w09-4.3.0.118/E012-aosp-gsi-vintf-screen.md) — initial Android 12 GSI/device VINTF package-name screen; E100 later records the formal app-testing-image result.
- [Evidence E013](evidence/2026-12-02-boot-path-search.md) — targeted public search found no model-specific authorized unlock or recovery procedure.
- [Evidence E014](evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md) — runtime HAL listing shows Huawei AI `hiaiserver`; E005's `default` tuple is optional and absent from the app-testing framework manifest.
- [Evidence E015](evidence/2026-12-02-mlr-w09-4.3.0.118/E015-huawei-source-tree-hal-search.md) — bounded source search found no exact declarations for three E005 framework tuples; those tuples are optional, and the only `hiaiserver` source hit is in a kernel NPU driver.
- [Evidence E016](evidence/2026-12-02-huawei-recovery-guidance.md) — Huawei documents generic recovery features, but MLR-W09 support is unconfirmed.
- [Evidence E017](evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md) — live display modes and touch/pen endpoint names match candidate Huawei source; physical parts remain unknown.
- [Evidence E018](evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md) — 16 runtime VINTF XML files parsed; records ConfigStore 1.2 and Huawei AI hiaiserver declarations, while E100 later classifies E014's three framework-manifest absences as optional.
- [Evidence E019](evidence/2026-12-02-huawei-mlr-w09-source-listing.md) — Huawei's portal lists an MLR-W09 HarmonyOS 4.3.0 source package; the local extracted tree's exact match remains unverified.
- [Evidence E020](evidence/2026-12-02-mlr-w09-4.3.0.118/E020-kernel-module-inventory.md) — `/proc/modules` is empty at capture and standard module directories were not found; exact peripheral drivers remain unknown.
- [Evidence E021](evidence/2026-12-02-mlr-w09-4.3.0.118/E021-peripheral-kernel-config.md) — 18 selected wireless, audio, camera and sensor-hub config flags match the supplied defconfig; fitted parts remain unidentified.
- [Evidence E022](evidence/2026-12-03-mlr-w09-4.3.0.118/E022-runtime-sensor-type-inventory.md) — SensorService advertises 25 entries across standard categories; aggregate metadata does not identify physical parts.
- [Evidence E023](evidence/2026-12-03-mlr-w09-4.3.0.118/E023-runtime-camera-inventory.md) — CameraService lists five devices by facing; the count does not establish physical module count or capture function.
- [Evidence E024](evidence/2026-12-03-mlr-w09-4.3.0.118/E024-audio-policy-screen.md) — the audio policy dump contains generic route tokens but the checked available-device sections were not found.
- [Evidence E025](evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md) — two WLAN interfaces and phy links are visible, but ordinary sysfs checks did not expose a driver link.
- [Evidence E026](evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md) — Android Bluetooth manager reports the adapter enabled and ON; radio operation remains untested.
- [Evidence E027](evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md) — 15 sensor-related options match the candidate defconfig; AK8789 is a candidate hall driver, not confirmed hardware.
- [Evidence E028](evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md) — one generic Hall label appears in SensorService; no exact AK8789 or color label was found.
- [Evidence E029](evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md) — active and candidate camera selection sets match, with no enabled named sensor option in that Kconfig namespace.
- [Evidence E030](evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md) — a bounded vendor camera-config filename scan found no common sensor-model prefixes; file contents were not read.
- [Evidence E031](evidence/2026-12-03-mlr-w09-4.3.0.118/E031-wifi-filename-screen.md) — bounded vendor filename searches did not identify the Wi-Fi chipset; several path errors remain unexplained.
- [Evidence E032](evidence/2026-12-03-mlr-w09-4.3.0.118/E032-sysfs-driver-registry-screen.md) — source identifies candidate sensor drivers, but sysfs link enumeration was inconclusive.
- [Evidence E033](evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md) — 15 Huawei/SoC audio options match the candidate defconfig; codec parts and active routes remain unknown.
- [Evidence E034](evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md) — three small vendor audio XML files contain none of the searched codec/amplifier tokens; active route remains unknown.
- [Evidence E035](evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md) — Wi-Fi service reports enabled and exposes driver-version labels, but the filtered result does not identify the driver.
- [Evidence E036](evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md) — two vendor `.omc` audio files have unrecognized binary headers; full contents were not read.
- [Evidence E037](evidence/2026-12-03-huawei-source-build-input-screen.md) — the extracted tree has a candidate kernel config but lacks the checked cross-toolchain and Android product/boot inputs for a reproducible MLR-W09 `.118` artifact.
- [Evidence E039](evidence/2026-12-03-huawei-arm64-image-targets.md) — the supplied defconfig selects the ARM64 `Image.lz4` default target; README image names do not consistently match the source rules.
- [Evidence E040](evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md) — the live and candidate configs both set `CONFIG_ARM64_LZ4=y`; this single-option match does not prove exact source or artifact identity.
- [Evidence E041](evidence/2026-12-03-huawei-packaging-reference-screen.md) — selected `vendor`/`external` build metadata contains no explicit reference linking those kernel image targets to boot-image packaging.
- [Evidence E042](evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md) — ordinary boot-control slot getters are not available on the shell PATH; the slot layout remains unknown.
- [Evidence E043](evidence/2026-12-03-android12-gsi-vintf-exact-interface-screen.md) — exact tuple parsing confirms seven mandatory entries in the pinned GSI base manifest; a selected allocator fragment supplies the eighth. E100 passes the separate app-testing image, while signed compliance-GSI composition remains unknown.
- [Evidence E045](evidence/2026-12-03-huawei-source-firmware-identifiers.md) — the extracted source tree contains no textual `4.3.0.118` or `C301E3R1P2` identifier; exact firmware correspondence remains unknown.
- [Evidence E047](evidence/2026-12-03-mlr-w09-4.3.0.118/E047-wlan-device-uevent.md) — ordinary sysfs `uevent` reads for both WLAN interfaces returned errors; the driver remains unknown.
- [Evidence E048](evidence/2026-12-03-huawei-wifi-dump-field-search.md) — the extracted tree has no direct source match for the Wi-Fi dump's chipset or build labels.
- [Evidence E049](evidence/2026-12-03-android12-gsi-product-vintf-screen.md) — the bounded `aosp_arm64` app-developer product search did not cover transitive module fragments; see E054/E057.
- [Evidence E054](evidence/2026-12-03-android12-gsi-allocator-vintf-fragment.md) — the pinned `aosp_arm64` product selects a module with the exact allocator framework fragment; E057 checks the separate compliance target.
- [Evidence E055](evidence/2026-12-03-mlr-w09-4.3.0.118/E055-devicetree-panel-compatible-listing.md) — the guarded device-tree compatible listing exited with stderr before values were read; the panel remains unknown.
- [Evidence E056](evidence/2026-12-03-android12-gsi-framework-hal-source-screen.md) — eleven pinned Android 12 AOSP repositories have no `IGpuCommon` source match; the default ConfigStore module is vendor-side, and final manifest composition remains unknown.
- [Evidence E057](evidence/2026-12-03-android12-gsi-arm64-product-closure.md) — `gsi_arm64` selects the allocator fragment; the default ConfigStore module is vendor-side, and 11 GSI-branch repositories have no `IGpuCommon` or `IAiEngineService` source match.
- [Evidence E058](evidence/2026-12-03-android12-gsi-ci-target-availability.md) — the Android 12 GSI CI status omits the compliance target, four exact artifact routes return 404, and the grid shell/API query yields no history; E065's `aosp_arm64-exp` release is a separate app-testing archive.
- [Evidence E059](evidence/2026-12-03-huawei-unlock-service-policy.md) — Huawei's official support replies say its general unlock-code service ended; no MLR-W09-specific unlock or recovery route was found.
- [Evidence E060](evidence/2026-12-03-android12-gsi-external-product-includes.md) — eight optional GSI includes are font/hyphenation packages with no searched HAL/VINTF tokens; the other three paths lack default.xml entries, and `frameworks/webview` exposes no `android12*` branch ref in the queried repository.
- [Evidence E061](evidence/2026-12-03-mlr-w09-launch-api-level.md) — a guarded MLR-W09 query reports first API level 31 and a build display ID containing E001's firmware label; it supports signed target `gsi_arm64-user`, while physical-unit correlation remains unknown.
- [Evidence E062](evidence/2026-12-03-huawei-source-git-metadata.md) — the extracted Huawei tree contains no `.git` entries, so it provides no embedded commit ID for exact source-to-firmware correlation.
- [Evidence E063](evidence/2026-12-03-vintf-device-matrix-direction.md) — Android 12 `libvintf` confirms that E043 compares the GSI framework manifest with the MLR-W09 device compatibility matrix in the correct direction.
- [Evidence E065](evidence/2026-12-03-android12-aosp-arm64-release-archive.md) — the official Android 12 `aosp_arm64-exp` archive is listed with a checksum, but contains no manifest sidecar and is not the signed `gsi_arm64-user` compliance target.
- [Evidence E069](evidence/2026-12-03-aosp-build-host-feasibility.md) — the current host does not meet AOSP's published full-build requirements, so a local GSI source build is not practical here.
- [Evidence E070](evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md) — the live `hvgr_v200` property and HVGR v2xx kernel config align with the extracted tree's candidate driver selection.
- [Evidence E071](evidence/2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md) — SurfaceFlinger reports a Huawei Maleoon 910 renderer and OpenGL ES 3.2; its `B265` driver prefix matches the candidate Kbuild default.
- [Evidence E072](evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md) — stock vendor directories contain Kirin gralloc/composer and `vulkan.hvgr_v200.so` files; E073's global load counters do not identify the exact file paths used.
- [Evidence E073](evidence/2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md) — Android advertises Vulkan 1.1.0 and a dEQP level dated 2021-03-01; global GPU stats report five system-driver Vulkan loads with zero failures, without proving the exact library path or GSI behavior.
- [Evidence E074](evidence/2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md) — the Android 12 GSI product selects system `libvulkan`, whose loader derives the listed vendor basename and uses the vendor namespace helper; ordinary-shell Zygote map reads were denied, so the mapped file and GSI compatibility remain unconfirmed.
- [Evidence E075](evidence/2026-12-03-mlr-w09-4.3.0.118/E075-vulkan-feature-permission-metadata.md) — vendor XML declares Vulkan 1.1.0 and dEQP 2021-03-01 over a 1.0.3 system baseline; pinned AOSP merges duplicate versions by maximum, though GSI runtime behavior remains untested.
- [Evidence E076](evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md) — the stock runtime config and Android 12 GSI generator both search `/vendor/${LIB}/hw`; this matches the HAL directory but does not prove the library loads or works.
- [Evidence E077](evidence/2026-12-03-mlr-w09-4.3.0.118/E077-aosp-wifi-dump-source-screen.md) — AOSP maps standard Wi-Fi driver/firmware fields to `WifiNative`, but does not explain the Huawei-labelled software-build fields; the driver remains unknown.
- [Evidence E078](evidence/2026-12-03-android12-gsi-framework-manifest-inputs.md) — the pinned GSI inputs select system, product and `system_ext` manifest modules; no additional manifest files are declared in the screened product makefiles, but the assembled manifest remains unknown.
- [Evidence E079](evidence/2026-12-03-mlr-w09-4.3.0.118/E079-devicetree-compatible-listing-denial.md) — a guarded recursive device-tree listing returned 21,410 permission-denied occurrences and no compatible paths; the panel remains unidentified.
- [Evidence E080](evidence/2026-12-03-huawei-panel-resolution-candidate.md) — the extracted DPU 700 source includes one panel profile with a 1600×2560 resolution match; its live selection and physical panel identity remain unknown.
- [Evidence E081](evidence/2026-12-03-local-gsi-artifact-filename-screen.md) — no matching GSI image or target-files archive filename was found in the research checkout or Downloads; other roots and filenames remain unchecked.
- [Evidence E082](evidence/2026-12-03-huawei-panel-refresh-mode-screen.md) — the other source profiles with 90 Hz declarations have different resolutions; HX83121 remains a 1600×2560 candidate but its 90 Hz behavior is unexplained.
- [Evidence E083](evidence/2026-12-03-mlr-w09-4.3.0.118/E083-power-supply-endpoint-inventory.md) — seven power-supply names are visible, but all `uevent` reads are denied and the source does not identify the running charger or fuel-gauge hardware.
- [Evidence E084](evidence/2026-12-03-mlr-w09-4.3.0.118/E084-power-kernel-config-match.md) — all 118 screened power-related config symbols match the candidate defconfig, including several gauge and charger drivers; the fitted hardware remains unknown.
- [Evidence E085](evidence/2026-12-03-huawei-opensource-archive-comparison.md) — the official source archive is checksum-verified, but case-colliding paths make the existing extraction incomplete; no stock boot, vbmeta or standalone DTB filenames were found.
- [Evidence E086](evidence/2026-12-03-mlr-w09-4.3.0.118/E086-slot-property-cmdline-screen.md) — slot properties are empty and ordinary `/proc/cmdline` access is denied; the slot layout remains unknown.
- [Evidence E087](evidence/2026-12-03-phh-android12-huawei-workaround-screen.md) — pinned PHH/TrebleDroid sources include older Huawei workarounds, but no Kirin 9010B or Maleoon 910 graphics support was found in the screened files.
- [Evidence E088](evidence/2026-12-03-mlr-w09-4.3.0.118/E088-power-supply-type-permission.md) — ordinary access to the first single-value power-supply attribute was denied; the remaining attributes were not tried.
- [Evidence E089](evidence/2026-12-03-mlr-w09-4.3.0.118/E089-readonly-bugreport-screen.md) — a private read-only bugreport repeats known GPU and Huawei AI service strings but does not establish HAL registration, driver binding or GSI support.
- [Evidence E094](evidence/2026-12-03-mlr-w09-4.3.0.118/E094-readonly-collector-capture.md) — the guarded collector produced sanitized display, input and top-level VINTF summaries; its paired artifacts remain outside the repository.
- [Evidence E095](evidence/2026-12-03-huawei-sibling-device-source-screen.md) — a grouped Pura 70 Pro source package shares 9,201 exact kernel files and 51 HVGR-named files with MLR-W09 source; E108 rechecks the counts with the guarded comparator, and hardware compatibility remains unknown.
- [Evidence E096](evidence/2026-12-03-android12-aosp-arm64-exp-manifest-screen.md) — the official Android 12 app-testing image declares all eight mandatory E005 tuples; three optional tuples are absent. This is not the signed compliance GSI.
- [Evidence E097](evidence/2026-12-03-mlr-w09-4.3.0.118/E097-vendor-etc-pull-denial.md) — the guarded read-only pull of `/vendor/etc` was denied; the sequence stopped before other paths.
- [Evidence E098](evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md) — Huawei's public guides show generic update and restoration routes, but no exact MLR-W09 `.118` package or model-specific restore target.
- [Evidence E099](evidence/2026-12-03-android12-checkvintf-ci-artifact.md) — Android 12 CI exposes a standalone `checkvintf` artifact and `otatools.zip` for build 17038929; the checker was downloaded and inspected, while neither large ZIP archive was downloaded.
- [Evidence E100](evidence/2026-12-03-android12-checkvintf-offline-result.md) — formal `checkvintf` result is `COMPATIBLE` for the `aosp_arm64-exp` app-testing image with MLR-W09 vendor/ODM metadata; this does not establish signed compliance-GSI compatibility or runtime behavior.
- [Evidence E101](evidence/2026-12-03-huawei-framework-dependency-assessment.md) — 86 Huawei-namespace declarations span 85 packages in the main vendor manifest; the framework caller graph and feature criticality remain unresolved.
- [Evidence E102](evidence/2026-12-03-minimum-viable-gsi-architecture.md) — Android 12 AOSP with the original Huawei kernel/vendor/ODM is the strongest reference architecture; PHH/LineageOS 19.1 remain unvalidated and newer frameworks are deferred.
- [Evidence E103](evidence/2026-12-03-maleoon-hvgr-graphics-stack-assessment.md) — HVGR v2xx/B265 markers correlate with the Maleoon 910 renderer; stock GLES/Vulkan and standard HWC paths look plausible under Android 12. E103 did not inspect a vendor ELF; E122 records static dependencies for one GLES library, while dependency resolution and runtime loading remain open.
- [Evidence E104](evidence/2026-12-03-kernel-build-feasibility.md) — the initial source review found conflicting README and build-config toolchain references, an absent bundled LZ4 path, and no packaging reference.
- [Evidence E107](evidence/2026-12-03-kernel-build-result.md) — the source tree produced an ARM64 `Image.lz4` candidate with the default Clang r416183b1 path. E117 reproduces the recorded `.config`, `Image`, `Image.lz4`, and `vmlinux` hashes from a clean output directory. E149 recovers E107's exact Clang archive SHA and verifies that its extracted tree matches E117's compiler tree.
- [Evidence E105](evidence/2026-12-03-huawei-platform-lineage.md) — MLR-W09 and MLR-AL00/AL10 share an identical HVGR Kbuild, all 25 compared HVGR config settings and 192 HVGR-named files; E108 independently re-runs the source counts.
- [Evidence E106](evidence/2026-12-03-source-archive-comparator.md) — a standard-library archive/config comparator and seven synthetic tests make the G009 comparisons reproducible; E108 reviews the implementation and validates its output lists.
- [Evidence E108](evidence/2026-12-03-independent-source-comparison-audit.md) — the E095/E105 archive comparisons reproduce with validated Huawei downloads; the E095 inline path-normalization example was replaced with the guarded comparator.
- [Evidence E109](evidence/2026-12-03-markdown-evidence-link-validator.md) — a standard-library validator checks inline local Markdown links for missing, case-mismatched and escaping paths; references, HTML links and anchors remain out of scope.
- [Evidence E110](evidence/2026-12-03-public-evidence-privacy-audit.md) — a heuristic privacy scanner checked public research text and private-artifact paths, reporting opaque IDs and categories without matched values; its scope is limited to documented formats and directories.
- [Evidence E111](evidence/2026-12-03-vintf-aidl-parser-fixture.md) — the existing read-only VINTF parser now has a synthetic namespaced AIDL fixture alongside its HIDL fixture; formal manifest compatibility remains separate.
- [Evidence E112](evidence/2026-12-03-evidence-reference-validator.md) — a Markdown check resolves visible evidence IDs against evidence headings and journal entries; binary-dependent G010 checks still need exact inputs.
- [Evidence E113](evidence/2026-12-03-g008-rebuild-input-preflight.md) — E107's Docker image is still local, but exact private source/toolchain/output locations are not recorded, so a clean rebuild cannot be verified from this checkout.
- [Evidence E114](evidence/2026-12-03-vintf-inventory-comparator.md) — a parser-based VINTF tuple-set diff supports manifests and matrices; it reports inventory differences without claiming libvintf compatibility.
- [Evidence E115](evidence/2026-12-03-mlr-w09-radio-certification-screen.md) — first-party Wi-Fi Alliance certification lists `PCIe` and firmware `GFCV150`, while Anatel's public dataset lists the exact MLR-W09 approval; neither identifies the fitted chipset/module.
- [Evidence E116](evidence/2026-12-03-g008-container-metadata-preflight.md) — E107's `--rm` build container is gone; no retained Docker container exposes the missing G008 host mount paths.
- [Evidence E117](evidence/2026-12-04-g008-clean-rebuild.md) — a clean build reproduced all four E107 artifact hashes. E149 later recovered E107's exact Clang archive and confirmed that its extracted files, modes, mtimes, and symlinks match the compiler tree used for that build, even though the archive container hashes differ.
- [Evidence E118](evidence/2026-12-04-g008-source-firmware-packaging-screen.md) — the complete Huawei archive text contains no `.118` identifiers or non-kernel `Image.lz4`/`KBUILD_IMAGE` reference; firmware mapping and packaging input remain unknown.
- [Evidence E119](evidence/2026-12-04-anatel-public-record-access-screen.md) — a redirect-following curl invocation to Anatel's Mosaico listing URL ended at a generic login page; its effective URL was not captured, and the conformity report remains uninspected.
- [Evidence E120](evidence/2026-12-04-kernel-license-marker-inventory.md) — the exact source archive's kernel subtree has 57,965 non-NUL files with SPDX markers in the scanned header window and 31,696 without; this is a marker inventory, not a redistribution assessment.
- [Evidence E121](evidence/2026-12-04-vintf-system-manifest-tuple-comparison.md) — the retained MLR-W09 system-manifest candidate and the official app-testing image root manifest have the same 16 normalized tuples; the private XML's link to E094 is field-matched but not digest-anchored.
- [Evidence E122](evidence/2026-12-04-stock-gles-elf-dependency-screen.md) — a guarded read-only capture of `libGLES_v200.so` records its AArch64 ELF identity and 15 `DT_NEEDED` entries; dependency availability, compatibility, and GSI runtime loading remain unverified.
- [Evidence E123](evidence/2026-12-04-stock-gles-vndk-name-mapping.md) — 13 E122 dependency names match the pinned Android 12 VNDK 31 LLNDK-stub/VNDK-SP inventories; two do not match those lists. Symbol compatibility and resolution in a built GSI remain unknown.
- [Evidence E124](evidence/2026-12-04-stock-gles-version-label-screen.md) — the five version-needs libraries and labels match Android 12 LLNDK stub definitions or the `libnativewindow` source map; imported-symbol coverage and built-GSI behavior remain open.
- [Evidence E125](evidence/2026-12-04-stock-gles-undefined-symbol-screen.md) — 205 of 270 GLES undefined symbol names match the selected 13 LLNDK/VNDK-SP stub exports, including 41 that match only weak definitions; E126 finds vendor export-name matches for 64 of the other 65.
- [Evidence E126](evidence/2026-12-04-stock-gles-vendor-export-screen.md) — the two stock vendor dependencies have non-weak base-name matches for 64 of those 65 names; one remains absent from the 15 scanned export sets, and runtime resolution remains unknown.
- [Evidence E127](evidence/2026-12-04-stock-gles-vendor-dependency-closure.md) — the two vendor dependencies declare seven distinct library names, all within E122's 15-entry inventory; linker admission and runtime resolution remain unknown.
- [Evidence E128](evidence/2026-12-04-stock-gles-vendor-symbol-coverage.md) — all undefined base names in the two vendor libraries match names exported by their declared dependencies; 91 Bisheng names match only weak definitions, and ABI/version/linker compatibility remain unverified.
- [Evidence E129](evidence/2026-12-04-stock-gles-vendor-version-label-screen.md) — the label-name screen found six version-needs matches; E130 confirms the corresponding record hashes, while per-symbol compatibility and built-GSI loading remain unknown.
- [Evidence E130](evidence/2026-12-04-stock-gles-vendor-version-hash-screen.md) — the six vendor version-needs records match direct-provider labels and hashes; per-symbol compatibility and built-GSI loading remain unknown.
- [Evidence E131](evidence/2026-12-04-g008-public-firmware-and-toolchain-search.md) — public searches found a model-level HarmonyOS 4.3 manual label but no exact `.118` package/source mapping or E107 Clang archive hash at that capture; E149 later recovered the local archive, while firmware mapping remains unknown.
- [Evidence E132](evidence/2026-12-04-stock-gles-version-record-hash-screen.md) — a reusable ELF version-record parser matches 5 of 7 GLES requirements to pinned provider-stub hashes; the two nativewindow requirements lack definitions in the unversioned stub.
- [Evidence E133](evidence/2026-12-04-stock-gles-vendor-version-hash-reproducibility.md) — the retained parser reproduces E130's six vendor version-record hash matches and 12 SysV hash-field checks on fresh guarded captures.
- [Evidence E134](evidence/2026-12-04-elf-version-parser-path-containment-review.md) — the ELF parser CLI rejects path traversal, absolute and drive-relative names, and symlink escapes; all 12 parser tests pass.
- [Evidence E135](evidence/2026-12-04-g008-aosp-clang-history-access-screen.md) — the Android 12 release ref matches E117, but Gitiles path-history requests return HTTP 401 and expose no earlier Clang archive candidates.
- [Evidence E136](evidence/2026-12-04-g008-clang-manifest-revision-screen.md) — E117's manifest maps to an official AOSP prebuilt revision, but that revision exposes `clang-r416183`, not the pinned `clang-r416183b1` tree; no advertised `r416183b1` branch/tag was found. E149 later recovers E107's exact local archive, while public source provenance remains unresolved.
- [Evidence E137](evidence/2026-12-04-anatel-sso-redirect-screen.md) — the Anatel Mosaico listing route returns HTTP 302 to its SSO before a search; no login was attempted and the conformity report remains unknown.
- [Evidence E138](evidence/2026-12-04-android12-gsi-ci-status-revalidation.md) — the 2026-12-04 official CI recheck still lists build `17038929` and eight targets, without either `gsi_arm64-user` or `gsi_arm64-userdebug`.
- [Evidence E139](evidence/2026-12-04-android12-gsi-release-page-revalidation.md) — the current Android Developers release page still lists `aosp_arm64-exp` for Android 12, not the signed `gsi_arm64-user` compliance target.
- [Evidence E140](evidence/2026-12-04-g008-archive-binary-marker-screen.md) — scanning the hash-verified Huawei source archive found no literal `4.3.0.118` or `C301E3R1P2` marker in member bytes; its kernel helper specifies `--output kernel.img` without a kernel or ramdisk input argument, and a static scan of the bundled ELF found no matches for six selected option/image strings.
- [Evidence E141](evidence/2026-12-04-g008-embedded-mkbootimg-source-screen.md) — the bundled `mkbootimg.py` is byte-identical to two pinned official AOSP Android 12 sources; it checks for a non-empty DTB on header version 2, while the helper's fixed command has no exact `--kernel`, `--ramdisk`, or `--dtb` input option. E147 confirms no shell expansion supplies one. E148 finds that native main passes original argv to embedded CPython and calls Py_RunMain, but does not directly select the appended ZIP; the Py_RunMain-to-__main__.py handoff remains unknown.
- [Evidence E142](evidence/2026-12-04-anatel-certificate-document-visibility-screen.md) — Anatel's public dataset dates the MLR-W09 CCT and homologation to 2026-04-01 and 2026-04-06; Ato 4084 allows temporary restrictions of specified attachments for up to 120 days, but the start date and target report status remain unknown. Separate no-follow requests returned redirect locations from the system root to the Mosaico listing and from that listing to SSO.
- [Evidence E143](evidence/2026-12-04-g008-helper-callsite-screen.md) — a case-insensitive scan of the hash-verified Huawei archive found no direct `pack_kernerimage_cmd.sh` reference, and `kernel.img` appears only in the helper itself; generated or external invocation and the packaging input remain unknown.
- [Evidence E144](evidence/2026-12-04-anatel-dashboard-static-source-screen.md) — the checked inline blocks and first-party menu script show no Qlik app/data or request/export-call markers; two `download` hits are generic menu labels, and the runtime data path remains unknown.
- [Evidence E145](evidence/2026-12-04-fcc-eas-endpoint-access-screen.md) — a zero-parameter GET to the official FCC EAS search returned HTTP 403 before a search; this does not establish whether an MLR-W09 record exists.
- [Evidence E146](evidence/2026-12-04-g008-nested-archive-marker-screen.md) — a bounded one-level scan of recognized nested archives/compressed payloads in Huawei's verified source package found none of the selected helper, output-name, or exact firmware markers; three oversized exFAT test images were skipped.
- [Evidence E147](evidence/2026-12-04-g008-helper-static-argv-screen.md) — static tokenization confirms the helper supplies no kernel, ramdisk, or DTB path; if the ELF uses E141's embedded Python, header version 2 would reject the missing DTB. E148 traces native `main` through `Py_RunMain`, but the appended-ZIP handoff remains unknown.
- [Evidence E148](evidence/2026-12-04-g008-elf-bootstrap-screen.md) — static disassembly shows the ELF passes original argv to embedded CPython, adds executable-relative `/internal` and `/internal/stdlib` paths, then calls `Py_RunMain`; native `main` does not directly select E141's appended ZIP, and CPython's handoff remains unverified.
- [Evidence E149](evidence/2026-12-04-g008-original-clang-archive-recovery.md) — the local archive matching E107's Clang SHA was recovered. All 5,557 file contents, 31 symlinks, modes, mtimes and 380 directories match E117's extracted compiler tree; the retained clean-build artifacts still match E107. Firmware mapping, packaging input and bootability remain unknown.
- [Evidence E150](evidence/2026-12-04-g008-public-package-metadata-recheck.md) — a broader index search found no exact MLR-W09 `.118` package or source mapping. A third-party result with `C301E3R1P2` names KOB2-W09/KOB2-W09A and a different release, so the suffix alone does not identify the target package.
- [Evidence E151](evidence/2026-12-04-g008-local-firmware-candidate-screen.md) — a bounded scan of Downloads, the checkout, private temporary storage, and cache found no exact firmware package. A model-marked ZIP lacked selected firmware-image names in its central directory; E153 later screens bounded prefixes but does not establish the ZIP purpose.
- [Evidence E152](evidence/2026-12-04-non-kernel-license-marker-inventory.md) — exact-archive `external/` and `vendor/` scans count SPDX header and license/notice filename markers; component coverage and redistribution terms remain unknown.
- [Evidence E153](evidence/2026-12-04-g008-local-zip-prefix-screen.md) — bounded prefixes and one nested ZIP contain no selected Android boot, DTB, kernel or target-build evidence; the local ZIP remains unattributed.
- [Evidence E154](evidence/2026-12-04-source-archive-root-license-marker-screen.md) — the checksum-matched archive has no direct-root filename match for selected license/notice tokens; component coverage remains unknown.
- [Evidence E155](evidence/2026-12-04-source-component-license-marker-map.md) — per-directory counts reconcile with E152 across 41 `external/` directories and one `vendor/` directory; they do not establish package boundaries or license coverage.
- [Evidence E156](evidence/2026-12-04-kernel-license-text-and-guide-screen.md) — kernel `COPYING` points to GPL-2.0 text, the Linux syscall-note exception, and the file-level license guide; other licenses may apply, so file coverage remains open.
- [Evidence E157](evidence/2026-12-04-uboot-license-metadata-screen.md) — the `external/u-boot` subtree has a license catalog and multiple file-level markers, but neither device use nor file-level coverage is established.
- [Evidence E158](evidence/2026-12-04-uboot-build-reference-screen.md) — no explicit `external/u-boot` path appears in screened build metadata; generic kernel references do not establish device use.
- [Evidence E159](evidence/2026-12-04-mlr-w09-ro-bootloader-property-screen.md) — the guarded `ro.bootloader` property was nonempty but matched none of the selected bootloader-related markers; identity and U-Boot use remain unknown.
- [Evidence E050](evidence/2026-12-03-mlr-w09-4.3.0.118/E050-devicetree-root-metadata.md) — readable device-tree root properties contained none of the known board/source markers; exact DTS correspondence remains unknown.
- [Evidence E051](evidence/2026-12-03-mlr-w09-4.3.0.118/E051-devicetree-source-string-match.md) — neither live root property string occurs literally in the extracted tree's 8,273 DTS/DTSI files.
- [Evidence E052](evidence/2026-12-03-mlr-w09-4.3.0.118/E052-devicetree-source-like-corpus-match.md) — neither live root property string occurs in 132,407 scanned source-like, configuration and documentation files.
- [Evidence E053](evidence/2026-12-03-mlr-w09-4.3.0.118/E053-standalone-devicetree-artifact-screen.md) — the extracted tree has no obvious standalone DTB/DTBO/FIT artifact or file beginning with FDT magic.
- [Evidence E038](evidence/2026-12-03-huawei-model-specific-recovery-screen.md) — Huawei lists the MLR-W09 support page but its reviewed restore guidance is generic and does not verify model/firmware recovery.
- [Read-only probing](docs/probing.md) — reproducible baseline and proposed metadata checks.
- [Agent instructions](AGENTS.md) and [contributing](CONTRIBUTING.md) — safety, reproducibility and publication policy.

## Hard constraints

The owner has one working device and does not consent to disassembly or hardware modification. No test points, soldering, chip removal, voltage glitching, or other invasive methods. Default to read-only ADB and offline analysis of lawfully obtained files. Do not run a command that alters device state, risks data loss or bricking, or requires a recovery procedure without specific prior human approval and a validated recovery plan. No brute force or unverified flashing instructions. If a method requires hardware intervention, it is out of scope for this device.

This is an independent community research effort, not affiliated with Huawei, Google or LineageOS. No commercial unlock services or unverified binaries are endorsed. Original documentation and future code licensing are pending owner selection; third-party content retains its own license.
