# 2026-12-02 — Entry 001: Establishing the baseline

**Research question:** Is there a credible software-only route to an alternative OS on the global MatePad Mini?

**Participants:** Device owner (provided diagnostic output and source portal screenshot); ChatGPT/LLM-assisted web research and analysis. Exact model versions and capture time not independently logged. No new device commands were executed by the documentation agent.

## What happened

1. Initial web searches for existing MatePad Mini ROMs, root, custom recovery and bootloader unlocks found no reproducible model-specific result. Related Snapdragon MatePad work was noted but is not transferable evidence.
2. The owner located official Huawei source listings for Mclaren, including global MLR-W09 4.3.0 and Chinese 5.x/6.x variants. Download attempts in the research environment failed; the contents were not inspected.
3. Owner supplied an ADB diagnostic transcript. [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md) records selected non-personal facts: ARM64, Android 12, Treble enabled, VNDK 31, Linux 5.10.43, dynamic partitions and VINTF declarations. This strengthened the software-side case for a GSI.
4. The same transcript reported locked bootloader, green verified boot, enforcing verity and OEM unlock disallowed. `/proc/cmdline`, `/proc/partitions` and kernel log access were denied; no workaround attempted.
5. Created the documentation baseline and defined software-only research constraints. No GSI, ROM, bootloader or recovery modifications were tested.

## Outcome

**Observed:** Android-compatible architecture, stock lock state, source listing, permission denials. **Inference:** stock-vendor GSI may be a reasonable future milestone if a legitimate boot path and safe recovery are established. **Unknown:** actual GSI compatibility, source completeness, whether an unlock will ever be available.

## Next session

Obtain official source archive locally, record SHA-256 and inventory; verify whether matching kernel sources/configuration exist. Gather only missing read-only metadata per [probe plan](../docs/probing.md). Do not repeat the full private property dump. No invasive hardware work. Record new evidence in a new dated entry.

# 2026-12-02 — Entry 002: OTA slot properties

**Research question:** Do the documented read-only OTA properties identify a classic A/B or virtual A/B slot layout?

**Device/build:** MLR-W09 / HWMLR, 4.3.0.118(C301E3R1P2), confirmed by live `getprop` output.

**Authorization and scope:** The owner authorized probing the connected tablet. Exactly one ready ADB device was present; its serial was not recorded. Only `getprop` metadata queries were sent.

**Tools:** Android Debug Bridge 1.0.41 on macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Commands and evidence

See [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md) for exact commands, sanitized output and provenance. The five boot-slot and virtual A/B properties returned empty strings with exit status 0. `ro.product.ab_ota_partitions` returned `system`. No stderr was observed.

## Result

**Observed:** The current capture confirms the device/build in the baseline. Slot-related properties remain unpopulated; the OTA partition property lists `system`.

**Inference:** This does not establish classic A/B, virtual A/B, or the absence of either. The E001 partition-name inventory is not enough to infer the slot scheme. The baseline conclusion remains unresolved.

**Not tested:** Partition-size metadata, compatibility matrix, any boot path, or device writes.

**Next:** Continue with read-only sysfs metadata only if it can answer a specific Phase 2 question. Otherwise prioritize the offline official kernel-source archive inventory; do not retry the previously denied `/proc` paths with elevated access.

# 2026-12-02 — Entry 003: Huawei source tree inventory

**Research question:** Does the owner-supplied Huawei source tree match the MLR-W09 kernel and platform closely enough to identify it as the exact source for firmware 4.3.0.118?

**Source:** The owner reports downloading and extracting the tree from Huawei's open-source portal. The portal text fetch returned no package entries. The original archive was not present in the inspected directory, so its name, format and package checksum remain unknown.

**Scope:** Offline directory inventory, text reads, a targeted identifier search and selected file hashes. No scripts or binaries were executed. No build was attempted, and no source code was copied into the repository.

**Tools:** macOS 27.2.1, ripgrep 15.2.0. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

See [E003](../evidence/2026-12-02-huawei-source-tree.md) for commands, selected hashes and provenance. The package README marks phone software version `2026-03-18`; its kernel tree is Linux 5.10.43 with `charlotte`/`csv2` platform markers and a `merge_charlotte_defconfig`. These match the tablet's kernel base and observed vendor/SoC markers. The config records Clang 12.0.7, while the device build reports Clang/LLD 15.0.4. A targeted text search found no literal MLR-W09, Mclaren or Kirin9010 identifiers in selected source/config file types.

**Inference:** This looks like a useful source tree for the same platform family. The package date, compiler metadata and lack of model-specific identifiers do not establish an exact match to the tablet's September 2026 kernel build.

**Unknown:** Exact portal entry and firmware correspondence, completeness of the source, buildability, and license coverage across all subtrees.

**Next:** Continue offline comparison using the extracted tree. The archive filename and hash are optional provenance details, not prerequisites for source analysis.

# 2026-12-02 — Entry 004: Live kernel config

**Research question:** Does the running MLR-W09 kernel expose config features that match the owner-supplied `merge_charlotte_defconfig`?

**Authorization and scope:** The owner previously authorized read-only ADB access. A sanitized device count and model/build properties confirmed the single connected target. `/proc/config.gz` was readable without elevated access. The config was filtered and compared in memory; no full dump was saved.

**Tools:** ADB 1.0.41, ripgrep 15.2.0, Python 3.14.4, Apple gzip 487.40.2, macOS 27.2.1. Collector: Codex agent (GPT-6-luna).

## Findings

See [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md) for sanitized commands and output. The active config enables Huawei Kirin F2FS, EROFS, dm-verity, dm-snapshot, Android Binder, SELinux and DPU version 700. The same selected values appear in `merge_charlotte_defconfig`.

**Observed:** Active and defconfig hashes differ. A raw symbol-map comparison found 76 entries with differing presence or value. A defconfig can omit symbols that Kconfig later sets by default, so this is not a semantic config diff. Selected platform and filesystem values match.

**Inference:** The active config strengthens the link between the owner-supplied source tree and the MLR-W09 platform. It does not identify the exact source revision or resolve all config defaults.

**Not tested:** Kconfig resolution, compilation, module signing behavior, or device changes.

**Execution note:** An initial host-side comparison command had a Python quoting error. The corrected comparison completed. No device command failed.

**Next:** Continue offline comparison of the remaining source-tree components; do not run its build scripts or treat the defconfig as proof of an exact firmware source match.

# 2026-12-02 — Entry 005: Vendor compatibility matrix

**Research question:** What framework HAL requirements does the stock MLR-W09 vendor compatibility matrix declare?

**Authorization and scope:** Owner-authorized, read-only ADB. The connected device count and model/build were rechecked. The compatibility XML was parsed in memory; no binaries or full directory listing were saved.

**Tools:** ADB 1.0.41, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna).

## Findings

See [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md). The matrix is VINTF 4.0, type `device`, with vendor NDK 31 and 11 mandatory HIDL requirements. The vendor implementation directories contain 64 service entries and 106 library entries; only the counts were retained.

**Inference:** A replacement system must satisfy the declared framework HAL requirements. The matrix alone does not establish GSI compatibility.

**Not tested:** Matching the matrix against a candidate system image or running HAL services.

**Next:** Continue with safe sysfs block-size metadata to resolve one remaining Phase 2 unknown. Do not read raw block devices.

# 2026-12-02 — Entry 006: Sysfs partition-size access

**Research question:** Can ordinary ADB shell read sysfs size values for the principal E001 partition mappings?

**Authorization and scope:** Owner-authorized, read-only ADB. One ready MLR-W09 on the expected build was confirmed. Queried `/proc/filesystems` and the sysfs `size` attributes for `super`, `system`, `vendor`, `odm` and `userdata`. No block contents or elevated commands were used.

**Tools:** ADB 1.0.41 on macOS 27.2.1. Collector: Codex agent (GPT-6-luna).

## Findings

See [E006](../evidence/2026-12-02-mlr-w09-4.3.0.118/E006-sysfs-size-denials.md). `/proc/filesystems` listed ext4, F2FS and EROFS. All five sysfs size reads returned `Permission denied` with exit status 1.

**Observed:** The kernel registers the filesystems reported in the baseline. Ordinary ADB shell cannot read the selected sysfs size attributes.

**Unknown:** Partition sizes. No elevation, alternate path or block read was attempted.

**Next:** Leave partition sizes unresolved and continue offline source analysis; the denied sysfs reads will not be retried through another interface.

# 2026-12-02 — Entry 007: DPU 700 source selection

**Research question:** Does the owner-supplied source tree contain DPU 700 code selected by both its candidate defconfig and the live MLR-W09 config?

**Scope:** Offline reads and hashes of display Kconfig, Makefiles and the selected v700 implementation. No source was executed or built.

## Findings

See [E007](../evidence/2026-12-02-huawei-dpu700-selection.md). The candidate `merge_charlotte_defconfig` selects DPU version 700. Its display resource-manager Makefile selects the matching `config/v700` implementation, whose version function returns `DPU_ACCEL_DPUV700`. E004 independently shows DPU version 700 in the live kernel config.

**Inference:** This is additional platform-family correspondence. It does not establish exact source-revision identity or buildability.

**Next:** Inventory source-package license markers and assess whether the package is ready for redistribution.

# 2026-12-02 — Entry 008: License-marker inventory

**Research question:** Does the extracted source tree provide component license and notice files, and does their presence establish redistribution coverage?

**Scope:** Offline filename inventory with Python standard library only. No license text was assessed and no source was copied or executed.

## Findings

See [E008](../evidence/2026-12-02-huawei-license-marker-inventory.md). The filename scan found 290 license/copying/notice/copyright/patent marker files across `external` (249), `kernel` (12) and `vendor` (29). No package-root license or notice file appeared in the root listing. This confirms that component notices exist, but does not establish coverage or satisfy a redistribution audit.

**Unknown:** Full component coverage, completeness of the supplied package and applicable notice obligations.

**Next:** Keep redistribution out of scope until a component-level license and notice audit is performed. Continue with offline compatibility research; exact source/build correspondence remains unresolved.

# 2026-12-02 — Entry 009: Package build notes

**Research question:** Do the supplied README files establish a verified build or boot procedure for the MLR-W09?

**Scope:** Read the package README files as data only. No commands from them, toolchain downloads, builds, unlocks or device changes were performed.

## Findings

See [E009](../evidence/2026-12-02-huawei-package-build-notes.md). The generic phone-oriented instructions name an older toolchain, disagree on the kernel image output name, and describe secboot unlock/decrypt before replacing a boot image. They do not identify the MLR-W09 or firmware 4.3.0.118. The package's config and live device report different compiler metadata from the README toolchain.

**Inference:** These notes are not a verified build recipe or safe boot path for the tablet.

**Next:** Continue only with offline source and compatibility analysis; package archive recovery is optional and not needed to inspect the supplied tree.

# 2026-12-02 — Entry 010: GSI boot authorization

**Research question:** Does current manufacturer/AOSP guidance establish a usable GSI boot path for the MLR-W09?

**Scope:** Reviewed the E001 locked state and current public Huawei/AOSP pages. No device query, special boot mode or state-changing operation was performed.

## Findings

See [E010](../evidence/2026-12-02-gsi-unlock-prerequisite.md). AOSP's current GSI page requires an unlock method and unlocked state; its generic procedure erases the current system and wipes user data. Huawei's Italy support page says it does not provide bootloader unlock methods, but this is general and not model-specific. A direct HTTP request retrieved the Huawei page text; direct web-reader access to that page was unavailable.

**Inference:** The stock locked state and lack of a reviewed model-specific unlock/recovery path leave boot authorization blocked. This does not prove no future or service-specific authorized route exists.

**Conditional inference:** E001's Android 12 / SDK 31 and arm64 values map to an Android 12 `gsi_arm64` compliance-test profile under the current AOSP target table. Treble, VNDK 31, VINTF 4.0 and ext4 support provide useful offline compatibility inputs, but do not establish runtime compatibility.

**Not tested:** Fastboot, special boot modes, unlocking, flashing, erasure, wiping or recovery.

**Next:** Continue offline compatibility work only; resume boot-path research if the owner obtains model-specific authorized instructions and a validated recovery path.

# 2026-12-02 — Entry 011: Live touch and display config

**Research question:** Do the candidate sources identify the MLR-W09's physical touch and display components, and do the selected flags match the running kernel?

**Authorization and scope:** Owner-authorized, read-only ADB. Target count and MLR-W09/HWMLR/build properties were checked. Read only a filtered `/proc/config.gz`, `dumpsys input` in memory, and `/sys/class/input` names. No raw dump, serial, or input event was retained.

**Tools:** ADB 1.0.41, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6-luna).

## Findings

See [E011](../evidence/2026-12-02-mlr-w09-4.3.0.118/E011-touch-display-config.md). Live and source configs match on Huawei THP, its Synaptics/Goodix/Chipone/Raydium options, DPU 700, MIPI, panel and composer flags. The generic `INPUT_TOUCHSCREEN`, `HUAWEI_TS_KIT` and `HUAWEI_TS_KIT_3_0` flags are disabled in both. The panel Makefile includes multiple models and does not select the MLR-W09 panel. The source DTS/DTSI search found no matching board/product path.

Ordinary ADB could list `/sys/class/input`, but reads of all seven `inputN/name` files returned `Permission denied`. The sanitized `dumpsys input` pass did not yield device-name fields, so it did not identify the physical controller.

**Inference:** Kernel source support aligns with the live configuration at the driver-family level. The exact touch controller and display panel remain unknown.

**Execution notes:** An initial host identity guard had a syntax typo and was corrected before the completed query. A shell wildcard attempt did not expand; listing the class directory and querying explicit input paths established that the name reads were permission denied. No elevation or alternate access method was tried.

**Next:** Leave the physical controller/panel mapping unresolved. Continue offline compatibility comparison; boot-path work still requires a model-specific authorized route and validated recovery plan.

# 2026-12-02 — Entry 012: Android 12 GSI VINTF source screen

**Research question:** Do public Android 12 GSI VINTF source files satisfy the MLR-W09 vendor compatibility requirements at package-name level?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. A single ready ADB target and exact model/device/build properties were verified before XML reads; serial was not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed framework, vendor and ODM XML in memory. Retrieved only small AOSP source XML and product makefiles at pinned Android 12 GSI commits. No GSI image was downloaded, built, executed or installed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

See [E012](../evidence/2026-12-02-mlr-w09-4.3.0.118/E012-aosp-gsi-vintf-screen.md). E001 reports target FCM level 4. The Android 12 GSI FCM 4 matrix has 7 unique mandatory HAL package names; all 7 appear in the combined vendor and ODM device manifests. This checks names only, not a VINTF match.

E005 lists 11 mandatory framework package names in the tablet's device compatibility matrix. The AOSP GSI base framework manifest source includes 7 of them and omits `android.frameworks.gpucommon`, `android.hardware.configstore`, `android.hidl.allocator`, and `vendor.huawei.hardware.ai`. The scanned stock system and system_ext framework manifests include 8 of the 11. `/product/etc/vintf` was absent; ordinary ADB could not list `/apex` manifests. The stock scan is therefore incomplete and does not establish a stock incompatibility.

**Inference:** A generic AOSP GSI may need framework-side additions to satisfy this vendor matrix, especially Huawei's mandatory AI interface. The complete GSI VINTF object and all fragments remain unknown, so this is a compatibility risk, not a pass/fail result.

**Execution notes:** An initial target guard omitted the model prefix in the display ID and stopped before reading VINTF. A corrected guard succeeded. The first FCM parser overlooked the `optional` attribute and overcounted mandatory names; corrected parsing found 7. An unquoted tablet-shell wildcard produced a `find` error; after quoting it, `/apex` returned `Permission denied`. No elevated retry was attempted. Python `urllib` TLS validation failed for Gitiles; direct HTTPS retrieval via curl succeeded.

**Not tested:** Full `checkvintf` matching, HAL startup, GSI build or boot, VTS/CTS, or any device state change.

**Next:** Do not claim GSI compatibility from source-level name presence. A complete static result requires the assembled Android 12 GSI framework VINTF files and exact stock vendor/ODM manifests. Boot-path work remains blocked on model-specific authorized unlock instructions and a validated recovery plan.

# 2026-12-02 — Entry 013: Targeted public boot-path search

**Research question:** Does current public information provide a model-specific authorized unlock or recovery path for the MLR-W09?

**Scope:** Searched public results using exact MLR-W09/MLR-W09-equivalent terms, English and Chinese unlock terms, and Huawei official-domain filtering. Reviewed the current global Huawei MatePad Mini support page and Huawei's HarmonyOS device support list. No device commands were run.

**Findings:** See [E013](../evidence/2026-12-02-boot-path-search.md) for the exact queries and scope. The global support page identifies MLR-W09 but has no bootloader unlocking instructions. Huawei's HarmonyOS list covers Chinese MLR-AL00/AL10 variants and does not establish policy for the global unit. Generic articles and other-model guides do not establish an authorized MLR-W09 procedure.

**Inference:** Boot authorization remains blocked under the project safety criteria. Search absence is not proof that no authorized service-specific route exists.

**Next:** Resume if Huawei or an authorized service provider supplies exact-model unlock instructions and verified restoration steps. Continue offline research meanwhile; do not enter special boot modes or attempt unlocking.

# 2026-12-02 — Entry 014: Runtime VINTF and HIDL listing

**Research question:** Does the running device expose the exact HIDL instance required by its vendor compatibility matrix?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. Exactly one ready target and exact model/device/build properties were checked before each query.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Queried the preinstalled `lshal` service listing and its VINTF-manifest listing mode. Output was filtered in memory. No PID or raw service inventory was saved.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

See [E014](../evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md). `lshal` showed 8 of the 11 E005 requirements with both `DC` and `FM` tags. `gpucommon` was not listed; configstore appeared as `DM,DC` without `FM`; and Huawei AI appeared as `hiaiserver` with `DM` only, not the required `IAiEngineService/default`. The VINTF listing enumerates device and framework manifests; AOSP source documents the tag meanings.

**Inference:** Under standard AOSP VINTF matching rules, the current declarations appear internally inconsistent. No formal checker was available, so this is not a verified compatibility failure or a workaround.

**Not tested:** A formal `checkvintf` result, HAL startup beyond the lshal listing, VTS/CTS, GSI boot or any device state change. `checkvintf` was not found in the ADB or host PATH. Some `lshal` process metadata was denied to ordinary shell; no elevated retry was made.

**Next:** A formal compatibility result needs an available `checkvintf` host tool or another documented, non-invasive checker. Do not install tools or alter the device; boot testing remains blocked on exact-model authorized unlock and recovery instructions.

# 2026-12-02 — Entry 015: Huawei source-tree HAL search

**Research question:** Does the extracted Huawei source tree contain the framework-side HAL declarations for the three E005 requirements that E014 did not show with matching framework-manifest tags?

**Scope:** Offline `rg` search of the owner-supplied extracted tree, limited to source, build, XML and documentation text files. Hidden and ignored files were included; `.git` was excluded. No binaries or scripts were run, and no source was copied into this repository. The extracted tree is sufficient for this search; the original archive remains optional package-level provenance.

**Findings:** See [E015](../evidence/2026-12-02-mlr-w09-4.3.0.118/E015-huawei-source-tree-hal-search.md). Exact package/interface searches found no matching files for Huawei AI, GPU common or ConfigStore. The only `hiaiserver` hit was in a kernel NPU power-management comment above an SVM bind call. That reference does not establish an Android HAL declaration. The generic ConfigStore search matched 21 files; they were not reviewed individually and do not count as HAL evidence.

**Inference:** This extracted source tree offers no source-level evidence that it supplies the three missing framework HAL declarations. It may omit proprietary userspace or generated content, and its exact correspondence to the tablet firmware remains unknown.

**Not tested:** A full HAL build, formal `checkvintf`, runtime compatibility, or any device state change.

**Next:** No additional source lead emerged from this tree. A formal compatibility result still needs an available checker and complete relevant VINTF inputs; boot testing still needs an exact-model authorized unlock and validated recovery path. Continue offline only if new version-matched source or manifest evidence becomes available.

# 2026-12-02 — Entry 016: Official Huawei recovery guidance

**Research question:** Do current Huawei support pages establish a supported restore or rollback path for MLR-W09 on firmware 4.3.0.118(C301E3R1P2)?

**Scope:** Searched official Huawei support pages with exact MLR-W09, recovery, rollback and firmware terms. Reviewed Huawei's global MatePad Mini, system recovery and HiSuite pages. No device query, software download, installation or state change was performed.

**Findings:** See [E016](../evidence/2026-12-02-huawei-recovery-guidance.md). Huawei's general help page describes HiSuite and eRecovery/eUpdate restoration for some phones and tablets. It warns that recovery may erase personal data and that some devices do not support HiSuite restoration. The global MatePad Mini support page lists MLR-W09 but provides no recovery procedure in its rendered support section. Huawei's HiSuite page describes Windows system recovery and rollback features; its Mac version is limited to data functions. None of these pages confirms MLR-W09 support or a restore target for this firmware.

**Inference:** Official recovery mechanisms exist for some Huawei devices. The available pages do not provide a validated recovery plan for this tablet, so the boot-authorization gate remains blocked.

**Not tested:** HiSuite, firmware download or rollback, Fastboot/eRecovery entry, or any device state change.

**Next:** Resume only with Huawei or authorized-service confirmation for MLR-W09, including supported firmware target and data-loss behavior. Do not enter special modes based on generic support instructions.

# 2026-12-02 — Entry 017: Runtime display and input metadata

**Research question:** Does ordinary ADB expose display modes and input endpoints that help refine the hardware baseline?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and exact model/device/build properties were checked before each probe batch; serial not retained.

**Authorization and scope:** Owner-authorized, read-only ADB. `getevent -lp` listed input device names and capabilities only; it did not stream input events. `wm`, `dumpsys`, and selected sysfs ID reads were used. Output was filtered in memory; no raw output, serial or event data was saved. No elevated access or state change.

**Findings:** See [E017](../evidence/2026-12-02-mlr-w09-4.3.0.118/E017-runtime-display-input.md). The live system listed seven input devices. `input_mt_wrapper` exposes multitouch axes; `huawei,ts_pen` exposes touch and XY axes. The supplied source tree defines and assigns both names in its Huawei THP/TS Kit input paths. The exact source revision is unknown. `wm size` reports 1600x2560. `dumpsys display` reports 60, 90 and 120 Hz modes, with mode 1 at 60 Hz active. Huawei publishes 2560x1600, the same pixel dimensions with the axes rotated.

**Unknown:** Physical touch-controller IDs and panel part number. Normal shell could not read `event1` or `event2` bus/vendor/product/version attributes; `dumpsys input` also exposed no parsed IDs. No elevated retry was attempted.

**Execution notes:** The first host parser over-escaped its whitespace pattern and missed names and `wm` metrics. The corrected parser produced E017's results. The first `ts_pen` source search was too broad; a fixed-string search identified the exact name definitions and assignments.

**Not tested:** Touch/stylus event values, physical panel behavior, display mode switching, builds, boots or device changes.

**Next:** Keep panel/controller identity unresolved. Hardware bring-up still requires a software boot path; boot authorization remains blocked on exact-model unlock and validated recovery evidence.

# 2026-12-02 — Entry 018: Runtime VINTF XML inventory

**Research question:** Do readable runtime VINTF XML files clarify the E014 framework-manifest gaps, and is a formal checker already available?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready ADB target and exact model/device/build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Listed and parsed standard-partition VINTF XML from vendor, ODM, system and system_ext in memory. No raw manifests were saved. No elevated access, device state change or installation. A host search checked the Android SDK, extracted Huawei source tree and research repository, host PATH and Spotlight-indexed home files for `checkvintf`; ordinary device PATH and common binary locations were also checked.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E018](../evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md). Sixteen readable standard-partition VINTF XML files parsed successfully. The vendor device manifest declares ConfigStore 1.2 and Huawei AI `IAiEngineService/hiaiserver`, plus additional Huawei AI 2.1 services. E005 instead expects `IAiEngineService/default` from the framework side. The framework-side `gpucommon`, `configstore` and Huawei AI gaps remain as reported by E014's VINTF-aware `lshal` output.

**External:** AOSP documents the framework manifest/device compatibility matrix as one matching pair and the device manifest/framework compatibility matrix as the other.

**Inference:** This corroborates an apparent mismatch under standard AOSP VINTF rules; it is not a formal check result or proof of a HarmonyOS failure. `checkvintf` was absent from the host PATH, checked local roots, Spotlight's indexed home search and checked on-device locations. No tool was installed.

**Unknown:** Formal `checkvintf` result, full assembled Huawei runtime VINTF object, nonstandard HarmonyOS handling and compatibility with any specific GSI. APEX directories were not enumerated in this pass; E012 records ordinary-shell denial for `/apex`, and E014's `lshal` output remains the runtime-wide source used for the three gaps.

**Execution notes:** An initial multi-root `find` returned no paths with exit status 1. Listing each standard VINTF directory separately found the accessible files; the initial failure's cause was not established. All XML reads and parsing were in memory.

**Not tested:** VTS/CTS, HAL operation beyond E014's listing, GSI boot or device state changes.

**Next:** Keep the VINTF result as an AOSP-based inference until a trusted checker and complete inputs become available. Boot testing remains gated on an exact-model authorized unlock path and validated recovery plan.

# 2026-12-02 — Entry 019: Huawei MLR-W09 source listing

**Research question:** Does Huawei's official portal list a source package for the global MLR-W09 and HarmonyOS 4.3.0 line?

**Scope:** Read-only requests to the official open-source listing. Inspected served HTML as text to identify the GET endpoint; no page script was executed. Parsed search results in memory and omitted portal identifiers and download URLs. No source package was downloaded.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md). A global keyword query for `MLR-W09` returned one Huawei source row, `MLR-W09_ HarmonyOS4.3.0`, size 584.08 MB, portal release date 2026-05-31 07:01:08 UTC. A broader `MLR` search returned six rows covering this global model and MLR-AL00/AL10 HarmonyOS 5.1.0, 6.0.0 and 6.1.0 packages.

**External:** The official portal provides source code and an email route for source requests or questions if a matching package cannot be found.

**Inference:** The portal row matches the connected tablet's model and major OS line and is a plausible origin for the supplied tree. The row does not name firmware `.118`; the local tree's README says phone software version `2026-03-18` and the extracted directory has no archive identity. Exact tree-to-row and firmware correspondence remain unknown. The extracted tree remains sufficient for further inspection.

**Not tested:** Downloading the portal package, building, or device use.

**Next:** Continue using the supplied tree as candidate source. Preserve the exact source revision and `.118` match as unknown until a package identity or version-specific source marker is available.

# 2026-12-02 — Entry 020: Kernel module inventory

**Research question:** Does the running kernel expose loadable-module names or standard module directories that identify peripheral driver families?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and exact model/device/build properties were checked before queries; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Read `/proc/modules`, filtered `/proc/mounts` in memory, and checked standard module directories. No module binaries were read or copied. No elevated access or state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** `/proc/modules` returned exit 0 with zero stdout and stderr bytes. The active kernel config has `CONFIG_MODULES=y` (E004). The standard `/vendor/lib/modules`, `/vendor_dlkm/lib/modules`, `/odm/lib/modules`, `/system/lib/modules` and `/vendor/etc/modules.load` paths were not found. `/vendor_dlkm` exists as a directory but has no mountpoint in `/proc/mounts`; E001's by-name inventory contains no `vendor_dlkm` partition.

**Inference:** There were no loadable module records at capture, so this pass found no module names to map to the extracted source tree. The observation does not establish whether peripheral drivers are built in or loaded from another path.

**Unknown:** Exact peripheral driver selection and built-in versus loadable status for individual devices.

**Not tested:** Module operations, builds, peripheral operation or device state changes.

**Next:** Continue with offline driver/config correlation only where it can reveal device-specific names. Hardware function testing remains gated on an authorized boot path.

# 2026-12-02 — Entry 021: Peripheral kernel configuration comparison

**Research question:** Do selected active kernel configuration values for wireless, audio, camera and sensor-hub support match the owner-supplied Huawei defconfig?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and the expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector read `/proc/config.gz` only after its device guard passed. The full config was decompressed and filtered in memory; only 18 allowlisted symbols were output. No raw config or property output was saved, no privilege escalation was attempted, and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E021](../evidence/2026-12-02-mlr-w09-4.3.0.118/E021-peripheral-kernel-config.md). All 18 selected flags match `merge_charlotte_defconfig`, including Huawei Wi-Fi with `HI1102_WIFI=m`, Huawei audio/Audio Kit, HISP350 camera support and sensor-hub version support. `CONFIG_BT=n` matches the defconfig even though `CONFIG_HUAWEI_BTB_CHECK=y`.

**Inference:** This selected match strengthens the platform link between the candidate source tree and the running kernel. It does not prove the supplied tree is the exact firmware source or reveal the fitted peripheral parts. E020's empty `/proc/modules` snapshot means the configured HI1102 module is not confirmed as the running Wi-Fi implementation. The disabled generic Bluetooth flag does not prove Bluetooth hardware or HarmonyOS Bluetooth support is absent.

**Unknown:** Exact connectivity, audio, camera and sensor components, their runtime driver bindings, and exact source-revision correspondence.

**Not tested:** Peripheral operation, module loading, camera capture, audio, sensor readings, Kconfig resolution, builds or device changes.

**Next:** Continue with read-only or offline evidence that can associate runtime peripheral services with candidate driver families; do not infer fitted parts from config flags alone.

# 2026-12-03 — Entry 022: Runtime sensor type inventory

**Research question:** Which standard sensor categories does the running Android SensorService advertise, and can this inventory identify the physical sensor parts?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and the expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed the sensor-list section of `dumpsys sensorservice` in memory. Printed only aggregate standard-category counts; sensor names, vendor strings, handles and client details were omitted and not saved. No privilege escalation or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E022](../evidence/2026-12-03-mlr-w09-4.3.0.118/E022-runtime-sensor-type-inventory.md). SensorService exited 0 and exposed 25 list entries. The aggregate filter mapped 22 to 10 standard categories and left three type values unnamed.

**Inference:** The framework advertises motion and environmental sensor categories, but entries may be virtual or fused and do not count physical parts. The inventory does not identify exact components or prove that readings work.

**Unknown:** Sensor names and vendors, physical versus virtual entries, component models, accuracy and valid event output.

**Not tested:** Sensor activation, event values, sampling, calibration, HAL behavior, power use or device changes.

**Execution note:** The first host filter returned zero records because its field pattern did not allow whitespace before the `type` colon. A schema-only pass exposed the field shape without outputting values; the adjusted filter matched 25 type fields. Raw sensor-service output was not saved.

**Next:** Use source or runtime metadata only where it can distinguish actual component bindings; avoid interpreting framework sensor types as a physical bill of materials.

# 2026-12-03 — Entry 023: Runtime camera service inventory

**Research question:** How many cameras does the running Android CameraService enumerate, and what facing values does its inventory report?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and the expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed the reported camera device count and facing fields from `dumpsys media.camera` in memory. Camera IDs, other metadata, clients and raw output were omitted and not saved. No camera was opened, no frames were captured and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E023](../evidence/2026-12-03-mlr-w09-4.3.0.118/E023-runtime-camera-inventory.md). CameraService exited 0 and reported five devices: two front-facing and three back-facing.

**Inference:** The framework enumerates five camera devices, but logical/multi-camera entries may represent multiple sensors. The inventory does not establish physical camera count or image-capture function.

**Unknown:** Camera IDs and sensor models, logical-to-physical mapping, HAL behavior and valid frame output.

**Not tested:** Camera open, preview, capture, video, flash, concurrent operation or device changes.

**Next:** Keep the camera hardware mapping unknown unless a safe, non-invasive runtime source exposes component-level evidence; do not open cameras on this pass.

# 2026-12-03 — Entry 024: Audio policy inventory screen

**Research question:** Can the ordinary Android audio-policy dump identify the tablet's available or active audio device routes?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and the expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed `dumpsys media.audio_policy` in memory and emitted only allowlisted token-presence results and section counts. No raw output or client details were retained. No route or device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E024](../evidence/2026-12-03-mlr-w09-4.3.0.118/E024-audio-policy-screen.md). The ADB command exited 0 with no stderr. The dump contained standard speaker, earpiece, built-in microphone, wired, USB and Bluetooth type tokens. No exact `Available output devices` or `Available input devices` heading was found by the filter.

**Inference:** These token mentions do not establish route availability, connection or activity. The checked heading patterns did not yield a route inventory.

**Unknown:** Active and available routes, audio codec/amplifier parts, and whether playback or recording works.

**Not tested:** Playback, recording, route changes or device changes.

**Execution note:** The first pass only found generic tokens across the full dump. A follow-up searched the two expected available-device headings and found no sections. Neither pass saved raw output.

**Next:** Keep audio routing and component identity unknown until a safe query yields a bounded route list.

# 2026-12-03 — Entry 025: Wi-Fi driver-link screen

**Research question:** Does ordinary sysfs metadata expose the driver link for the tablet's WLAN interfaces?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Listed network class entries and checked `device/driver` and `phy80211` driver paths. Interface names and addresses were suppressed; MAC addresses and network state were not read. No elevation or device change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E025](../evidence/2026-12-03-mlr-w09-4.3.0.118/E025-wifi-driver-link-screen.md). Two interface names matched the WLAN pattern and both had `phy80211` links. The tested `device/driver` paths were not detected by ordinary-shell `test -e` or `test -L`; no driver basename was returned.

**Inference:** The checked paths do not identify the driver. Their negative tests do not establish whether the links are absent or unreadable. The configured HI1102 module in E021 is not confirmed as the running driver, and E020 listed no loaded modules.

**Unknown:** WLAN driver binding, exact connectivity hardware, path visibility and actual Wi-Fi operation.

**Not tested:** Interface state, MAC address, scans, connections, network traffic or module operations.

**Execution note:** An initial readlink resolution returned no target. A follow-up checked the standard phy path and also found no driver link. No alternate privilege path was attempted.

**Next:** Leave the Wi-Fi driver unknown unless ordinary, non-sensitive metadata exposes a driver binding.

# 2026-12-03 — Entry 026: Bluetooth adapter status

**Research question:** Does the Android Bluetooth manager report an enabled adapter on the running tablet?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Parsed only enabled and adapter-state fields from `dumpsys bluetooth_manager`. Addresses, names, paired-device details and raw output were not retained. No setting or device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E026](../evidence/2026-12-03-mlr-w09-4.3.0.118/E026-bluetooth-adapter-status.md). The ADB command exited 0 with no stderr; the manager reported `enabled=true` and state `ON`.

**Inference:** Android reports Bluetooth enabled, but radio discovery or data transfer has not been demonstrated. The result does not identify the driver or explain the relationship to E021's generic `CONFIG_BT=n`.

**Unknown:** Controller, transport, driver, HAL path and profile operation.

**Not tested:** Scanning, pairing, connecting, data transfer, audio or settings changes.

**Next:** Leave Bluetooth hardware and end-to-end operation unknown; do not scan, pair or change settings without a separately scoped experiment.

# 2026-12-03 — Entry 027: Sensor kernel options

**Research question:** Which sensor-related options in the candidate Huawei defconfig also appear in the active kernel config, and do their source descriptions identify candidate sensor families?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Compared the active config against the candidate defconfig for 15 allowlisted symbols in memory. Read selected source Kconfig text only; no scripts or binaries were run. No full config was retained and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1, ripgrep 15.2.0. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E027](../evidence/2026-12-03-mlr-w09-4.3.0.118/E027-sensor-kernel-options.md). All 15 selected flags matched and were enabled. The candidate Kconfig describes `HUAWEI_HALL_INPUTHUB` as a light-hall AK8789 driver, `SENSORS_COLOR_AP` generically as an XYZ color sensor, and `INPUTHUB_MOCK_SENSOR` as mock-sensor feature support.

**Inference:** The AK8789 description identifies a candidate driver family in the supplied tree, not confirmed hardware. The mock-sensor config does not prove the mock feature is instantiated. The selected matches do not establish exact source revision correspondence.

**Unknown:** Physical parts, driver bindings, mock-sensor runtime use and correspondence to firmware `.118`.

**Not tested:** Sensor readings, activation, calibration, hardware identity, Kconfig resolution, builds or device changes.

**Next:** Keep exact sensor part IDs unknown unless another ordinary, non-sensitive source exposes a runtime binding.

# 2026-12-03 — Entry 028: Sensor name correlation screen

**Research question:** Do sensor-service names expose an allowlisted Hall, AK8789 or color label that can be correlated with the candidate sensor config?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The `dumpsys sensorservice` list was filtered in memory for three allowlisted name terms. Only match counts were output; names, vendors, handles, clients and raw output were discarded. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E028](../evidence/2026-12-03-mlr-w09-4.3.0.118/E028-sensor-name-correlation.md). One generic Hall label matched; no AK8789 or color label matched the 25 sensor-list records.

**Inference:** The generic Hall label is consistent with a Hall-category service entry, but not a specific part or driver binding. A zero label count does not prove a component is absent.

**Unknown:** Exact sensor name/vendor, physical part and source-driver binding.

**Not tested:** Sensor values, activation, calibration or device changes.

**Next:** Leave exact sensor identity unresolved unless a permitted, non-sensitive runtime source provides a binding.

# 2026-12-03 — Entry 029: Camera sensor config screen

**Research question:** Does the active kernel config enable named camera-sensor options in the candidate source tree's `CONFIG_KERNEL_CAMERA_USE_*` namespace?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Compared only the enabled `CONFIG_KERNEL_CAMERA_USE_*` sets in memory. No full config was retained and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E029](../evidence/2026-12-03-mlr-w09-4.3.0.118/E029-camera-sensor-config-screen.md). The active and candidate configs each enabled three options in this namespace; all matched, and none named a sensor model.

**Inference:** The selected camera framework flags match the candidate config, but no camera sensor model is selected in this namespace. Other product or board data could carry the mapping.

**Unknown:** Camera modules, physical sensors, omitted product configuration and exact firmware/source relationship.

**Not tested:** Camera HAL operation, capture, Kconfig resolution, builds or device changes.

**Next:** Keep the physical camera mapping unknown unless an allowed product/board source provides explicit model evidence.

# 2026-12-03 — Entry 030: Camera config filename screen

**Research question:** Do filenames under the standard vendor camera-config directory identify camera sensor models?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Counted names under `/vendor/etc/camera` and files through depth 3. Checked common sensor-model filename prefixes only; did not read file contents or calibration data. No paths or names were retained and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E030](../evidence/2026-12-03-mlr-w09-4.3.0.118/E030-camera-config-filename-screen.md). The top-level listing had 15 entries; a depth-3 file inventory returned 105 paths. No filename matched the checked common sensor-model prefixes.

**Inference:** The bounded filename scan did not identify camera sensors. Generic names or file contents could still encode the mapping.

**Unknown:** File meanings, camera sensor models, calibration contents and logical-to-physical mapping.

**Not tested:** Camera config contents, calibration, HAL behavior or capture.

**Next:** Keep file contents unexamined unless a safe, targeted parser can avoid exposing calibration data and the work has a specific model-identification question.

# 2026-12-03 — Entry 031: Wi-Fi filename screen

**Research question:** Do bounded vendor Wi-Fi and firmware filenames identify the running Wi-Fi chipset or driver family?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Ran depth-2 filename searches on standard Wi-Fi and firmware paths. Printed only counts and allowlisted pattern matches. No filenames, file contents, network data or raw output were saved. No elevation or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E031](../evidence/2026-12-03-mlr-w09-4.3.0.118/E031-wifi-filename-screen.md). `/vendor/etc/wifi` returned seven files; one broad pattern matched, but none matched the specific chipset patterns checked. Four other firmware path searches exited 1 with stderr; the error text was not retained. One search yielded two file paths before the error.

**Inference:** The bounded filename search does not identify the active Wi-Fi driver or chipset. Non-zero path searches do not establish absence; their causes remain unknown.

**Unknown:** Broad filename match, firmware location, active driver and Wi-Fi hardware.

**Not tested:** File contents, firmware loading, Wi-Fi scans, association, traffic or device changes.

**Execution note:** The first broad pattern produced one hit in the Wi-Fi config directory. A follow-up split the pattern into specific family checks; all returned zero. No filename was printed or retained.

**Next:** Leave Wi-Fi driver identity unresolved unless a permitted metadata source exposes an unambiguous binding.

# 2026-12-03 — Entry 035: Wi-Fi service status

**Research question:** Does Android's Wi-Fi service report a coarse adapter state or driver metadata that identifies the running chipset?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Filtered `dumpsys wifi` in memory for top-level state, driver/firmware labels and chipset token counts. SSIDs, BSSIDs, MACs, network details, driver-version values and raw output were discarded. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E035](../evidence/2026-12-03-mlr-w09-4.3.0.118/E035-wifi-service-status.md). The ADB command exited 0; the filtered top-level state was enabled. Driver/version field labels appeared, but no HI1102/HiSilicon Wi-Fi tokens were found and the values were withheld.

**Inference:** This does not identify the active driver or prove connectivity.

**Unknown:** Driver version, chipset, binding and Wi-Fi function.

**Not tested:** Scans, association, traffic, MACs or device changes.

**Execution note:** The first host filter overcounted unrelated `enabled=true` values. Those counts were discarded. An anchored parser returned the coarse state; it emitted a non-fatal Python deprecation warning while splitting field labels.

**Next:** Leave Wi-Fi driver identity unknown unless safe metadata exposes an unambiguous binding.

# 2026-12-03 — Entry 036: OMC header screen

**Research question:** Can the two `.omc` files under `/vendor/etc/audio` be classified from a minimal header without reading their contents?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Read the first 16 bytes of two `.omc` files and classified signatures in memory. No names, sizes, raw bytes or full contents were retained. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E036](../evidence/2026-12-03-mlr-w09-4.3.0.118/E036-omc-header-screen.md). Both 16-byte signatures were unrecognized binary data; header reads completed without stderr.

**Inference:** The file format and purpose remain unknown. No evidence about audio hardware or operation follows from the header result.

**Unknown:** `.omc` format, contents and role.

**Not tested:** Full parsing, execution, audio function or device changes.

**Next:** Leave the files unread unless a reviewed format-aware parser and a specific metadata question are available.

# 2026-12-03 — Entry 032: Sysfs driver registry screen

**Research question:** Can ordinary sysfs driver registries connect candidate Hall/color sensor drivers to bound tablet devices?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Listed platform, I²C and SPI driver registries, then counted candidate-family symlink entries in memory. Driver names, device links and raw errors were not retained. No privilege escalation or device change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E032](../evidence/2026-12-03-mlr-w09-4.3.0.118/E032-sysfs-driver-registry-screen.md). The parent registries listed 300 platform, 83 I²C and 2 SPI driver entries. Candidate-directory enumeration returned non-zero with stderr for 27 platform and one I²C path; bound-device counts were unavailable. Offline source maps the enabled Hall option to an AK8789 implementation and lists seven color-sensor candidates.

**Inference:** Candidate source and config do not prove which driver is registered or bound. Enumeration errors do not prove absence.

**Unknown:** Exact registered/bound sensor drivers, physical sensor parts and the cause of the path errors.

**Not tested:** Other access methods, driver loading, sensor function or device changes.

**Execution note:** After non-zero sysfs enumeration, no alternate utility or privilege path was tried.

**Next:** Leave sensor driver binding unknown unless a permitted, ordinary read-only query exposes it.

# 2026-12-03 — Entry 033: Audio kernel options

**Research question:** Do selected Huawei Audio Kit and SoC audio options in the candidate defconfig match the active kernel config?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Compared 15 allowlisted active config symbols with the candidate defconfig in memory. Listed `/vendor/etc/audio` filenames only; no audio config contents or raw config were saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E033](../evidence/2026-12-03-mlr-w09-4.3.0.118/E033-audio-kernel-options.md). All 15 selected flags matched, including `CONFIG_SND_SOC_ASP_CODEC_CODECLESS=y`. The source Kconfig describes the option as Smartstar ASP codec-less support. Five filenames were found under `/vendor/etc/audio`, with no checked audio/codec terms.

**Inference:** The source/config pair supports a candidate Huawei Audio Kit path but does not identify physical codec or amplifier hardware. No active route or audio function was established.

**Unknown:** Codec/amplifier parts, active route, playback and recording behavior.

**Not tested:** Audio playback/recording, route changes, builds or device changes.

**Next:** Leave physical audio mapping unknown unless safe metadata exposes an unambiguous component binding.

# 2026-12-03 — Entry 034: Audio XML token screen

**Research question:** Do small text XML files under `/vendor/etc/audio` name codec or amplifier candidates from the Huawei source tree?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`. One ready target and expected model, device and build properties were checked; serial not retained.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. Read three XML files under 256 KiB into memory and searched only allowlisted source-derived codec terms. No file contents or paths were saved or printed. Two `.omc` files were not opened.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E034](../evidence/2026-12-03-mlr-w09-4.3.0.118/E034-audio-xml-token-screen.md). The three XML files contained zero matches for the candidate codec/amplifier tokens; two `.omc` files were left unread.

**Inference:** The bounded XML scan does not identify the physical audio hardware or active route.

**Unknown:** Codec/amplifier parts, active route, `.omc` meaning and audio function.

**Not tested:** `.omc` content, playback, recording, route changes or device changes.

**Next:** Keep audio mapping unknown unless another safe metadata source yields an unambiguous component binding.

# 2026-12-03 — Entry 037: Extracted source build-input screen

**Research question:** Does the owner-supplied extracted Huawei source tree contain the inputs needed to reproduce a kernel or boot artifact for MLR-W09 firmware `4.3.0.118(C301E3R1P2)`?

**Scope:** Offline inventory of package entries, selected build-input paths, README instructions and host tool availability. No package-supplied scripts, build files or binaries were executed; the host compiler was queried for version only. No compilation or device operation was attempted, and no source files were copied into the repository.

**Tools:** macOS 27.2.1, Python 3.14.4, Apple clang 21.0.0, shell `find`. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E037](../evidence/2026-12-03-huawei-source-build-input-screen.md). The extracted tree contains the candidate `merge_charlotte_defconfig`, but the checked cross-toolchain paths are absent. The host provides Apple clang targeting macOS, not the Linux-host toolchain named in `README_Kernel.txt`. The package has no checked Android product, boot-image or ramdisk inputs through depth 4. The package README names `Image.gz` while the version note says `zImage` and describes assembling a boot image from additional inputs.

**Inference:** This extracted source is useful for static kernel research, but the checked tree and host do not establish a reproducible MLR-W09 `.118` kernel or boot artifact path. The missing build inputs and conflicting output names leave that recipe unresolved.

**Unknown:** Exact source revision and firmware correspondence, supported build host/compiler, full product configuration, ramdisk, kernel command line, boot-image format and signing requirements.

**Not tested:** Compilation, toolchain installation, image assembly, boot authorization, booting or device changes.

**Next:** Keep the source as a candidate. A reproducible build claim requires a documented Linux build environment and complete firmware-matched inputs; no device experiment follows from this inventory.

# 2026-12-03 — Entry 038: Huawei model-specific recovery screen

**Research question:** Does Huawei's public support material confirm a recovery or firmware-restoration procedure for the global MLR-W09 on firmware `4.3.0.118(C301E3R1P2)`?

**Scope:** Read-only review of Huawei's global MatePad Mini support page and official generic recovery/update guidance. Search results were reviewed; the global product-support, UK guidance and HiSuite pages opened using a browser-backed web tool. The global rooted-device article surfaced in search results, but its browser open returned an inaccessible-page error; E016 records an earlier direct retrieval. No support contact was sent, no recovery software was installed, and the tablet was not queried or restarted.

**Tools:** Huawei support website, browser-backed web search/open, accessed 2026-12-03. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** See [E038](../evidence/2026-12-03-huawei-model-specific-recovery-screen.md). Huawei's global support page lists MLR-W09. The reviewed recovery instructions describe generic HiSuite and eRecovery/eUpdate flows, warn about device support variation and data loss, and do not identify this model or firmware. The current Mac HiSuite page lists backup/restore and file/media management, but not system recovery.

**Inference:** A support page for the product and general restore instructions do not amount to a verified recovery path for the target unit. No firmware-specific restoration target is documented in the reviewed material.

**Unknown:** MLR-W09 compatibility with HiSuite or eRecovery/eUpdate; the restore version/region; whether a boot-image modification can be recovered; whether restoration preserves data.

**Not tested:** Fastboot or recovery entry, HiSuite detection, package download, restore, downgrade or device changes.

**Next:** Keep boot authorization blocked until a model/firmware-specific restore path is independently verified alongside an authorized unlock method.

# 2026-12-03 — Entry 039: Huawei source ARM64 image targets

**Research question:** Which kernel image names do the extracted source tree's ARM64 rules declare for `merge_charlotte_defconfig`, and do they support the package README's `Image.gz` and `zImage` statements?

**Scope:** Read-only inspection of the ARM64 Makefiles and candidate defconfig. No `make`, Kconfig, or package-supplied script or binary was run. No compilation or device operation was attempted.

**Tools:** macOS 27.2.1, ripgrep 15.2.0, shell `sed` and `rg`. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E039](../evidence/2026-12-03-huawei-arm64-image-targets.md). The candidate config sets `CONFIG_ARM64_LZ4=y`; the ARM64 `all` target adds `Image.lz4`, while `KBUILD_IMAGE` separately points to `Image.gz`. The boot target list includes `Image.gz` and `Image.lz4` but not `zImage`. The package README names do not consistently match these declarations.

**Inference:** The candidate source declares `Image.lz4` as the default ARM64 `all` target, but this does not prove what Huawei packaged for firmware `.118`. The build/boot artifact remains unverified.

**Unknown:** Firmware-specific target overrides, actual artifact selected by Huawei, packaging inputs and exact source revision.

**Not tested:** Make target execution, compilation, image packaging, booting or device changes.

**Execution note:** An initial attempt to read the repository evidence file from the extracted source root returned `No such file or directory` (exit 1); the source inspection itself completed from the correct root. A targeted `rg` search for `zImage` in the ARM64 source returned no match; its exit status was not captured.

**Next:** Keep the candidate source output as a static clue only; a firmware-matched build still requires exact inputs and a reviewed toolchain environment.

# 2026-12-03 — Entry 040: Live ARM64 image configuration

**Research question:** Does the running MLR-W09 config enable the same `CONFIG_ARM64_LZ4` option as the candidate `merge_charlotte_defconfig` used in E039?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard confirmed one ready device and matched model, device and firmware; serial not retained.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The guard queried model/device/build properties, then read `/proc/config.gz`. The host decompressed the config in memory and printed only the allowlisted `CONFIG_ARM64_LZ4` line and its candidate-config comparison. No raw config or serial was saved or printed. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E040](../evidence/2026-12-03-mlr-w09-4.3.0.118/E040-live-arm64-image-config.md). The live and candidate configs both report `CONFIG_ARM64_LZ4=y`; the filtered comparison returned `selected_config_match=true`.

**Inference:** This is consistent with the candidate `Image.lz4` default target identified in E039, but one symbol does not establish source or artifact identity.

**Unknown:** Exact source revision, full config identity, firmware build target and kernel artifact consumed by the vendor boot-image process.

**Not tested:** Compilation, artifact inspection, image packaging, booting or device changes.

**Next:** Preserve this as a limited config correspondence; do not claim a firmware-matched kernel build.

# 2026-12-03 — Entry 041: Huawei package image-reference screen

**Research question:** Do the extracted tree's `vendor` or `external` build files identify which ARM64 kernel image is consumed by an MLR-W09 boot-image packaging step?

**Scope:** Read-only filename/content search of selected build-metadata file types in `vendor` and text files in `external`. Searched image target names only; no source scripts or binaries were executed. No files or device state changed.

**Tools:** macOS 27.2.1, Python 3.14.4, ripgrep 15.2.0. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E041](../evidence/2026-12-03-huawei-packaging-reference-screen.md). The selected `vendor` build-metadata search returned zero files for the image/boot tokens. All-file `vendor` and `external` searches also returned zero files for `Image.lz4` and `KBUILD_IMAGE`. All three searches returned `rg` exit status 1, meaning no matches.

**Inference:** The searched metadata does not expose an explicit artifact-to-boot-image packaging link. This bounded negative result does not establish that packaging logic is absent from all source, generated files or binaries.

**Unknown:** Which image Huawei's firmware build consumes, where boot-image assembly occurs, and whether this extracted tree matches firmware `.118`.

**Not tested:** Builds, boot-image assembly, image parsing, booting or device changes.

**Next:** Keep package image selection unresolved unless another allowed source exposes a firmware-specific packaging rule.

# 2026-12-03 — Entry 042: Boot-control slot query

**Research question:** Can the ordinary boot-control HAL getters identify the MLR-W09's slot count and currently running slot after E002's OTA properties returned empty?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard confirmed one ready device and matched model, device and firmware; serial not retained.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Ran only `bootctl get-number-slots`, `bootctl get-current-slot` and a shell PATH lookup. No setter, root command, special boot mode or device change was used.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** AOSP's current `bootctl` source identifies the selected commands as getters and separates mutating setters; see [E042](../evidence/2026-12-03-mlr-w09-4.3.0.118/E042-bootctl-slot-query.md). The Android 12 branch was not accessible through the browser tool.

**Observed:** The guarded target matched MLR-W09 / HWMLR / firmware 4.3.0.118. Both getters returned exit 127 with no stdout and stderr present; `command -v bootctl` returned no path. The stderr text was not retained.

**Inference:** No slot count or current slot was obtained. The command failure does not distinguish a missing binary from other reasons. The slot layout remains unknown.

**Unknown:** Classic A/B versus virtual A/B versus neither; current slot; whether a boot-control service exists outside the unavailable command path.

**Not tested:** Alternate utilities/paths, raw partition reads, Fastboot or recovery, boot changes or writes.

**Next:** Leave the layout unknown unless ordinary supported metadata becomes available; do not substitute an elevated or special-mode query.

# 2026-12-03 — Entry 043: Android 12 GSI VINTF exact-interface screen

**Research question:** Does the pinned Android 12 GSI base framework manifest contain the exact interface/instance tuples required by the stock MLR-W09 device compatibility matrix?

**Scope:** Re-fetched the pinned AOSP XML as text, decoded it in memory, verified its SHA-256 against E012, and compared only the 11 E005 interface/instance tuples. No GSI image or device XML was downloaded or saved. No device command was run.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E043](../evidence/2026-12-03-android12-gsi-vintf-exact-interface-screen.md). The pinned manifest hash matches E012. Seven E005 tuples appear with exact interface/instance names. Six versions are 1.0; `android.hidl.manager` is declared at 1.2 while E005 requests 1.0. The other four tuples are absent from this base manifest.

**Inference:** This sharpens E012's name-only result but does not establish full GSI compatibility. Additional framework fragments can change the assembled manifest, and the version relation was not checked with Android 12 `checkvintf`.

**Unknown:** Final GSI framework manifest composition, formal checker result, runtime compatibility and bootability.

**Not tested:** Full VINTF composition, `checkvintf`, GSI build, VTS/CTS, HAL startup or device changes.

**Execution note:** The browser reader again failed to open pinned Gitiles file URLs; direct `curl` text retrieval succeeded and the decoded manifest hash matched E012. `checkvintf` remains absent from the current host PATH, and E018 records the more extensive host/device search and incomplete APEX access.

**Next:** Keep the standard AOSP mismatch as an inference until the complete framework manifest and a formal checker result are available.

# 2026-12-03 — Entry 044: Android 12 libvintf HIDL version matching

**Research question:** Does the Android 12 VINTF checker treat the base GSI's `android.hidl.manager@1.2::IServiceManager/default` as satisfying E005's `@1.0` requirement?

**Scope:** Read-only inspection of the Android 12 `platform/system/libvintf` source at the release branch head. Pinned the branch head and traced version comparison through matrix-instance, matrix-HAL, manifest and top-level compatibility-check code. No device command was run and no source copy was retained.

**Tools:** curl 8.7.1, Gitiles `?format=TEXT`, `git ls-remote`, Python standard library, `base64`, `rg`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The Android 12 release branch head resolved to AOSP commit [`9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4`](https://android.googlesource.com/platform/system/libvintf/+/9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4/). `VersionRange::supportedBy` accepts a provided version with the same major and a minor version at least as high as the required minimum. `MatrixInstance::isSatisfiedBy` additionally compares package, interface and instance. `MatrixHal::isCompatible` uses this for matrix entries; `HalManifest::checkIncompatibleHals` checks manifest instances against mandatory matrix entries; `VintfObject::checkCompatibility` calls the framework-manifest/device-matrix direction. The pinned source links are listed in [docs/sources.md](../docs/sources.md).

**Observed:** E005 requires `android.hidl.manager@1.0::IServiceManager/default`; E043 finds the exact package/interface/instance in the GSI base manifest at 1.2.

**Inference:** The 1.2 declaration satisfies this individual 1.0 requirement under the pinned Android 12 libvintf semantics. The version difference is not a mismatch for this tuple. This resolves the version question left open by E043, but not the other four required tuples absent from that base manifest.

**Unknown:** Whether other framework fragments provide the four absent tuples; compatibility of the complete GSI VINTF inputs; runtime compatibility or bootability.

**Not tested:** `checkvintf`, full VINTF assembly, a GSI image, VTS/CTS, HAL startup or device changes.

**Next:** Treat the manager requirement as satisfied under Android 12 semantics. Resolve the remaining entries only if complete candidate framework inputs or a concrete image become available.

# 2026-12-03 — Entry 045: Extracted Huawei tree firmware-identifier search

**Research question:** Does the extracted Huawei source tree identify the running MLR-W09 firmware sub-build `4.3.0.118(C301E3R1P2)`?

**Scope:** Read-only ripgrep search for the exact firmware and region/build identifiers across the extracted tree's textual files, including hidden and ignored files. `.git` directories were excluded. No file contents were retained; no source or binary was executed.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E045](../evidence/2026-12-03-huawei-source-firmware-identifiers.md). Neither `4.3.0.118` nor `C301E3R1P2` matched a text file. Both searches returned exit status 1 with empty stderr.

**Inference:** The extracted tree cannot be tied to the device's exact firmware sub-build through these textual identifiers. E003's shared kernel/platform markers and E019's model/major-OS portal listing remain candidate-family evidence only.

**Unknown:** Whether the extracted tree is the E019 portal package, which source revision it contains, and whether it matches the device's September 2026 kernel build.

**Not tested:** Binary metadata, source execution, compilation, packaging, archive contents or device changes.

**Next:** Keep the exact source-to-firmware relationship unknown; continue using the extracted tree as a candidate platform-family source for offline comparisons.

# 2026-12-03 — Entry 046: Wi-Fi service metadata extraction attempt

**Research question:** Do the Wi-Fi driver, chipset or software-build fields in `dumpsys wifi` expose a reliable identifier for the running WLAN implementation?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The host guard found exactly one ready ADB target and checked the expected model, device and firmware before each query.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Queried `getprop` identity fields and `dumpsys wifi` twice, retaining only parser results for `DriverVersion`, `Chipsetinformation`, `currentSWbuild` and `previousSWbuild`. The raw dump, serial, MAC addresses, SSIDs, BSSIDs and network details were not printed or saved. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Both guarded `dumpsys wifi` calls exited 0. The first key/value parser found no fields. A second label-aware parser found occurrences, but its candidate text did not yield trustworthy values: it captured label/separator context for two fields, while the other two candidates failed the strict character filter. The raw dump and captured stderr were discarded.

**Inference:** No reliable driver, chipset or software-build identifier was obtained. This parser result does not show that the dump lacks those values; the field formatting or surrounding context is unresolved. E035's prior allowlisted scan likewise identified labels but retained no values.

**Unknown:** Active Wi-Fi driver, chipset, driver version and whether those metadata fields contain a stable identifier.

**Not tested:** Network connectivity, scans, association, traffic, MAC addresses, alternative privileges or device changes.

**Next:** Do not repeat this dump query. Inspect an independent offline source for how these fields are populated before selecting any further read-only probe.

# 2026-12-03 — Entry 047: WLAN device uevent screen

**Research question:** Does ordinary sysfs `uevent` metadata identify the driver or hardware behind the MLR-W09 WLAN interfaces?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard found exactly one ready target and matched model, device and firmware.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Listed `/sys/class/net`, filtered WLAN interface names in memory and attempted to read only each matching `/device/uevent` file. The collector retained counts, exit codes and stderr-presence flags only. Interface names, paths, MAC addresses, network data and raw errors were not retained. No elevated access or device change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E047](../evidence/2026-12-03-mlr-w09-4.3.0.118/E047-wlan-device-uevent.md). The network-class listing exited 0 and the filter found two WLAN interfaces. Both `uevent` reads exited 1 with stderr; the error text was discarded.

**Inference:** The ordinary shell did not provide driver metadata through these paths. The result does not distinguish inaccessible files from missing paths.

**Unknown:** Readability or existence of the interface `uevent` files; active driver and chipset.

**Not tested:** Elevated access, alternate access paths, network operation or device changes.

**Next:** Treat the denial as a limit; do not retry through elevated or alternate paths. Continue with offline source analysis.

# 2026-12-03 — Entry 048: Huawei tree Wi-Fi dump-field search

**Research question:** Does the extracted source tree contain the implementation behind the Wi-Fi driver/chipset/build labels seen in E035?

**Scope:** Filename-only search across hidden and ignored text files in the extracted tree, excluding `.git` directories. Matching paths and counts only; no source lines copied and no code executed.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E048](../evidence/2026-12-03-huawei-wifi-dump-field-search.md). The literal `Chipsetinformation`, `currentSWbuild` and `previousSWbuild` searches returned no files. `DriverVersion` matched 24 text files, including generic Realtek staging-driver sources and bundled printing sources.

**Inference:** The matches do not link a source implementation to the E035 dump fields or identify the active driver.

**Unknown:** Which service supplies the dump fields; active Wi-Fi driver and chipset.

**Not tested:** Source execution, build, additional device access or network operation.

**Next:** Treat the Wi-Fi chipset and driver as unknown; continue offline research in other unresolved subsystems.

# 2026-12-03: Entry 077: Android 12 Wi-Fi dump source screen

**Research question:** Does Android 12 AOSP source explain the Wi-Fi driver/firmware and Huawei-labelled software-build fields seen in E035?

**Scope:** Inspected the pinned Android 12 GSI Wi-Fi dump implementation and searched three pinned AOSP repositories for the exact Huawei field labels. No device query was repeated, following E046's instruction to inspect an independent source before considering another probe.

**Tools:** Git 2.54.0, curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** `WifiServiceImpl.dump` delegates to Wi-Fi subsystem dump methods. `WifiDiagnostics.dump` prints standard firmware and driver version fields, populated via `WifiNative.getFirmwareVersion()` and `getDriverVersion()`. See [E077](../evidence/2026-12-03-mlr-w09-4.3.0.118/E077-aosp-wifi-dump-source-screen.md).

**Observed:** Exact searches for `Chipsetinformation`, `currentSWbuild` and `previousSWbuild` returned no matches in pinned `frameworks/opt/net/wifi`, `packages/modules/Wifi` and `frameworks/base` Android 12 GSI repositories. `DriverVersion` searches found generic source matches, not the tablet's active driver.

**Inference:** AOSP explains its standard driver/firmware version fields but not the exact Huawei-labelled software-build names. The provider and values remain unknown.

**Not tested:** Repeating `dumpsys wifi`, additional device paths, driver operation, scans, association, traffic or device changes.

**Next:** Keep the WLAN driver/chipset unknown; do not repeat the Wi-Fi dump query without a newly identified, source-supported path.

# 2026-12-03 — Entry 049: Android 12 GSI product VINTF screen

**Research question:** Do the Android 12 AOSP ARM64 GSI product files directly add the four E005 tuples absent from E043's base framework manifest?

**Scope:** Pinned `platform/build` Android 12 release head and inspected the `aosp_arm64` product declaration, its named product fragments and the GSI VNDK list. Searched product files for the four HAL package names. No build, VINTF assembly or device query was run.

**Tools:** curl 8.7.1, Gitiles `?format=TEXT`, `git ls-remote`, Python 3.14.4, `base64`, `rg`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** See [E049](../evidence/2026-12-03-android12-gsi-product-vintf-screen.md). The `aosp_arm64` product file labels its system image as a GSI and includes generic system, system_ext, product and emulator-vendor configurations. Its product notes warn that the configuration is emulator-oriented. The named updatable-APEX configuration explicitly adds the CTS shim package.

**Observed:** The checked product files contain no direct HAL package reference for the four absent tuples. The only ConfigStore hits are `@1.0.so` and `@1.1.so` entries in `gsi/31.txt`, a VNDK library list. They are not manifest service declarations.

**Inference:** The sampled product configuration does not directly supply the missing HAL instances. It does not resolve VINTF fragments brought by module dependencies, APEX contents or generated manifests.

**Unknown:** Complete GSI product closure, final assembled manifest, formal checker result and runtime behavior.

**Not tested:** Product build, VINTF assembly, `checkvintf`, VTS/CTS or device changes.

**Next:** Keep the four entries unresolved until the complete candidate manifest inputs can be assembled or checked.

# 2026-12-03 — Entry 050: Device-tree root metadata screen

**Research question:** Do the live device-tree root properties expose a model or compatible string that maps to the known MLR-W09 and candidate-source labels?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard found exactly one ready target and matched model, device and firmware.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Read `/sys/firmware/devicetree/base/model` and `/sys/firmware/devicetree/base/compatible`. The collector retained only byte lengths, printable-string counts and booleans for a fixed marker list; raw values, serial and unrelated properties were not retained. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E050](../evidence/2026-12-03-mlr-w09-4.3.0.118/E050-devicetree-root-metadata.md). The `model` and `compatible` paths each exited 0 without stderr in both passes and returned one NUL-delimited item, with at least 95% ASCII-printable bytes. An initial value allowlist emitted no strings; the follow-up boolean check found none of the searched Huawei, HiSilicon, Kirin, MLR-W09, `charlotte`, `9010B` or `csv2` markers.

**Inference:** These root properties do not directly match the labels already associated with the device and candidate source. The underlying strings were not retained, so no other model/DTS match was assessed.

**Unknown:** Exact property values and board-specific device-tree source correspondence.

**Not tested:** Other paths, raw device-tree capture, privileged access or device changes.

**Next:** Keep the DTS match unknown; continue only with allowlisted metadata or offline source comparisons.

# 2026-12-03 — Entry 051: Device-tree source string match

**Research question:** Do the live device-tree root `model` or `compatible` strings occur literally in the extracted Huawei source tree's DTS/DTSI files?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard found exactly one ready target and matched model, device and firmware.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Read the two device-tree root properties and compared their values in memory against every `.dts` and `.dtsi` file in the extracted tree. No property value, serial, raw output or source line was retained. No source or device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E051](../evidence/2026-12-03-mlr-w09-4.3.0.118/E051-devicetree-source-string-match.md). Both guarded device-tree reads exited 0. Ripgrep listed 8,273 DTS/DTSI files; all were read without error. Neither live property string matched any file literally.

**Inference:** The extracted tree has no literal source-string match for the live root properties in DTS/DTSI files. This does not rule out generated, preprocessed or differently encoded source.

**Unknown:** Full source revision, generated device-tree inputs and any product overlay.

**Not tested:** Binary DTB files, other source types, compilation or device changes.

**Next:** Keep the exact DTS match unresolved unless a generated device tree or firmware-specific source input becomes available.

# 2026-12-03 — Entry 052: Device-tree root source-like corpus match

**Research question:** Do the live device-tree root `model` or `compatible` strings occur literally in source, configuration or documentation files in the extracted Huawei tree?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The ADB guard found exactly one ready target and matched model, device and firmware.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Read the two device-tree root properties and compared their NUL-delimited values in memory against a fixed source/configuration/documentation suffix and filename allowlist. The file listing excluded `.git` directories. Raw values, serial, output and source lines were not retained. No source or device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E052](../evidence/2026-12-03-mlr-w09-4.3.0.118/E052-devicetree-source-like-corpus-match.md). Ripgrep listed 154,138 files; the collector scanned 132,407 source-like, configuration and documentation files. Both guarded device-tree reads succeeded, all selected files were read, and neither property string matched literally.

**Inference:** The scanned text corpus does not provide a literal link from the live root properties to the extracted source tree. This remains a bounded negative result, not proof that the tree is unrelated.

**Unknown:** Exact source revision; generated, preprocessed, encoded and omitted-file matches.

**Not tested:** Binary DTBs, build outputs, compilation or device changes.

**Collection note:** A separate `dumpsys media.camera` metadata collector was invoked during this pass, but its tool result was reported as truncated and its aggregate output could not be recovered. No camera result is recorded, and that query was not repeated.

**Next:** Keep exact source correspondence unresolved; continue with offline source/build-input analysis rather than repeating the unavailable camera collection.

# 2026-12-03 — Entry 053: Standalone device-tree artifact screen

**Research question:** Does the extracted Huawei source tree contain an obvious standalone compiled device tree that could be compared with the live MLR-W09 root properties?

**Scope:** Offline and read-only. Listed files outside `.git`, checked known DTB/DTBO/FIT suffixes and read the first four bytes of each listed file. No file was executed or modified.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** See [E053](../evidence/2026-12-03-mlr-w09-4.3.0.118/E053-standalone-devicetree-artifact-screen.md). The listing contained 154,138 files. There were no checked DTB/DTBO/FIT suffixes and no file beginning with standard FDT magic; all header reads succeeded.

**Inference:** The extracted tree does not contain an obvious standalone, uncompressed FDT artifact at a file's start. This does not rule out embedded, compressed or generated device trees.

**Unknown:** Whether Huawei's build generates a DTB absent from the extracted tree or stores one inside another artifact.

**Not tested:** Decompression, archive extraction, full binary scans, builds or device changes.

**Next:** Treat exact board/source correspondence as unresolved; further progress requires a matching generated/firmware artifact or a model-specific source package identity.

# 2026-12-03 — Entry 054: Android 12 GSI allocator VINTF fragment

**Research question:** Does the pinned Android 12 ARM64 GSI product select a module whose manifest fragment supplies one tuple absent from E043's base manifest?

**Scope:** Read-only inspection of pinned AOSP `platform/build` and `platform/system/libhidl` files plus AOSP VINTF documentation. Traced the product inheritance and inspected the allocator service's module declaration and fragment. No product build, VINTF assembly, compatibility check or device query was run.

**Tools:** curl 8.7.1, Gitiles `?format=TEXT`, Python 3.14.4, `base64`, `rg`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** See [E054](../evidence/2026-12-03-android12-gsi-allocator-vintf-fragment.md). At the pinned Android 12 commits, `aosp_arm64.mk` inherits `generic_system.mk`, which inherits `handheld_system.mk`; this inherits `media_system.mk`, which inherits `base_system.mk`. The latter selects `android.hidl.allocator@1.0-service`. The pinned `system/libhidl` module attaches a framework VINTF fragment declaring `android.hidl.allocator@1.0::IAllocator/ashmem`. AOSP documentation states module-associated VINTF fragments are added at build time.

**Inference:** The product inputs select a service module with the exact tuple required by E005, making it a source-level candidate eighth tuple beyond E043's seven entries in the base manifest. The final assembled GSI manifest remains unverified. E049's earlier bounded product-file search did not follow this inheritance chain.

**Unknown:** Whether the complete build retains and assembles the fragment; the other three E043 base-manifest omissions; formal VINTF compatibility and runtime behavior.

**Not tested:** Product build, `assemble_vintf`, `checkvintf`, VTS/CTS, bootability or device changes.

**Collection note:** A separate attempt to fetch all 96 `target/product/*.mk` files had 87 retrieval errors. A shell loop also used zsh's special `path` variable, replacing `PATH` and causing its six fetch commands to fail with command-not-found errors. Both outputs were discarded and contribute no finding about the other three tuples.

**Next:** Keep full GSI compatibility unresolved until the product is built or a complete assembled manifest is available for a formal check.

# 2026-12-03 — Entry 055: Device-tree panel compatible listing attempt

**Research question:** Can ordinary read-only ADB enumerate live device-tree `compatible` properties and compare them in memory with the supplied source tree's panel driver table?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`. The collector's identity guard matched the model, device and firmware and found exactly one ready target.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. Listed paths named `compatible` under `/sys/firmware/devicetree/base`; the intended in-memory value comparison did not run. No property values or raw output were retained. No alternate path, privilege or state-changing action was used.

**Tools:** ADB/platform-tools version was not captured for this attempt. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** See [E055](../evidence/2026-12-03-mlr-w09-4.3.0.118/E055-devicetree-panel-compatible-listing.md). The supplied candidate `panel_drv.c` has 14 non-fake panel match entries. The guarded listing command exited 1 with stderr; the retained sanitized result is `devicetree_list_exit=1 stderr_present=True`. The stderr text was discarded, so its cause is unknown. No live compatible value was read.

**Inference:** This attempt provides no live panel match. It does not change the conclusion in E017 that the panel part number remains unknown.

**Not tested:** Property reads, a repeated or alternate-path probe, privileged access, panel-status operations or device changes.

**Next:** Do not retry this device-tree enumeration without a new, specific owner-approved probe. Continue offline compatibility analysis.

# 2026-12-03 — Entry 056: Android 12 framework HAL source screen

**Research question:** Do targeted AOSP modules or the supplied Huawei source text identify implementations for E005's remaining framework-side HAL tuples?

**Scope:** Inspected the pinned Android 12 ConfigStore 1.1 default module and `frameworks/native/services/gpuservice`. Searched the owner-supplied extracted Huawei tree for the exact GPU common, ConfigStore and Huawei AI interface tokens. No product build, full source closure, VINTF assembly, compatibility check or device query was run.

**Tools:** See [E056](../evidence/2026-12-03-android12-gsi-framework-hal-source-screen.md). AOSP heads were pinned with `git ls-remote`; source was retrieved through Gitiles. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** The standard Android 12 ConfigStore service module is explicitly installed as a vendor module and launches from `/vendor/bin/hw`; its inspected module definition does not declare a VINTF fragment. Gitiles found no `IGpuCommon` text in 11 pinned AOSP Android 12 repositories. The pinned `frameworks/native/services` listing contains `gpuservice/` and no `gpucommon/` directory; its GPU service is Binder `gpu`, not the required HIDL `IGpuCommon/gpucommon` tuple.

**Observed:** Literal searches of the supplied Huawei tree found no searchable text file containing `android.frameworks.gpucommon`, `IGpuCommon`, `ISurfaceFlingerConfigs` or `IAiEngineService`. The only `hiaiserver` hit was in an NPU driver comment about server shared state.

**Inference:** These selected source files do not resolve the remaining E005 tuples. This is a bounded source screen, not proof that no other AOSP module, generated manifest, APEX or prebuilt contributes them.

**Unknown:** The complete GSI framework manifest, remaining tuple providers, formal VINTF result and runtime compatibility.

**Not tested:** Full source closure, product build, manifest assembly, `checkvintf`, VTS/CTS or device changes.

**Collection note:** A presumed ConfigStore `Android.bp` path returned HTTP 404; the pinned directory listing showed `Android.mk` instead. The browser reader could not open the Gitiles sources, so direct pinned Gitiles retrieval was used. Neither failure contributes a source-negative finding.

**Next:** A final source-only answer requires the full selected Android 12 product closure or an assembled framework manifest. Until then, retain the unresolved tuples as unknown and do not claim a compatibility result.

# 2026-12-03 — Entry 057: Android 12 `gsi_arm64` product closure

**Research question:** Does the Android 12 GSI compliance target select the allocator module with the framework fragment matching one tuple absent from E043's base manifest?

**Target context:** AOSP identifies `gsi_arm64` for Android 12 compliance tests on devices launched with Android 12 and keeps `aosp_arm64` for app developers. The MLR-W09's original launch OS is not established here. E049 and E054 covered `aosp_arm64`; E057 traces `gsi_arm64` directly.

**Scope:** Pinned `android12-gsi` product files from `device/generic/common` and `platform/build`, the allocator service module and fragment from `platform/system/libhidl`, plus exact-symbol searches across 11 pinned Android 12 GSI repositories. No image was downloaded or built. No device command ran.

**Tools:** Gitiles, `git ls-remote`, curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** See [E057](../evidence/2026-12-03-android12-gsi-arm64-product-closure.md). `gsi_arm64.mk` inherits `generic_system.mk`; the chain continues through `handheld_system.mk` and `media_system.mk` to `base_system.mk`, which selects `android.hidl.allocator@1.0-service`. The module at the pinned Android 12 GSI `system/libhidl` commit declares a framework fragment for `IAllocator/ashmem`.

**Observed:** The mapped recursive product screen fetched 24 makefiles with zero fetch/decode errors; among the searched missing tuple tokens, only the allocator service module appeared. Eleven external/vendor/WebView inheritance paths were not fetched. Gitiles searches for `IGpuCommon` and `IAiEngineService` returned no matches across 11 pinned Android 12 GSI repositories. The ConfigStore 1.1 default module installs as a vendor service and has no module-provided framework fragment.

**Inference:** The compliance GSI product inputs select a module with the exact allocator framework fragment, making it a source-level candidate eighth tuple beyond E043's seven base-manifest entries. The remaining three E005 tuples and the assembled manifest remain unresolved.

**Collection note:** The first recursive collector mishandled a nested make variable and attempted one invalid source path. A corrected parser fetched 24 mapped files without errors; the invalid request contributes no finding.

**Unknown:** Final manifest assembly, complete module closure, formal `checkvintf` result, runtime behavior and whether the compliance target applies based on the tablet's launch OS.

**Not tested:** Product build, GSI download, manifest assembly, `checkvintf`, VTS/CTS, bootability or device changes.

**Next:** Keep the compatibility result unresolved until a complete `gsi_arm64` assembled framework manifest is available for a formal check.

# 2026-12-03 — Entry 058: Android 12 GSI CI target availability

**Research question:** Does the public Android 12 GSI CI branch status list the signed `gsi_arm64-user` compliance build with an assembled image or manifest?

**Scope:** Read-only GET requests to the branch's `last-build-id` and `status.json` endpoints. No artifact download, build, device query or CI access restriction bypass was attempted.

**Tools:** curl 8.7.1, Python 3.14.4, browser-backed page review, macOS 27.2.1. The two branch metadata requests returned HTTP 200 and exit status 0; the later grid request failed with `URLError` before an HTTP response. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** AOSP's GSI guidance identifies the signed `gsi_$arch-user` as the compliance target for Android 12 launches. It also lists `gsi_arm64-userdebug` as a separate build variant/example. AOSP's dashboard guide describes build artifact pages and says a gray, slashed target is unavailable because it is not scheduled or enabled.

**Observed:** See [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md). The branch endpoint returned last build ID `17038929`; its status JSON listed eight targets, including `aosp_arm64-userdebug` and `gsi_car_arm64-userdebug`, but neither `gsi_arm64-user` nor `gsi_arm64-userdebug`. Earlier guessed metadata/artifact paths returned 401/404; a guessed `list.json` route returned viewer HTML. Those probes add no artifact-absence finding.

**Inference:** The checked status snapshot does not list a last-known-good signed compliance GSI target. It does not rule out artifacts through another route, older builds or source builds.

**Unknown:** Whether a signed `gsi_arm64-user` image or complete assembled manifest is available through an older or separate artifact route.

**Not tested:** Artifact download, product build, manifest assembly, `checkvintf`, VTS/CTS or device changes.

**Collection note:** The documented [CI grid URL](https://ci.android.com/builds/branches/aosp-android12-gsi/grid) opened as a client-rendered page with no target data exposed by the available reader. A direct Python `urllib` GET to that clean URL failed with `URLError` before an HTTP status was returned. This adds no artifact-availability finding.

**Search note:** Browser-backed searches restricted to `ci.android.com` for `gsi_arm64-user` and `aosp-android12-gsi` returned no indexed results. The exact queries and limits are recorded in [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md); the search index does not establish artifact absence.

**Next:** Keep the final framework manifest and compatibility result unresolved until a complete manifest or built product becomes available.

# 2026-12-03 — Entry 059: Huawei unlock-code service status

**Research question:** Does recent official Huawei support content identify an authorized bootloader unlock-code service for the MLR-W09?

**Scope:** Read-only searches of Huawei's official consumer support domain and review of the returned support pages. No Huawei contact was sent. No ADB/HDC command or device state change was performed.

**Tools:** Browser-backed web search and page review, accessed 2026-12-03. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** See [E059](../evidence/2026-12-03-huawei-unlock-service-policy.md). A 2023 Huawei Service reply on the official Huawei Community says the manufacturer no longer generates unlock codes and ended the application service in 2018. The reply is general and does not name MLR-W09.

**Observed:** Searches for MLR-W09 bootloader unlock and restoration instructions found no model-specific Huawei page. The current global product support page lists MLR-W09 but does not show a model-specific restore procedure; see E038.

**Inference:** The reviewed official sources provide no owner-authorized, model-specific unlock path. The general customer-service statement does not rule out a separate authorized service exception for the MLR-W09 or its region.

**Unknown:** Model- or region-specific service exceptions and restoration support for firmware `4.3.0.118(C301E3R1P2)`.

**Not tested:** Contacting Huawei, entering fastboot or recovery, unlocking, restoration, or any device state change.

**Next:** Keep boot authorization blocked until Huawei or an authorized service provider confirms a model-specific path and verified recovery plan.

# 2026-12-03 — Entry 060: Android 12 GSI external product includes

**Research question:** What are E057's eleven optional product includes outside its three mapped AOSP trees, and do they add a searched E005 framework HAL tuple?

**Scope:** Reconstructed reachable product include lines at E057's pinned commits, inspected eight optional font/hyphenation makefiles and checked project entries in the pinned Android 12 GSI default manifest. No build, image download, VINTF assembly or device query was run.

**Tools:** `git ls-remote`, curl 8.7.1, Python 3.14.4, Gitiles `?format=TEXT`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** See [E060](../evidence/2026-12-03-android12-gsi-external-product-includes.md). Eight optional external paths are public font or hyphenation projects. Their makefiles contain package-list entries for those resources and no searched E005 token or VINTF marker. Three paths are `frameworks/webview/chromium/chromium.mk`, `vendor/google/products/cfi-vendor.mk` and `vendor/google/security/adb/vendor_key.mk`; none has a project entry at that path in the pinned default.xml. That file instead lists `external/chromium-webview` and contains no `<include>` elements.

**Collection note:** A separate repeat of the mapped closure received HTTP 429 for `platform/build/target/product/cfi-common.mk`. That request contributes no finding. E057 records an earlier successful retrieval of 24 mapped product makefiles.

**Collection note:** The pinned `platform/manifest` `default.xml` was fetched from Gitiles with HTTP 200, decoded and parsed in memory. The XML parser found no `<include>` elements, so no separate manifests are imported by that root file.

**Search note:** AOSP-domain index searches for the WebView makefile returned product call sites but no direct source for `frameworks/webview/chromium/chromium.mk`. The exact queries and search limitations are recorded in [E060](../evidence/2026-12-03-android12-gsi-external-product-includes.md); this adds no conclusion about local/vendor overlays.

**Inference:** The eight inspected public package makefiles do not supply the searched missing E005 tuples. The three paths absent from the default manifest remain unknown for any local/vendor overlay. The complete final manifest is still unavailable.

**Unknown:** Any extra local manifest or vendor tree; final framework-manifest composition; formal VINTF compatibility.

**Not tested:** Full source sync, product build, image retrieval, manifest assembly, `checkvintf`, VTS/CTS or device changes.

**Next:** Keep VINTF compatibility unresolved until a complete manifest or source-built product is available.

# 2026-12-03 — Entry 061: MLR-W09 first API level

**Research question:** Does the connected MLR-W09 report its first API level so the Android compliance GSI profile can be selected from device evidence?

**Target:** The sole ready ADB target matched `ro.product.model` containing `MLR-W09` and `ro.product.device=HWMLR`. Its serial was not retained; correlation to the E001 physical unit is unknown.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The collector checked the ready-target count and model/device properties before reading a fixed list of build properties. It did not run `adb root`, a shell with elevated privileges, or any state-changing command. The raw display ID and serial were not retained.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The first guard expected `ro.build.version.incremental` to equal E001's consumer-facing firmware string and stopped before the API query. That was an invalid equivalence assumption: the property format is `104.3.0.118C301`, not `4.3.0.118(C301E3R1P2)`, and does not by itself establish a firmware change. The corrected guard matched the model/device and returned `ro.product.first_api_level=31`, `ro.build.version.sdk=31`, `ro.build.version.release=12`, empty `ro.board.first_api_level`, and `ro.build.version.emui=EmotionUI_15.0.0`. A follow-up in-memory check found the full E001 firmware label and sub-build token in `ro.build.display.id`; only match flags and length were retained. See [E061](../evidence/2026-12-03-mlr-w09-launch-api-level.md).

**Observed (source follow-up):** Ripgrep found one property-name reference in the extracted Huawei tree, a generic getter in `external/autotest/server/hosts/cros_host.py:1571`; it found no `ro.product.first_api_level=` assignment and no `=31` setting. This does not independently confirm or contradict the live property.

**External:** AOSP CTS guidance defines `ro.product.first_api_level` as the product's first commercial-launch API level. API 31 maps to Android 12, and the AOSP compliance table selects the Android 12 `gsi_$arch` target. The separate board property describes SoC/vendor-image API history. Sources are listed in [docs/sources.md](../docs/sources.md).

**Inference:** The connected MLR-W09 reports a first API level consistent with an Android 12 commercial launch; `gsi_arm64` is therefore the appropriate AOSP compliance-profile candidate for source analysis. This does not verify the Huawei property against an independent launch record or prove GSI compatibility.

**Unknown:** Exact physical-unit correlation with E001; whether the display ID is identical to the value presented in Settings; independent launch-history confirmation; complete GSI VINTF composition and compatibility.

**Not tested:** Build, VINTF assembly, `checkvintf`, VTS/CTS, bootability or device changes.

**Next:** Use the Android 12 `gsi_arm64` product closure for further offline analysis while keeping final manifest and hardware compatibility unresolved.

# 2026-12-03 — Entry 062: Extracted Huawei source Git metadata

**Research question:** Does the extracted Huawei source tree retain Git metadata that identifies its exact source revision?

**Scope:** Read-only search for `.git` entries beneath the owner-supplied extracted tree. No source files were read or modified.

**Tools:** macOS `find`, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** A Python subprocess invoked macOS `find` with the extracted tree as its search path and `-name .git -prune -print`. It exited 0; the retained result was `git_metadata_entries=0`. See [E062](../evidence/2026-12-03-huawei-source-git-metadata.md).

**Inference:** No Git commit ID can be recovered from a `.git` entry inside this tree. This does not rule out version strings or provenance in other package files.

**Unknown:** Exact source commit, branch, portal package identity and source-to-firmware match.

**Not tested:** Other version-control metadata names, source contents, archive checksum or external provenance.

**Next:** Keep the exact source revision unknown; do not assign a guessed commit to the local tree.

# 2026-12-03 — Entry 063: VINTF device-matrix direction

**Research question:** Does E005's `type="device"` compatibility matrix constrain the framework manifest, as assumed by the E043 GSI tuple comparison?

**Scope:** Cross-checked the captured matrix type against AOSP VINTF documentation and Android 12 `libvintf` source pinned in E043. No device query, product build, manifest assembly or compatibility check was run.

**Tools:** Browser-backed AOSP documentation review, curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** E005 records `/vendor/etc/vintf/compatibility_matrix.xml` with root type `device`. AOSP documentation defines the device compatibility matrix as vendor requirements of the framework and pairs it with the framework manifest. The Android 12 `libvintf` implementation rejects same-type comparisons and calls `getFrameworkHalManifest()->checkCompatibility(*getDeviceCompatibilityMatrix())`. See [E063](../evidence/2026-12-03-vintf-device-matrix-direction.md).

**Inference:** E043 compares the GSI framework base manifest with the MLR-W09 device compatibility matrix in the correct direction. Its tuple screen is still partial and is not a compatibility verdict.

**Unknown:** Whether the complete assembled GSI framework manifest meets all 11 requirements or passes `checkvintf`.

**Not tested:** Build, manifest assembly, `checkvintf`, VTS/CTS, runtime behavior or device changes.

**Next:** Continue offline product-source closure only where a bounded source input can resolve a specific remaining tuple; keep full compatibility unknown without complete inputs.

# 2026-12-03 — Entry 064: Optional WebView product include source ref

**Research question:** Is there a public Android 12 branch ref for the optional `frameworks/webview/chromium/chromium.mk` product include outside the pinned GSI manifest?

**Scope:** Queried public Git refs for `platform/frameworks/webview`; no repository checkout or source file was downloaded.

**Tools:** Git 2.54.0 (Apple Git-157), macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** `git ls-remote https://android.googlesource.com/platform/frameworks/webview 'refs/heads/android12*'` exited 0 and returned no branch refs. See the follow-up in [E060](../evidence/2026-12-03-android12-gsi-external-product-includes.md).

**Inference:** The public repository does not expose a matching Android 12 branch ref through this query, so this check provides no branch-pinned source for the optional include.

**Unknown:** Whether the include exists at another commit or is supplied by a local manifest or vendor overlay.

**Not tested:** Other branch naming patterns, tags, arbitrary commits, local manifests, vendor overlays, source content or product build.

**Next:** Leave this optional path unresolved unless a pinned source revision or local overlay becomes available.

# 2026-12-03 — Entry 065: Android 12 app-testing GSI archive

**Research question:** Does the official Android 12 GSI release page provide the signed `gsi_arm64-user` compliance image or a separate app-testing build?

**Scope:** Fetched the official release page, checked the linked archive metadata and retrieved only the final 65,557 bytes of its ZIP directory. The full archive and image were not downloaded.

**Tools:** curl 8.7.1, Python 3.14.4 standard-library HTML/ZIP parsers, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The Android 12 release page publishes `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` and SHA-256 `6554a6c462618c770648ff210500f50e48e735bdcbec57f809d95a40559f5580`. HEAD returned HTTP 200 and 776,920,909 bytes. The bounded HTTP Range request returned 206 and the expected 65,557 bytes. Its ZIP directory contains `system.img` and `vbmeta.img` only. See [E065](../evidence/2026-12-03-android12-aosp-arm64-release-archive.md).

**External:** AOSP guidance identifies signed `gsi_arm64-user` as the Android 12 compliance target and `aosp_arm64` as an app-developer target.

**Inference:** The available `aosp_arm64-exp` archive does not establish availability of the signed compliance target. It has no separate manifest sidecar; the system image was not downloaded or inspected.

**Unknown:** Signed compliance-image availability through another route or older build; built framework manifest contents for `aosp_arm64-exp`; whether those contents match the separate `gsi_arm64` product.

**Not tested:** Full archive download, image extraction, manifest parsing, `checkvintf`, VTS/CTS or device changes.

**Next:** Keep the signed target and complete framework-manifest composition unknown unless an exact compliance artifact or a complete source-built product becomes available.

# 2026-12-03 — Entry 066: Android 12 compliance target CI routes

**Research question:** Does the branch's recorded Android 12 GSI build expose a public artifact listing or image for the exact signed `gsi_arm64-user` target?

**Scope:** Sent metadata-only HEAD requests for four named artifact routes under build `17038929`. No response bodies or image files were downloaded.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** `list.json`, `system.img`, `target_files.zip` and `manifest.xml` under `https://ci.android.com/builds/submitted/17038929/gsi_arm64-user/latest/` each returned HTTP 404 with `text/html` and exit status 0. A fresh GET confirmed `last_build_id=17038929` and the same eight status entries, with neither `gsi_arm64-user` nor `gsi_arm64-userdebug`. The first local parser expected a list at the JSON root; after checking the schema and switching to its `targets` list, the corrected parser returned eight entries. No finding relied on the initial parser output. See the exact-target and revalidation follow-ups in [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md).

**Inference:** These four routes do not expose the target's artifact listing or those named files for this build ID.

**Unknown:** Whether the signed target exists at a different artifact path or older build; final framework-manifest composition and formal VINTF compatibility.

**Not tested:** Other routes, historical build IDs, artifact downloads, VINTF assembly, `checkvintf`, VTS/CTS or device changes.

**Next:** Keep exact compliance-artifact availability unknown unless another verifiable official listing or source-built product becomes available.

# 2026-12-03 — Entry 067: Android 12 GSI branch-grid response

**Research question:** Does the public Android 12 GSI branch grid expose historical target/build data after the status and named artifact routes fail to identify the signed target?

**Scope:** Retrieved the official branch-grid page with curl and inspected its HTML and referenced client script as data. The client script was not executed; no backend API or artifact route beyond E058's named checks was called.

**Tools:** curl 8.7.1, Python 3.14.4 HTML parser, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The page returned HTTP 200, `text/html`, 4,036 bytes, title `Branch Grid`. The HTML had no `gsi_arm64-user`, `gsi_arm64-userdebug`, `17038929` or `status.json` text. Its custom page elements had no embedded text. The referenced static client script contains build-list API route names, but the API was not called. See the branch-grid follow-up in [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md).

**Inference:** The HTML response itself contains no historical target/build data and cannot resolve older artifact availability.

**Unknown:** Whether the client API returns historical target data or exposes older signed compliance artifacts.

**Not tested:** API calls, authorization behavior, other build IDs, image downloads, VINTF assembly, `checkvintf`, VTS/CTS or device changes.

**Next:** Keep the historical signed-target artifact question unresolved; no evidence supports claiming global artifact absence.

# 2026-12-03 — Entry 068: Anonymous CI build-list API request

**Research question:** Can the public Android 12 GSI branch grid's build-ID list be read anonymously through the route referenced by its client script?

**Scope:** Inspected the served client script as text and sent one credential-free POST to its same-origin build-ID list path. The request contained only the branch name. No cookies, authorization header, API key, alternate host or retry was used.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The client script calls `POST /api/buildids/list` with a serialized request whose branch field is 1. Its resolver leaves relative paths same-origin on public `ci.android.com`; only corporate hosts use a backend prefix. The credential-free request to `https://ci.android.com/api/buildids/list` returned HTTP 404 with `text/html`, 255 response bytes and curl exit status 0. See the anonymous API follow-up in [E058](../evidence/2026-12-03-android12-gsi-ci-target-availability.md).

**Inference:** This request did not retrieve build history. The 404 confirms the exact client path's response on the public host, but not that no history API or older artifact exists elsewhere.

**Unknown:** Whether the client uses a different base path or requires an authentication flow, and whether any older signed compliance build exists.

**Not tested:** Authenticated requests, embedded API credentials, alternate hosts or paths, other build IDs, artifact download, VINTF assembly or device changes.

**Next:** Do not use credentials or guess alternate API routes; keep historical compliance-artifact availability unknown until a verifiable public listing or exact artifact is found.

# 2026-12-03: Entry 069: Current host AOSP build feasibility

**Research question:** Can the current host build the missing Android 12 GSI compliance artifact from source?

**Scope:** Checked local host/storage metadata and Docker's Linux environment, then compared them with AOSP's published build requirements. No source checkout, build, Docker configuration change or service start occurred.

**Tools:** macOS 27.2.1, ARM64, 16 GiB host RAM, Docker Desktop server 29.9.3, Python 3.14.4, `df`, `sysctl`, and AOSP documentation accessed 2026-12-03. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** AOSP's [host requirements](https://source.android.com/docs/setup/start/requirements) specify a 64-bit x86 host, 400 GB free disk, 64 GB RAM and 64-bit Linux for current development.

**Observed:** Device-backed filesystems report at most 2.28 GiB free of 228.27 GiB. Docker reports Linux ARM64, 2 CPUs and 4,107,343,824 bytes of memory. The `repo` tool and a `.repo/manifest.xml` checkout marker are absent. See [E069](../evidence/2026-12-03-aosp-build-host-feasibility.md).

**Inference:** The current host does not meet the published AOSP full-build requirements. A local Android 12 GSI source build is not practical here; offline Huawei source analysis can continue.

**Collection note:** The first disk summary parser encountered a nonnumeric virtual/automount row and failed. A memory formatter also failed due to quoting and unsupported Docker template syntax. The corrected checks excluded nonnumeric rows and read the raw Docker memory field; no conclusion relies on the failed attempts.

**Not tested:** Source sync, compilation, image generation, VINTF assembly, `checkvintf`, VTS/CTS or device changes.

**Next:** Continue with offline source analysis or use a separate Linux build host if one becomes available.

# 2026-12-03: Entry 070: Live HVGR graphics selector and source match

**Research question:** Do read-only MLR-W09 graphics properties and the live kernel config match the Huawei tree's candidate GPU driver selection?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. Exactly one ready device was required. The collector queried selected graphics properties and filtered `/proc/config.gz` in memory. It searched the extracted Huawei source tree as text. No raw config was saved, and no source script or binary was executed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The guarded query returned `ro.hardware.vulkan=hvgr_v200` and `ro.opengles.version=196610`. The live kernel config enables `CONFIG_HISI_GPU=y` and `CONFIG_HVGR_V2XX=y`, with `CONFIG_HVGR_PLATFORM_NAME="p0000301"`. The candidate `merge_charlotte_defconfig` has the same selected values, and its Kbuild maps v2xx to `CHIP_VER_DIR=hvgr_v200`. See [E070](../evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md).

**Inference:** Runtime and source use matching HVGR v2xx identifiers. This supports a platform-family source match but does not identify the GPU IP, exact source revision or active userspace renderer.

**Unknown:** Exact GPU model, Vulkan feature support, and whether the source tree matches firmware `.118`.

**Not tested:** Vulkan enumeration, rendering workloads, alternative system boot, or device changes.

**Next:** Keep the GPU model and userspace behavior unknown unless a narrow read-only renderer query can expose them safely.

# 2026-12-03: Entry 071: SurfaceFlinger GPU renderer

**Research question:** What renderer and OpenGL ES version does SurfaceFlinger report on the MLR-W09, and does its driver release prefix appear in the candidate source?

**Authorization and scope:** The owner authorized read-only ADB probes. The collector guarded the target and retained only the `GLES:` line from an in-memory `dumpsys SurfaceFlinger` result. A hash-like driver suffix and the rest of the dump were not retained. The candidate Huawei source was searched as text.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** SurfaceFlinger reports `HUAWEI, Maleoon 910, OpenGL ES 3.2` with a `B265` driver prefix. The candidate kernel Kbuild sets `HVGR_RELEASE_NAME` to `B265`. The live `p0000301` platform selector matches the candidate defconfig; its Kbuild selects platform source files but does not map the value to the renderer label. An exact search for the runtime GPU selector strings in the extracted tree's `external` and `vendor` text returned no matches. See [E071](../evidence/2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md).

**Inference:** The reported renderer label and driver prefix align with the candidate source family. The source does not resolve the physical GPU IP, Vulkan feature support or an exact firmware source match.

**Not tested:** Vulkan enumeration, rendering workloads, app compatibility, alternative system boot or device changes.

**Next:** Keep physical GPU IP and Vulkan support unresolved; continue only with targeted source or read-only metadata that can answer those questions.

# 2026-12-03: Entry 072: Vendor graphics library filenames

**Research question:** Which graphics hardware-library filenames appear in the stock MLR-W09 vendor directories?

**Authorization and scope:** The owner authorized read-only ADB probes. The collector guarded the target, listed `/vendor/lib64/hw` and `/vendor/lib/hw`, and retained only graphics-related filenames. No library contents were read or executed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** Both listings exited 0 with no stderr. Each included `vulkan.hvgr_v200.so`, `gralloc.Kirin9010B.so`, `gralloc.default.so` and `hwcomposer.Kirin9010B.so`. The Vulkan library paths are regular files at 2,570,812 bytes in `/vendor/lib/hw` and 4,247,976 bytes in `/vendor/lib64/hw`. See [E072](../evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md).

**Inference:** The stock vendor package includes a Vulkan library basename matching the runtime `ro.hardware.vulkan` value. Filenames alone do not prove the library is loaded or compatible with a GSI.

**Unknown:** Library contents, symlink targets, load status, Vulkan runtime version and GSI behavior.

**Not tested:** ELF inspection, Vulkan enumeration, graphics workloads, GSI boot or device changes.

**Next:** Keep load status and runtime Vulkan behavior unknown unless another ordinary read-only query can resolve them without reading or executing the libraries.

# 2026-12-03: Entry 073: Vulkan feature declaration and global load stats

**Research question:** What Vulkan capability does Android advertise on the stock MLR-W09, and what do global GPU driver statistics report?

**Authorization and scope:** The owner authorized read-only ADB probes. The collector guarded the connected target, retained only Vulkan PackageManager features and selected global GPU statistics, and did not read or execute vendor libraries.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Git 2.54.0, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** Android advertises Vulkan hardware version 1.1.0, hardware level 1, compute and a Vulkan dEQP feature value encoding 2021-03-01. Global GPU stats report five Vulkan driver-load events and zero failures for the `system` driver entry. See [E073](../evidence/2026-12-03-mlr-w09-4.3.0.118/E073-vulkan-feature-and-load-stats.md).

**External:** Pinned Android 12 GSI `PackageManager.java` defines the dEQP feature as a date for which the device is known to pass the corresponding test suite. The same source notes Vulkan 1.1 may be implemented through software emulation. AOSP's GPU stats source defines the load counters.

**Inference:** The stock OS advertises Vulkan 1.1.0 and a dEQP level current on 2021-03-01; the declaration is not an independently reproduced test. Global counters show load events but do not identify a particular vendor library or establish GSI behavior.

**Unknown:** Counter time window, implementation path and behavior under a GSI.

**Not tested:** Vulkan enumeration, independent dEQP/CTS/VTS execution, workloads, GSI boot or device changes.

**Next:** Continue bounded offline source searches for Android graphics feature declarations; keep the physical GPU implementation and GSI behavior unresolved.

# 2026-12-03: Entry 074: Vulkan loader name and Zygote map denial

**Research question:** Does Android 12 derive a Vulkan library basename matching the stock vendor listing, and can ordinary shell confirm that it is mapped in Zygote?

**Authorization and scope:** The owner authorized read-only ADB probes. A guarded collector checked the single ready MLR-W09 target, read only Zygote process maps, and retained only exact matches for `vulkan.hvgr_v200.so`. It did not read process memory or execute a vendor library.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, Git 2.54.0, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**External:** E057's pinned `gsi_arm64` product chain reaches `base_system.mk`, which lists `libvulkan` in `PRODUCT_PACKAGES`. Pinned Android 12 GSI `driver.cpp` forms `vulkan.<ro.hardware.vulkan>.so` first, then falls back to `ro.board.platform`; `libvndksupport/linker.cpp` tries the exported `sphal` namespace and then `default`. `api.cpp` notes Zygote Vulkan preloading. See [E074](../evidence/2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md).

**Observed:** The property-derived basename matches the vendor filename already listed in E072. Ordinary-shell reads of both Zygote map files returned permission denied. A first host-side collector attempt failed while classifying the denial due to a type mismatch; the corrected retry completed and reported the same sanitized denial.

**Inference:** The inspected Android 12 GSI product selects the system Vulkan loader, whose source-level path can reach the vendor namespace and whose naming logic is consistent with the stock vendor package. The exact loaded path and GSI driver compatibility remain unconfirmed because the process maps were inaccessible and the vendor library was not inspected.

**Unknown:** Which file was mapped, whether an alternative system would load it, and the physical implementation behind the Vulkan declaration.

**Not tested:** Elevated access, alternate proc paths, library contents, Vulkan workloads, GSI boot or device changes.

**Next:** Treat exact load-path verification as inaccessible through ordinary shell; continue with independent offline compatibility questions.

# 2026-12-03: Entry 075: Vulkan feature permission metadata

**Research question:** Which Vulkan features and versions do the stock system and vendor permission XML files declare?

**Authorization and scope:** The owner authorized read-only ADB probes. The guarded collector listed Vulkan-related permission filenames and parsed only allowlisted feature names and version attributes from six exact XML files. It did not retain raw XML or unrelated directory contents.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** Vendor XML declares Vulkan compute, hardware level 1, version 1.1.0 and dEQP level dated 2021-03-01. System XML declares hardware level 0 and version 1.0.3. The PackageManager output from E073 matches the vendor values. A bounded source-text search found no corresponding feature tokens in the extracted Huawei tree. See [E075](../evidence/2026-12-03-mlr-w09-4.3.0.118/E075-vulkan-feature-permission-metadata.md).

**External:** Pinned Android 12 GSI `SystemConfig.java` reads both system and vendor permission directories and merges duplicate feature versions by maximum.

**Inference:** The AOSP merge rule explains the stock PackageManager output from the 1.0.3 system baseline and 1.1.0 vendor feature value. An Android 12 GSI using that code and retaining the vendor partition would read the vendor declaration; an actual GSI feature list remains untested.

**Unknown:** Whether HarmonyOS uses the same merge implementation; whether a booted GSI retains and reports the same feature declarations.

**Not tested:** GSI boot, Vulkan enumeration, independent dEQP/CTS/VTS execution or workloads.

**Next:** Keep these as stock-vendor declarations until Android's merge behavior and any alternative-system feature list are independently verified.

# 2026-12-03: Entry 076: Live Vulkan vendor namespace search path

**Research question:** Does the stock runtime linker configuration search the vendor hardware-library directory through the `sphal` namespace?

**Authorization and scope:** The owner authorized read-only ADB probes. The collector guarded the target and read `/linkerconfig/ld.config.txt`, retaining only the `sphal` namespace settings. The full configuration and serial were not saved.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** Both `[system]` and `[unrestricted]` namespace sections include `/vendor/${LIB}/hw` in `namespace.sphal.search.paths`. E072 lists the Vulkan HAL in both vendor hardware-library directories. See [E076](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md).

**External:** The pinned `platform/system/linkerconfig` Android 12 GSI `sphal.cc` generator uses the same `/vendor/${LIB}/hw` search path as the filtered stock linker configuration.

**Inference:** The stock linker is configured to search the directory containing the property-derived Vulkan HAL basename, and the Android 12 GSI generator uses the same search path. This is configuration evidence, not proof that the library was loaded or works under a GSI.

**Unknown:** The exact loaded library, load success and driver compatibility under a GSI.

**Not tested:** Library loading, process maps beyond the denied E074 query, library contents, workloads or device changes.

**Next:** Keep actual mapping and GSI behavior unknown until a permitted runtime on the alternative system can be observed.

# 2026-12-03: Entry 078: Android 12 GSI framework manifest inputs

**Research question:** Do the pinned `gsi_arm64` product inputs declare additional system, product or `system_ext` manifest sources beyond the base GSI manifest?

**Authorization and scope:** Read-only retrieval of pinned AOSP product makefiles and VINTF manifest-generation rules. Source was decoded in memory. No image was built or downloaded, and no ADB query or device change was made.

**Tools:** curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The GSI target selects system, product and `system_ext` manifest modules. The `system_manifest.xml` generator starts from `vintfdata/manifest.xml` and accepts an optional `DEVICE_FRAMEWORK_MANIFEST_FILE`. The product manifest generator requires non-empty `PRODUCT_MANIFEST_FILES`. The `system_ext` generator starts from an empty default manifest and accepts optional `SYSTEM_EXT_MANIFEST_FILES`. The screened GSI and inherited product makefiles do not assign these three variables. See [E078](../evidence/2026-12-03-android12-gsi-framework-manifest-inputs.md).

**Observed:** Gitiles exact-token searches found no manifest-input variables in the pinned `device/generic/common` repository or `platform/build/target`. The `platform/build/core` search found no `DEVICE_FRAMEWORK_MANIFEST_FILE` or `SYSTEM_EXT_MANIFEST_FILES`; its only `PRODUCT_MANIFEST_FILES` result is a Makefile warning recommending the variable, not an assignment.

**Inference:** The screened product and generic ARM64 board files do not identify extra partition manifest inputs. The final value of `PRODUCT_MANIFEST_FILES` remains unknown because the product manifest module is conditional and other build inputs were not fully resolved. Combined with E043 and E057, the base system manifest has seven of E005's eleven mandatory tuples, and the selected allocator module is a candidate eighth tuple. The other three absent tuples remain unresolved. Package-generated fragments and any local overlays are outside this bounded screen.

**Unknown:** The complete assembled GSI framework manifest and formal `checkvintf` result.

**Not tested:** Product build, VINTF assembly, compatibility checks, VTS/CTS, GSI boot or device changes.

**Collection notes:** The first Python `urllib` attempt returned `URLError`; direct curl retrieval succeeded. Several guessed Gitiles paths returned HTTP 404; the branch uses `Android.mk` for `vintfdata`, and corrected paths succeeded. A broad Gitiles variable search timed out. These failures add no source-negative result. No fetched source was saved in the repository.

**Next:** Revisit the formal check only when the signed compliance image or complete build inputs are available on a suitable host.

# 2026-12-03: Entry 079: Device-tree compatible listing permission denial

**Research question:** What caused E055's guarded recursive listing of live device-tree `compatible` files to fail?

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready device and verified the MLR-W09 / HWMLR model and firmware markers before repeating only E055's `find` command. It retained the result status, path count and allowlisted stderr counts. Raw errors, paths and serial were discarded.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The guard passed. `find /sys/firmware/devicetree/base -type f -name compatible` exited 1, returned zero paths and produced 21,410 `Permission denied` occurrences. No other classified error occurred. See [E079](../evidence/2026-12-03-mlr-w09-4.3.0.118/E079-devicetree-compatible-listing-denial.md).

**Inference:** Ordinary shell cannot recursively enumerate this device-tree tree. E050's root `model` and `compatible` properties remain readable, but the listing exposed no panel values and does not identify the fitted panel.

**Unknown:** Whether any individual device-tree nodes are readable through permitted access and whether their values match a source panel driver.

**Not tested:** Elevated access, alternate paths or readers, panel operation or device changes.

**Next:** Keep the panel identity unknown and continue with independent source-only work.

# 2026-12-03: Entry 080: Huawei kernel panel resolution candidate

**Research question:** Does the extracted Huawei kernel tree contain a DPU 700 panel profile with the MLR-W09's recorded 1600×2560 resolution?

**Authorization and scope:** Offline, read-only inspection of kernel source text. No source program or binary was run, and no ADB query or device change was made.

**Tools:** ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The candidate defconfig sets DPU version 700. The panel Makefile includes the HX83121 panel implementation in its non-740/741 branch. The source match table maps `dkmd,panel_hx83121` to that implementation, whose resolution is 1600×2560. Its width and height values are marked `FIXME`, and its setup uses 120 Hz with DSC enabled. See [E080](../evidence/2026-12-03-huawei-panel-resolution-candidate.md).

**Inference:** This is a resolution-matched source candidate. The live compatible value was inaccessible in E079, the exact source-to-firmware match is unknown, and the profile does not explain E017's 90 Hz display mode. It does not identify the physical panel.

**Unknown:** Whether MLR-W09 selects this profile and whether the source dimensions correspond to its 8.8-inch display.

**Not tested:** Live panel identity, panel operation, compilation, booting or device changes.

**Next:** Keep the profile as a candidate and continue with other source-only questions.

# 2026-12-03: Entry 081: Local GSI artifact filename screen

**Research question:** Is a GSI image or target-files archive already present in the research checkout or Downloads directory?

**Authorization and scope:** Read-only filename scan of those two local roots. Hidden and ignored files were included, `.git` was excluded, and only matching basenames would have been printed. No candidate files were opened; local absolute paths were not recorded.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The scan found zero names matching the selected `system.img`, `target_files*.zip`, `gsi_arm64*.img`, `gsi_arm64*.zip`, `gsi*.img` and `gsi*.zip` patterns. See [E081](../evidence/2026-12-03-local-gsi-artifact-filename-screen.md).

**Inference:** The scanned roots contain no artifact under those filenames. This does not establish availability elsewhere or under different names; E058 and E065 remain the bounded public-source checks. The signed compliance image and assembled manifest remain unknown.

**Unknown:** Whether the signed `gsi_arm64-user` image or another useful artifact exists outside the scanned roots or filename patterns.

**Not tested:** File contents, integrity, manifest extraction, `checkvintf`, downloads, builds or device changes.

**Next:** Revisit manifest inspection only when a relevant artifact or complete build input is available.

# 2026-12-03: Entry 082: Huawei panel refresh-mode source screen

**Research question:** Does the resolution-matched HX83121 profile explain the tablet's reported 90 Hz display mode?

**Authorization and scope:** Offline, read-only inspection of three panel source files and the panel Makefile. No source program or binary was run, no device data was read and no device change was made.

**Tools:** ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** HX83121 assigns a base rate of 120 Hz with DSC enabled or 60 Hz otherwise, without an explicit 90 Hz declaration in the inspected file. NT37800A has a 1344×2772 profile with a 90 Hz base-rate branch. VXN 6P69 has a 1216×2688 profile and declares a 120/90/72/60/30 Hz sequence. See [E082](../evidence/2026-12-03-huawei-panel-refresh-mode-screen.md).

**Inference:** The source profiles with 90 Hz declarations have resolutions different from E017's 1600×2560 mode. They do not identify the physical panel or explain HX83121's reported 90 Hz mode.

**Unknown:** Whether HX83121 supports 90 Hz through code outside its inspected panel file, whether this source matches the running firmware and which profile MLR-W09 selects.

**Not tested:** Live panel selection, panel operation, compilation, booting or device changes.

**Next:** Keep HX83121 as a resolution-matched source candidate and its 90 Hz behavior unresolved.

# 2026-12-03: Entry 083: Power-supply endpoint inventory

**Research question:** Which power-supply class names are visible to ordinary shell, and do source matches identify the running battery and charger hardware?

**Authorization and scope:** Owner-authorized, read-only ADB. The host confirmed one ready target and checked MLR-W09, HWMLR and the exact firmware before listing `/sys/class/power_supply` and reading only allowlisted metadata. It also ran fixed-string source searches in the owner-supplied Huawei tree. The serial, raw `uevent` output and raw paths were not retained. No device state changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The guarded listing showed `Battery`, `Mains`, `USB`, `Wireless`, `battery_gauge`, `charger_detection` and `hisi_bk_battery`. Every entry's `uevent` read returned permission denied. Source definitions register `battery_gauge` as type `UNKNOWN` and `hisi_bk_battery` as type `UPS`; these names do not prove the extracted source matches the running firmware. See [E083](../evidence/2026-12-03-mlr-w09-4.3.0.118/E083-power-supply-endpoint-inventory.md).

**Inference:** Power-supply endpoint names are visible, but denied properties and unclassified driver links leave runtime bindings, physical battery/charger parts and charging behavior unknown.

**Unknown:** Exact source-to-firmware correspondence, runtime driver names, gauge and charger ICs, wired/wireless charging operation and suspend behavior.

**Not tested:** Battery telemetry, charging, charge rates, thermal response, suspend/resume, alternate access methods or device changes.

**Collection notes:** A broad source search with common terms produced too many unrelated matches; exact endpoint searches narrowed it. ADB reported six driver-link failures as unclassified and one present target without a safe basename; no driver identity was inferred. No elevated or alternate file read was attempted.

**Next:** Keep the power-supply driver and hardware identities unknown. Do not retry the denied `uevent` reads with elevated access.

# 2026-12-03: Entry 084: Power kernel-config match

**Research question:** Do the power-related options in the candidate Charlotte defconfig match the running MLR-W09 kernel configuration?

**Authorization and scope:** Owner-authorized, read-only ADB. The host verified one ready target and checked model, device and firmware before reading `/proc/config.gz`. A host-side Python collector decompressed the config in memory and retained only power-related symbols, then compared them with `merge_charlotte_defconfig`. No full config or serial was saved; no device state changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** All 118 screened symbols matched exactly. The live and candidate configs enable RT9426, CW2217 and BQ40Z50 fuel-gauge options; BQ2560X and RT9471 charger options; and SCHARGER V300, V600 and V700. See [E084](../evidence/2026-12-03-mlr-w09-4.3.0.118/E084-power-kernel-config-match.md).

**Inference:** The selected power configuration aligns with the candidate source tree. Multiple driver families are enabled, and E083's denied power-supply metadata leaves runtime binding and physical IC identity unresolved. This does not prove the source tree is the exact firmware revision.

**Unknown:** Which power drivers bind to the connected hardware, exact battery/charger components, source revision and charging behavior under another OS.

**Not tested:** Hardware identification, driver binding, charging, thermal response, suspend/resume, compilation, booting or device changes.

**Next:** Keep the listed gauge and charger implementations as source-supported candidates, not physical-part identifications.

# 2026-12-03: Entry 085: Huawei source archive provenance

**Research question:** Can the owner-supplied MLR-W09 source tree be tied to the official Huawei Open Source package, and does that package include stock boot, verified-boot or device-tree images?

**Scope:** Retrieved the archive linked from Huawei's public MLR-W09 HarmonyOS 4.3.0 portal row, inventoried tar metadata and compared streamed regular-file contents to the existing extraction. No archive member was extracted or executed; the supplied tree was not modified. The archive remains outside the repository.

**Tools:** Python 3.14.4 standard library, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** The official archive is 612,454,394 bytes with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. It contains 154,251 regular files and 14,895 directories below its root. Comparison found 154,132 byte-identical local files, 58 size mismatches, one same-size hash mismatch and 60 type mismatches. There are 61 case-fold collision groups, including two file/directory conflicts; the existing extraction cannot preserve all archive entries. See [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Inference:** The downloaded package strengthens provenance for offline source inspection but does not establish exact correspondence to the owner's earlier extraction or firmware `.118`. It is source, not a stock firmware image bundle. Its normal filename inventory contains no `boot.img`, `vbmeta.img`, `UPDATE.APP`, `update_full*.zip`/`.app`, `.dtb` or `.dtbo` entries.

**Unknown:** Which source entries were lost during the existing case-colliding extraction, whether the source corresponds to firmware `4.3.0.118(C301E3R1P2)`, and whether an official stock firmware package can be obtained for this model/build.

**Not tested:** Firmware unpacking, kernel config extraction from a stock boot image, AVB image inspection, DTB decompilation or device changes.

**Next:** Preserve the current source tree. Continue with ordinary read-only metadata queries and public, pinned Android 12 GSI source research; do not treat archive evidence as hardware validation.

# 2026-12-03: Entry 086: Slot property and command-line screen

**Research question:** Do ordinary boot properties or `/proc/cmdline` disclose the MLR-W09 slot suffix or A/B update layout?

**Authorization and scope:** Owner-authorized read-only ADB. The host verified exactly one ready target and the expected MLR-W09 build before querying three boot properties and `/proc/cmdline`. After the command-line read was denied, collection stopped. No fstab/input paths, elevated channels, alternate access paths, bugreport or state changes were attempted.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

**Observed:** `ro.boot.slot_suffix` and `ro.build.ab_update` returned empty values; `ro.boot.dynamic_partitions=true`. Ordinary `cat /proc/cmdline` exited 1 with a permission-denied error. Raw serial, command-line output and error text were discarded. See [E086](../evidence/2026-12-03-mlr-w09-4.3.0.118/E086-slot-property-cmdline-screen.md).

**Inference:** Dynamic partitions are corroborated; the slot layout remains unresolved.

**Unknown:** Slot suffix, A/B update status, fstab slot flags and input-device names.

**Not tested:** Fstab/input reads, bugreport, elevated access, alternate paths or device changes.

**Next:** Keep the slot layout unknown. Continue with offline Android 12 GSI and source package research.

# 2026-12-03: Entry 087: PHH Android 12 Huawei workaround screen

**Research question:** Do public PHH/TrebleDroid Android 12 sources document Huawei VINTF, Kirin graphics, gralloc or hardware-composer support that applies to MLR-W09?

**Scope:** Read pinned public GitHub source files and repository trees for TrebleDroid's Android 12 device tree, PHH manifests, framework base, app settings and patch collection. No code was built or executed; no device access occurred.

**Tools:** Connected GitHub fetch tool. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** TrebleDroid's `base.mk` includes Huawei fingerprint/touch Java interfaces, NFC configuration, charger support and a fingerprint key layout. Its framework manifest declares hostapd and generic fingerprint HALs. The `interfaces.xml` Huawei entries are Java library allowlists, not VINTF declarations. The `vndk-detect` script checks older Kirin IDs (`kirin970`, `hi3660`, `hi6250`, `hi3670`) and a general Huawei/Honor vendor fingerprint; it has no explicit Kirin 9010/9010B match. See [E087](../evidence/2026-12-03-phh-android12-huawei-workaround-screen.md).

**Observed:** The PHH Android 12 manifest selects `device/phh/treble` and vendor overlay projects, not a `frameworks/base` or `frameworks/native` fork. The reviewed PHH `platform_frameworks_base` tree has generic VINTF/GPU service paths and no Huawei-, Kirin-, HWC- or gralloc-named paths. PHH's “Disable HW overlays” app preference invokes SurfaceFlinger transaction 1008. It changes overlay handling and does not replace the vendor composer or gralloc.

**Observed:** The PHH patch tree includes a SurfaceFlinger damage-region patch dated 2018-01-05 for Huawei compositors. Its chip checks name `hi3660`, `hi6250`, `hi3670` and `kirin970`. The patch tree also contains older Kirin 960 network-filter and EMUI 8 Wi-Fi Display patches. The inspected Android 12 manifest does not reference these patch files.

**Inference:** Reviewed PHH/TrebleDroid sources show workarounds for older Huawei devices, but they do not establish MLR-W09 or Kirin 9010B/Maleoon 910 graphics support. The historical HWC patch handles damage-region semantics, not GPU driver, gralloc, or VINTF compatibility.

**Unknown:** Whether another PHH manifest or downstream patch set adds Huawei-specific support; the final framework manifest and `checkvintf` result; and whether the tablet's vendor graphics components run with an Android 12 GSI.

**Not tested:** Build, patch application, GSI boot, graphics workloads, VINTF checking or device changes.

**Next:** Keep MatePad Mini GSI graphics support and VINTF compatibility unknown. Revisit `checkvintf` if a relevant prebuilt and complete manifest inputs become available.

# 2026-12-03: Entry 088: Power-supply type attribute permission

**Research question:** Can ordinary shell read one power-supply attribute when E083's `uevent` files were denied?

**Authorization and scope:** Owner-authorized read-only ADB. The host verified exactly one target and the expected model, device and build, then attempted one allowlisted attribute. Collection stopped after permission was denied; no alternate path or elevation was tried.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** `/sys/class/power_supply/Battery/type` returned permission denied with exit 1. No value or raw stderr was retained. See [E088](../evidence/2026-12-03-mlr-w09-4.3.0.118/E088-power-supply-type-permission.md).

**Inference:** The single-value read did not expose metadata on this build. Battery, gauge and charger hardware remain unidentified.

**Unknown:** Whether any other power-supply attribute is readable; exact power drivers and fitted components.

**Not tested:** Other attributes, elevated access, charging or device changes.

**Next:** Keep power-supply attributes unknown and do not retry the denied path with elevated access.

# 2026-12-03: Entry 089: Read-only bugreport metadata screen

**Research question:** Does the built-in bugreport contain additional useful hardware or VINTF metadata?

**Authorization and scope:** Owner-requested, read-only `adb bugreport`. The host confirmed one ready target and exact model, device and firmware before collection. It saved the ZIP outside Git, then streamed text members through an allowlisted filter. No raw report lines, member names or user data were emitted or saved in the repository; no device setting changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** The report completed with exit 0. Its private ZIP is 8,762,708 bytes with SHA-256 `15e21fe526fded48b6a8212e3429a4c0048ef60158dbe2c82037702346ae8e3c`. It contains 10,854 entries, including 163 text/log members. The filtered report has input, display, Wi-Fi, connectivity, camera, audio, battery and power service sections, a SurfaceFlinger section and two kernel-log sections. It contains `Maleoon 910`, `hvgr_v200`, `hiaiserver` and `IAiEngineService` strings; `gpucommon` was not found. See [E089](../evidence/2026-12-03-mlr-w09-4.3.0.118/E089-readonly-bugreport-screen.md).

**Inference:** GPU and AI service strings repeat known markers from E014/E071. The `IAiEngineService` context did not establish a VINTF declaration or registered service. No physical panel, touch, radio, audio, battery or charger part was identified.

**Unknown:** Whether the report contains additional useful part metadata; actual driver binding and GSI compatibility.

**Not tested:** Full raw report review, report sharing, device toggles, VINTF validation, GSI boot or device changes.

**Next:** Keep hardware binding and GSI compatibility unresolved. Do not publish the raw report.

# 2026-12-03: Entry 094: Guarded read-only collector capture

**Research question:** Can a cross-platform collector produce a sanitized, reproducible snapshot from the owner's MLR-W09 without saving raw command output?

**Scope:** Added a Python standard-library collector and Bash/PowerShell launchers. The collector refuses multiple or non-ready targets, checks the expected model/device/build before reading, uses allowlisted properties, display and kernel input summaries, and ten fixed VINTF paths, and writes Markdown/JSON only outside the repository. It stops on access denial. Five synthetic parser tests use standard `unittest` fixtures.

**Observed:** The first complete Bash run on the owner-authorized MLR-W09 returned exit 0. It parsed display modes at 60.000004, 90.0 and 120.00001 Hz; seven input-node names; and five top-level VINTF XML files. Five other fixed paths returned `not_present`. A pattern screen found no MAC, email, serial property, account/user ID assignment or home path in either sanitized artifact. See [E094](../evidence/2026-12-03-mlr-w09-4.3.0.118/E094-readonly-collector-capture.md).

**Collection notes:** Early private candidate runs exposed parser issues with virtual input names, duplicate mode IDs and non-present VINTF paths. The collector switched to `getevent -lp`, deduplicated modes by resolution/rate and records non-present responses. No raw command output or serial was retained in the repository. The PowerShell launcher could not be executed because `pwsh` is not installed on the host.

**Inference:** The allowlisted collector produced a useful sanitized snapshot for the target build. Its fixed VINTF path set is not E018's full file set and does not provide a formal compatibility result.

**Unknown:** Behavior on other models/firmware; physical panel and touch parts; formal Android 12 GSI compatibility.

**Not tested:** Power-supply attributes, raw report sharing, PowerShell execution, another device, GSI boot or device changes.

**Next:** Review the generated private artifacts before sharing. Keep hardware identity and GSI compatibility claims bounded to existing evidence.

# 2026-12-03: Entry 095: Huawei sibling-device source screen

**Research question:** Which Huawei sibling devices provide directly relevant source or SoC evidence for the MLR-W09, and what hardware overlap is established?

**Scope:** Queried Huawei's official open-source listing for MLR-AL00, XYAO and Pura 70 Pro, reviewed official Huawei model/support pages and product specifications, and searched exact model/SoC identifiers in selected source-like files in the supplied Huawei tree. Downloaded the Huawei-hosted grouped Pura 70 source archive and compared its Linux subtree with E085's MLR-W09 archive by normalized relative path and SHA-256; neither archive was extracted or executed. No device was queried.

**Tools:** curl 8.7.1, Python 3.14.4 standard library, browser-backed search, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** Huawei lists MLR-AL00/AL10 source packages for HarmonyOS 5.1.0 and later and identifies XYAO-W00 as MatePad Pro 11-inch 2024, with one HarmonyOS 6.0.0 source row. A grouped HarmonyOS 6.0 source archive includes the Pura 70 Pro model HBN-AL00. Its Linux subtree shares 9,201 exact relative-path/content hashes with the MLR-W09 source archive, including 1,334 shared `platform_source` files and 51 common HVGR-named files. The Pura package reports Linux 5.10.97; the MLR package reports 5.10.43. Official product pages name Kirin 9010 for Pura 70 Pro, Kirin 9000S1 for Pura 70, and Kirin T92 for MatePad Pro 13.2. The exact-token source-tree search returned no matches for the screened sibling model and SoC strings. See [E095](../evidence/2026-12-03-huawei-sibling-device-source-screen.md).

**Inference:** The Pura/MLR file overlap supports shared kernel software lineage despite differing patch levels and defconfigs. MLR-AL00/AL10 remain the closest named product-family leads but have later source packages. None of these findings establishes shared fitted components, GPU implementation or compatibility with the target's observed Kirin 9010B.

**Unknown:** XYAO-W00's processor, MLR variant hardware overlap, Pura 70 Pro's GPU relationship to Maleoon/HVGR and any reusable Android 12 vendor binaries.

**Not tested:** Building the Pura 70 source, sibling firmware comparison, board-level comparison, or using sibling firmware on a device.

**Next:** Treat the source overlap as platform-lineage evidence only. Continue firmware-image analysis if a verified stock package becomes available; continue formal GSI checking if the exact Android 12 GSI manifest and checker inputs become available.

# 2026-12-03: Entry 096: Android 12 app-testing image manifest screen

**Research question:** What does the available official Android 12 `aosp_arm64-exp` system image declare against the MLR-W09 vendor compatibility matrix?

**Scope:** Downloaded and checksum-verified Google's published Android 12 app-testing archive, streamed its `system.img` to private temporary storage, and read its VINTF XML using `debugfs` in read-only mode. Compared parsed declarations to E005's 11 required tuples. No device query ran and no image binary was executed. The archive is not the signed `gsi_arm64-user` compliance target.

**Tools:** curl 8.7.1, Python 3.14.4 standard library, `shasum`, `file`, e2fsprogs `debugfs` 1.47.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** The 776,920,909-byte archive SHA-256 matches the official release-page value. Its ZIP contains `system.img` and `vbmeta.img`. The image's eight VINTF XML files provide 8/11 E005 package/version/interface tuples. `IGpuCommon`, `ISurfaceFlingerConfigs` and Huawei `IAiEngineService` are absent; the allocator service is present in a framework manifest fragment, and manager 1.2 satisfies the matrix's manager 1.0 requirement under the E063 semantics. See [E096](../evidence/2026-12-03-android12-aosp-arm64-exp-manifest-screen.md).

**Inference:** The built app-testing image confirms the source-level 8/11 screen for that product artifact. It does not establish the signed GSI compliance manifest or compatibility on MLR-W09.

**Unknown:** Exact compliance-GSI availability and manifest, formal `checkvintf` result, and runtime behavior.

**Not tested:** `checkvintf`, VTS/CTS, GSI boot, HAL startup or device changes.

**Next:** Keep formal compatibility unresolved until the exact compliance manifest and a host `checkvintf` are available.

# 2026-12-03: Entry 097: Vendor configuration pull denial

**Research question:** Can ordinary ADB pull the suggested MLR-W09 vendor configuration directory for offline string and library inspection?

**Authorization and scope:** Owner-authorized, read-only ADB. The host verified exactly one ready target and the expected MLR-W09 model, device and firmware before one `adb pull /vendor/etc`. The sequence stopped after permission was denied. No elevated shell, alternate path or device change was used.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

**Observed:** The target guard matched. `adb pull /vendor/etc` exited 1 with permission denied. Raw output and any partial transfer remain outside the repository. No later directory query ran. See [E097](../evidence/2026-12-03-mlr-w09-4.3.0.118/E097-vendor-etc-pull-denial.md).

**Inference:** The attempted read-only transfer provided no files for offline component-string analysis. This does not identify whether any individual file or other directory is readable.

**Unknown:** Whether vendor/ODM config or HAL binaries expose additional camera, audio, Wi-Fi or peripheral identifiers.

**Not tested:** `/odm/etc`, `/vendor/lib64/hw`, `/vendor/firmware`, elevated access, alternate paths, binary scans or device changes.

**Next:** Treat the denial as the current access result. Continue offline analysis with available public source archives and keep fitted component identities unknown.

# 2026-12-03: Entry 098: Huawei stock firmware distribution screen

**Goal ID:** G002, with a recovery-path implication for G003.

**Research question:** Does Huawei's public distribution documentation expose a complete stock firmware package for MLR-W09 on `4.3.0.118(C301E3R1P2)`, or identify a model-specific restore target?

**Previous evidence:** E019 records Huawei's MLR-W09 HarmonyOS 4.3.0 source-package listing. E085 verifies that archive as a source package and finds no stock boot, vbmeta, UPDATE.APP, update ZIP, or standalone DTB/DTBO filenames. E038 reviews generic restoration guidance without confirming MLR-W09 support.

**Methodology:** Reviewed Huawei's global MatePad Mini support page, tablet update guide, system restoration guide, and HiSuite page through browser-backed search and page open on 2026-12-03. Search queries targeted MLR-W09, firmware `.118`, firmware download, eRecovery, and HiSuite. No device was queried and no package was downloaded. The browser tool did not expose a version. Codex GPT-6-luna (max) conducted the research; a second GPT-6-luna (max) agent independently recommended this goal and reviewed the report for unsupported claims, finding none. No human review was recorded.

**External:** Huawei's public tablet guide sends users to the device's Software update screen for available packages. The generic system restoration guide says some devices do not support HiSuite restoration, the restore version cannot be selected, and eRecovery downloads the latest package information. The global MLR-W09 support page lists the product but exposes no firmware version or package metadata. The HiSuite page describes Windows system recovery and update/rollback. It limits the Mac functions to media/file management and backup/restore. None of these pages identifies MLR-W09 support or a restore target for `.118`. See [E098](../evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md).

**Observed:** The reviewed official pages and exact-model searches exposed no complete firmware archive, published checksum, or package-to-region mapping for `4.3.0.118(C301E3R1P2)`. E019/E085 concern source code, not a firmware bundle.

**Inference:** A public model-specific acquisition and authentication path has not been established. Generic update and restoration descriptions do not prove MLR-W09 eligibility or identify which build Huawei would restore.

**Unknown:** Whether Huawei updater or service tooling can provide a complete package for the exact variant, how the variant maps to Huawei's distribution regions, and which version a supported restore would install.

**Not tested:** Device update checks, HiSuite detection, recovery entry, package download, firmware authentication, rollback, or device state changes.

**Impact:** G002 remains blocked at package acquisition. G003 remains unverified because no model-specific restore path or version is documented in the reviewed sources. This screen does not establish that no package exists.

**Next action:** Continue public, read-only searches for Huawei-published MLR-W09 package metadata, integrity hashes, and restore-version information. If no exact-model material appears, keep G002 blocked. Do not start an updater or restoration workflow on the tablet.

**Owner direction:** Do not contact Huawei or authorized service providers, and do not recommend doing so. Keep future G002 work to public sources.

**Status:** Blocked pending publicly available exact-model firmware and integrity metadata.

# 2026-12-03: Entry 100: Android 12 app-testing VINTF result

**Goal:** G004, formal Android 12 VINTF analysis.

**Method:** Retrieved the public checkvintf artifact for aosp_arm64-userdebug build 17038929 to private temporary storage, verified its SHA-256 and ELF dependencies, then ran it only in a network-disabled, read-only linux/amd64 Docker container. Combined 13 VINTF XML files from Google's official aosp_arm64-exp system image with 12 vendor/ODM XML files from a guarded MLR-W09 read-only capture. Confirmed /product/etc/vintf was absent and mapped that path to an empty directory. The signed compliance target is still absent from the checked public status snapshot.

**Observed:** checkvintf exited 0 and printed COMPATIBLE for the app-testing image and captured MLR-W09 vendor/ODM metadata. No kernel argument was supplied, so kernel compatibility was skipped. No VTS/CTS, boot, service-start or hardware checks ran.

**Correction:** Re-reading the raw private device compatibility matrix showed that optional is an XML attribute. The earlier E005 parser incorrectly read it as a child and therefore reported all 11 entries as mandatory. The correct matrix has eight mandatory and three optional entries. The app-testing framework manifest declares all eight mandatory entries and omits the three optional ones; this explains both the manual E096 comparison and the formal pass. E005 and E096 were corrected with the parser issue recorded.

**Failure and fix:** The first checker invocation using --rootdir failed because this build constructs its directory map before adding the rootdir mapping. A mapping with prefix / also did not resolve absolute paths. Pinned check_vintf.cpp and HostFileSystem.cpp explain the behavior; explicit per-partition mappings succeeded.

**Limitations:** This is a formal VINTF result for the aosp_arm64-exp app-testing system image, not the signed gsi_arm64-user compliance target. The exact source revision of the checker and public availability of the signed target remain unknown. The result does not establish runtime behavior or ROM functionality.

**Sources:** [E099](../evidence/2026-12-03-android12-checkvintf-ci-artifact.md), [E100](../evidence/2026-12-03-android12-checkvintf-offline-result.md), [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), [E096](../evidence/2026-12-03-android12-aosp-arm64-exp-manifest-screen.md). Primary researcher: Codex GPT-6-luna (max). A second GPT-6-luna (max) agent independently confirmed the public artifact routes; no human review was recorded.

**Next:** Preserve the app-testing result as a VINTF metadata check only. Keep signed compliance-GSI availability unresolved and continue broader runtime dependency work under G005.

# 2026-12-03: Entry 099: Android 12 CI checkvintf artifact

**Goal:** G004, formal Android 12 VINTF analysis.

**Research question:** Does public Android 12 CI expose a host `checkvintf` artifact even though the GSI status snapshot omits the signed compliance target?

**Scope:** Read the public Android 12 GSI status JSON, send HTTP HEAD requests to the standalone `checkvintf` and `otatools.zip` artifacts for the listed `aosp_arm64-userdebug` build, and inspect Android 12 source definitions. No artifact was downloaded or executed. No device was queried.

**Tools:** curl 8.7.1, Python 3.14.4 standard library, browser-backed source review, macOS 27.2.1. Primary researcher: Codex agent (GPT-6-luna, max). A second GPT-6-luna (max) agent independently checked the public CI artifact routes. No human review was recorded.

**Observed:** The public status JSON lists both `aosp_arm64-userdebug` and `aosp_cf_arm64_phone-userdebug` with last-known-good build `17038929`. Unauthenticated HEAD requests to the first target's standalone `checkvintf` and `otatools.zip` routes, and to the second target's `otatools.zip` route, returned HTTP 200. The standalone checker response was `application/octet-stream`, 19,198,792 bytes. The two ZIP responses were `application/zip`, 381,032,383 and 381,032,368 bytes. See [E099](../evidence/2026-12-03-android12-checkvintf-ci-artifact.md).

**External:** Android 12.0.0_r34 and pinned `android12-gsi` source define `checkvintf` as a host binary and include it in the `otatools.zip` package. Pinned Android 12 Cuttlefish source accepts an `otatools_build` and fetches the same artifact name through Android Build API.

**Inference:** Public CI exposes a standalone artifact named `checkvintf` and two `otatools.zip` routes for Android 12 userdebug targets. This does not establish that the artifact bytes match the source definitions, that the binary runs on this Mac ARM64 host, or that a signed GSI compliance build is available.

**Unknown:** Binary architecture, runtime dependencies, checksum, exact source revision, sufficiency of available VINTF inputs, and the signed GSI manifest's public availability.

**Not tested:** Artifact download or execution, formal `checkvintf`, VTS/CTS, GSI boot or device changes.

**Next:** Retrieve only the standalone checker to private temporary storage, verify its file type and SHA-256, and inspect host requirements without running it. Continue checking public sources for the signed compliance-GSI artifact and assembled manifest.

# 2026-12-03: Entry 101: Huawei framework dependency assessment

**Goal:** G005, Huawei framework dependencies.

**Method:** Audited the existing VINTF inventory, runtime `lshal`/XML observations, source-tree searches, graphics metadata and pinned PHH/TrebleDroid screens. Parsed E001's sanitized main vendor manifest TSV to count `vendor.huawei.*` declarations. A second GPT-6-luna (max) agent independently reviewed the evidence. No new tablet query or device action was performed.

**Observed:** E001's main vendor manifest inventory has 115 declaration rows, including 86 `vendor.huawei.*` rows across 85 unique package names and 108 qualified interface/instance names. E014/E018 identify declared Huawei services, including AI `hiaiserver`, but do not identify framework callers. E100's `COMPATIBLE` result is for the separate `aosp_arm64-exp` app-testing image; the signed compliance GSI and the stock HarmonyOS framework were not checked by that result.

**Assessment:** Eight E005 entries are mandatory for the captured VINTF contract and three are optional for VINTF matching. The app-testing image satisfies the mandatory entries and passes `checkvintf`. The three optional entries' associated feature criticality is unresolved. Boot, startup and feature criticality of the Huawei-specific service declarations are also unresolved because no complete framework caller graph or service dependency map is available. E087 finds older PHH/TrebleDroid Huawei workarounds but no Kirin 9010B/Maleoon 910 support in the screened sources.

**Limitations:** The sanitized inventory covers only the main vendor manifest and does not prove that services run. The owner-supplied source extraction is incomplete and not tied exactly to firmware `.118`. No stock framework caller source, complete init/service map, or candidate GSI runtime result was available. No Huawei contact or device state change occurred.

**Sources:** [E101](../evidence/2026-12-03-huawei-framework-dependency-assessment.md), [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md), [E014](../evidence/2026-12-02-mlr-w09-4.3.0.118/E014-runtime-vintf-hidl-list.md), [E018](../evidence/2026-12-02-mlr-w09-4.3.0.118/E018-runtime-vintf-xml.md), [E087](../evidence/2026-12-03-phh-android12-huawei-workaround-screen.md), and [E100](../evidence/2026-12-03-android12-checkvintf-offline-result.md).

**Next:** Compare candidate system architectures under G006, keeping boot authorization and runtime behavior explicitly unresolved.

# 2026-12-03: Entry 102: Minimum viable GSI architecture

**Goal:** G006, minimum viable GSI architecture.

**Research question:** Which system image is the strongest Android 12 reference for future study while preserving the original Huawei kernel, vendor and ODM stack?

**Method:** Compared AOSP GSI guidance and shared-system-image architecture with the official Android 12 app-testing VINTF result, pinned PHH/TrebleDroid source screens, LineageOS documentation and Andy Yan's public GSI listing. No image was downloaded, no source was built, and no tablet query or state change ran. A second GPT-6-luna (max) agent independently reviewed the comparison; no human review was recorded.

**Observed:** The device reports Android 12/API 31, VNDK 31 and ARM64. E100's official `aosp_arm64-exp` app-testing image returned `COMPATIBLE` against captured vendor/ODM metadata. AOSP's Android 12 compliance GSI target is a distinct signed `gsi_arm64-user` image, which was not available through the checked routes. The screened community PHH sources contain older Huawei adaptations without evidence for Kirin 9010B/Maleoon 910. A public LineageOS 19.1/Android 12L artifact is explicitly marked `UNOFFICIAL` and has no MLR-W09 result.

**Assessment:** Use Android 12 AOSP with the original Huawei kernel, vendor/ODM components and standard HAL providers as the main offline reference. Treat PHH/TrebleDroid as a source of possible targeted changes after a concrete failure is identified. Keep LineageOS 19.1 as a separate, unvalidated framework candidate and defer newer Android versions until the Android 12 baseline is understood. See [E102](../evidence/2026-12-03-minimum-viable-gsi-architecture.md).

**Limitations:** The app-testing VINTF result does not establish signed compliance-GSI compatibility, boot, runtime service startup, graphics behavior or hardware acceleration. No boot authorization or verified model-specific recovery path is established. No compatibility shim is supported by current evidence.

**Next:** Map the Maleoon 910/HVGR graphics stack from available source and safe runtime metadata under G007. Keep any boot experiment off the owner's tablet while authorization and recovery remain unresolved.

# 2026-12-03: Entry 103: Maleoon 910 and HVGR graphics stack

**Goal:** G007, graphics-stack compatibility.

**Research question:** Does the available evidence make reuse of the stock Huawei graphics implementation under Android 12 technically plausible, and which checks are still missing?

**Method:** Re-read E070-E076 and E087, inspected the supplied kernel Kbuild and defconfig as text, checked the source tree and research checkout for available `.so` files, and reviewed AOSP graphics/VNDK sources plus the Khronos conformance list. A guarded ADB query checked only `/vendor/lib64/egl` and `/vendor/lib/egl` after verifying the exact model/device/build properties. It discarded the serial and unfiltered output. A second GPT-6-luna (max) agent independently audited the source and evidence. No human review was recorded.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, Git 2.54.0, curl 8.7.1, macOS 27.2.1.

**Observed:** The candidate source Kbuild maps `CONFIG_HVGR_V2XX` to the `hvgr_v200` directory and builds the `hvgr_kmd_v2xx` composite object. It sets B265 as the driver version string returned to userspace by ioctl. E070/E071 record the matching live HVGR v2xx/`hvgr_v200` markers and Maleoon 910/OpenGL ES 3.2/B265 renderer string. The platform selector `p0000301` selects SMC/FFA and platform support sources but has no screened mapping to a named GPU IP. The new read-only EGL-directory query found `libGLES_v200.so` in both 32-bit and 64-bit vendor EGL directories. E072 lists `vulkan.hvgr_v200.so`, `gralloc.Kirin9010B.so`, `gralloc.default.so` and `hwcomposer.Kirin9010B.so` under vendor hardware-library directories. The supplied tree has no `.so` files under `vendor`, and the research checkout contains no `.so` or `.elf` file for matching graphics ELF analysis.

**External:** Android 12 VNDK documentation identifies EGL/GLES and Vulkan vendor drivers as SP-HALs, restricts their dependencies to LL-NDK/VNDK-SP, and provides the `sphal` linker namespace. Pinned Android 12 sources show compatible GLES/Vulkan naming and vendor search paths. Khronos lists a Maleoon 910 Vulkan 1.3 configuration on Kirin 9000S/HarmonyOS 4.0, which is separate from the target device. The unauthenticated Mesa blob-search API returned HTTP 401 for three exact terms; this is a search limit, not proof of absent support.

**Assessment:** Stock graphics reuse is plausible at the Android 12 architecture level because the VNDK baseline, standard graphics interfaces, library naming and AOSP search paths align. Hardware acceleration remains unknown. No ELF dependency graph, successful driver load, composer/allocator runtime behavior or graphics workload was tested. Huawei `IHwcInterface` callers remain unresolved.

**Sources:** [E103](../evidence/2026-12-03-maleoon-hvgr-graphics-stack-assessment.md), [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/README.md), [E070](../evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md), [E071](../evidence/2026-12-03-mlr-w09-4.3.0.118/E071-surfaceflinger-gpu-renderer.md), [E072](../evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md), [E074](../evidence/2026-12-03-mlr-w09-4.3.0.118/E074-vulkan-loader-name-and-map-access.md), [E076](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md), and [E087](../evidence/2026-12-03-phh-android12-huawei-workaround-screen.md).

**Next:** Continue with G008's offline source-integrity and reproducible kernel-build feasibility work. Do not claim bootability or change the tablet's state.

# 2026-12-03: Entry 104: Kernel build feasibility

**Goal:** G008, compile a candidate kernel artifact without deploying it.

**Method:** Streamed the checksum-verified MLR-W09 source archive to inspect README, Makefile and build-config text; reviewed E003/E037/E039/E041/E062/E069/E085 and official AOSP prebuilt metadata. A separate GPT-6-luna (max) agent independently reviewed candidate build paths. No files were extracted or executed, no compiler was downloaded, and no device query or build ran.

**Observed:** The package README names Clang r353983c and Android GCC 4.9, while the kernel Makefile's default branch selects LLVM and clang-r416183b1; `build.config.common` names r416183b, and `build.config.aarch64` supplies GNU cross prefixes. The archive lacks `build.config.charlotte`, the Android build wrapper, and the Makefile's expected Linux LZ4 tool path. The defconfig selects `Image.lz4`, while README notes name `Image.gz` and `zImage`. The official AOSP entries confirm the named compiler/toolchain directories exist but do not reconcile Huawei's instructions. See [E104](../evidence/2026-12-03-kernel-build-feasibility.md).

**Assessment:** A source-level candidate recipe can be described, but the exact compiler/cross-tools, Linux LZ4, Docker storage and packaged image target remain unresolved. The existing APFS extraction cannot represent the archive's case collisions and must not be used. G008 remains open; no kernel artifact has been compiled.

**Next:** Pin the source-consistent tools and verify Linux workspace capacity before attempting an isolated candidate-only build. Keep the original extraction and tablet untouched.

# 2026-12-03: Entry 105: Huawei platform and HVGR lineage

**Goal:** G009, correlate related Huawei platforms without assuming board compatibility.

**Method:** Revalidated the MLR-W09 and Pura source archive hashes, fetched the Huawei-listed combined MLR-AL00/AL10 HarmonyOS 5.1.0 source archive from the validated official download host, and compared archive members/configs using the new standard-library script. Scans were read-only; archives were not extracted or built. No device was queried.

**Observed:** The MLR-AL00/AL10 archive is 150,448,700 bytes with a locally computed SHA-256 of `e37a06e1f828039356bb4dc91355c6afde6a2aa31813d230aca3a0fdbdf44c7a`. Its Linux 5.10.97 source shares 12,551 identical files among 14,516 common paths with MLR-W09's Linux 5.10.43 source. The MLR Kbuild files and all 25 compared HVGR config assignments are identical; 192 of 217 common HVGR-named paths match. Pura 70 Pro's grouped source archive provides a later B289 selector and 51 exact HVGR-named file matches with MLR-W09. E105 lists shared queue, timeline and soft-job headers as source references and records the missing sibling DTS and Android HAL implementation evidence.

**Assessment:** G009's matrix, source-similarity report, driver-lineage map and bounded reference opportunities are documented. These facts support software source lineage, not a SoC, board, binary or firmware `.118` match. The first separate Luna review asked to keep G009 open because E095 lacked named reusable components and file/hash lists; E105 adds both and awaits a recheck.

**Sources:** [E105](../evidence/2026-12-03-huawei-platform-lineage.md), [E095](../evidence/2026-12-03-huawei-sibling-device-source-screen.md), and [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Independently review E105's new comparisons and keep all hardware compatibility unknown unless direct evidence becomes available.

# 2026-12-03: Entry 106: Archive/config comparison tool

**Goal:** G010, improve research automation for justified offline comparisons.

**Method:** Added [`scripts/compare_archives.py`](../scripts/compare_archives.py) to stream case-sensitive regular-file comparisons and optional kernel config assignments from two tar archives. Added synthetic tests for hash comparisons, case-sensitive paths, symlink exclusion, unsafe/duplicate paths and config values.

**Observed:** The new comparator's seven focused tests passed. `python3 -m unittest discover -s scripts -v` passed all 12 script tests, and `py_compile` exited 0 for the comparator and test file. The tool reproduced the G009 archive/config counts and emitted the 51 and 192 exact HVGR path/hash lists without extracting or executing archive members. See [E106](../evidence/2026-12-03-source-archive-comparator.md).

**Limitations:** The comparator does not authenticate archives, inspect licenses, resolve Kconfig defaults, compare device-tree semantics, or infer compatibility. VINTF, firmware inventory, ELF dependency and broader provenance/privacy tooling remain unfinished.

**Next:** Request a separate code/evidence review for E105/E106. Continue G012 only if new direct firmware/device-tree evidence or a focused read-only question can identify a specific peripheral binding.

# 2026-12-03: Entry 107: Candidate kernel build

**Goal:** G008, compile a candidate kernel from the checksum-verified Huawei source archive without deploying it.

**Method:** Used a case-sensitive extraction of the E085 archive and an offline Linux/amd64 container on the ARM64 host. Source and AOSP Clang mounts were read-only; only the separate output directory was writable. The build used the default Clang `r416183b1` branch, GNU cross-compilers 12.2.0 and LZ4 1.9.4. The container had 2 CPUs and 3 GiB memory. See [E107](../evidence/2026-12-03-kernel-build-result.md) for command arguments, archive hashes, artifact hashes and limitations.

**Observed:** `merge_charlotte_defconfig` exited 0 and selected `CONFIG_ARM64_LZ4=y` and `CONFIG_HVGR_V2XX=y`. The output tree contains ARM64 `Image`, `Image.lz4` and `vmlinux` artifacts. The original build log ended during compilation, and its `make` exit code was lost when Docker removed the one-shot container. A later invocation of the same `Image.lz4` target returned exit 0 against the populated output tree. It performed generated-file checks and did not run a clean rebuild. The LZ4 payload decodes to bytes identical to `Image`; the generic LZ4 CLI returns 1 because the kernel recipe appends the uncompressed size footer.

**Assessment:** G008's candidate compilation criterion is met. The exact source-to-firmware relationship, clean reproducibility, Huawei packaging input and bootability remain unknown. The build emitted Kconfig and compiler warnings. No image was packaged or sent to a device.

**Next:** Keep the candidate in private storage. Continue with offline boot-packaging source references and leave device boot testing out of scope.

# 2026-12-03: Entry 108: Independent archive comparison audit

**Goal:** G011, independently check the MLR-W09, MLR-AL00/AL10 and Pura source comparisons.

**Method:** A separate GPT-6-luna (max) reviewer flagged that E095's one-off example used `member.name.lstrip('./')` and did not enforce unsafe-path or duplicate checks. The three Huawei archives were re-fetched from the official listing to private storage, checked against the previously recorded byte sizes and SHA-256 values, and compared with the guarded E106 tool. No archive member was extracted or executed. The reviewer did not edit files or rerun tests.

**Observed:** All three downloads returned HTTP 200 from `download-c1.huawei.com` and matched E085/E095/E105 hashes. E106 reproduced all kernel-path, HVGR and defconfig counts. Its regenerated identical-file sets match both committed HVGR TSVs exactly. The recheck also confirmed the five named HVGR interface headers are byte-identical across the three archives; the timeline header is under `hvgr_v200/apicmd/`. Pura's inventory has 13,530 directories below the archive root, matching E095's earlier count.

**Correction:** Removed the unsafe inline comparison example from E095 and replaced it with E106 commands. The scan found no unsafe or duplicate normalized paths in these archive byte sets. No numeric disagreement remains. The comparator implementation and seven test definitions had no material review findings; E106 records prior test passes.

**Assessment:** G009's source-comparison counts are independently reproduced. This establishes source-level overlap for the three downloaded archives. Sibling archive publisher checksums, physical board mapping, fitted components and binary compatibility remain unknown. G011 is complete for the current research cycle; later major conclusions need their own review.

**Sources:** [E108](../evidence/2026-12-03-independent-source-comparison-audit.md), [E095](../evidence/2026-12-03-huawei-sibling-device-source-screen.md), [E105](../evidence/2026-12-03-huawei-platform-lineage.md) and [E106](../evidence/2026-12-03-source-archive-comparator.md).

**Next:** Use the guarded E106 comparator for subsequent archive reviews and preserve hardware compatibility as unknown.

# 2026-12-03: Entry 109: Markdown evidence-link validator

**Goal:** G010, add a reproducible check for local evidence and documentation links.

**Research question:** Can local inline Markdown links be checked for missing paths, case mismatches and repository escapes without adding a dependency?

**Method:** Added [`scripts/validate_evidence_links.py`](../scripts/validate_evidence_links.py) and eleven synthetic-fixture tests. The standard-library tool scans root Markdown plus `docs/`, `evidence/` and `journal/`; it ignores fenced, indented and inline code, and parses balanced, escaped and multiline destinations. A separate GPT-6-luna (max) agent reviewed the implementation and test cases. No device was queried.

**Tools:** Python 3.14.4, standard library, Git.

**Observed:** The eleven focused tests and all 23 tests in `scripts/` passed. `py_compile` and `git diff --check` exited 0. The validator scanned 107 Markdown files and reported no broken inline local links. It checks supported paths and exact case but does not validate reference-style links, raw HTML, fragment targets, external URLs or full CommonMark behavior. See [E109](../evidence/2026-12-03-markdown-evidence-link-validator.md).

**Independent review:** The reviewer identified code-block parsing, multiline/balanced destinations and Markdown coverage gaps in the first draft. Later reviews also identified escaped punctuation, indented paragraph continuations, escaped URI classification and list-item fences. The implementation and fixtures were updated for each finding. The final review found no remaining material issue in the reviewed fixes; the reviewer did not edit files or rerun tests.

**Assessment:** The supported inline-link subset passes across the current documented scope. This does not establish that every rendered Markdown link is valid.

**Next:** Prioritize the remaining G010 tools by safe input availability and evidence value. Keep unavailable firmware and vendor graphics binaries as unknowns; do not query or modify the tablet to fill those gaps.

# 2026-12-03: Entry 110: Public evidence privacy audit

**Goal:** G010, add a repeatable privacy and private-artifact check for repository evidence.

**Research question:** Can public research text be screened for likely identifiers, credentials, personal paths and private artifacts without printing matched values or paths?

**Method:** Added [`scripts/audit_public_evidence.py`](../scripts/audit_public_evidence.py) with nine synthetic-fixture tests. It scans root-level files and Markdown, TSV and TXT content under `docs/`, `evidence/` and `journal/`. Findings contain opaque item IDs, line numbers and categories. Private directory contents and external symlink targets are not read. A separate GPT-6-luna (max) agent reviewed the implementation and tests.

**Tools:** Python 3.14.4, standard library, Git.

**Observed:** The nine focused tests and all 32 `scripts` tests passed. `py_compile` and `git diff --check` exited 0. The privacy scanner checked 115 public evidence text files and reported no configured markers or private artifacts. The E109 link validator checked 108 Markdown files and found no broken supported local links. See [E110](../evidence/2026-12-03-public-evidence-privacy-audit.md).

**Correction:** The initial privacy scan flagged an official source-request contact in E019 and versioned Android package names as email-like. The contact value was removed while preserving the fact that the portal lists a contact; the email heuristic was narrowed to avoid the package-name false positives. No contact was made.

**Independent review:** The reviewer identified output-path leakage, missing TXT scanning, unsupported structured formats, and a short-password blind spot. Findings were changed to opaque IDs, TXT was added, the content scope was narrowed to Markdown/TSV/TXT, and quoted identifier fields and short passwords were covered. Final review found no remaining material issue in the reviewed scanner changes. The reviewer did not edit files or run tests.

**Limitations:** The scan is heuristic and limited to its stated files and categories. It does not prove that all personal data or secrets are absent, scan the source tree under `scripts/`, inspect private directory contents, or parse arbitrary document formats.

**Next:** Review whether the existing VINTF parser can satisfy G010's remaining offline automation need. Keep firmware inventory and ELF dependency analysis blocked until suitable exact-model inputs become available.

# 2026-12-03: Entry 111: VINTF AIDL parser fixture

**Goal:** G010, confirm that the existing read-only VINTF parser preserves AIDL entries.

**Research question:** Does the collector retain namespaced AIDL HAL and root metadata in its parsed summary?

**Method:** Added a synthetic AIDL VINTF fixture to `scripts/test_collect_readonly.py`. It asserts root type/version/target-level and package/version/interface/instance fields. No device query or raw VINTF file was used.

**Observed:** The focused collector suite passed all six tests; the full `scripts` suite passed all 33 tests. `py_compile` and `git diff --check` exited 0. The fixture confirms that `parse_vintf` preserves an AIDL declaration under an XML namespace. E018 reports 16 runtime XML files parsed in memory, but the raw manifests were not retained for offline testing. See [E111](../evidence/2026-12-03-vintf-aidl-parser-fixture.md).

**Limitations:** This synthetic parser test does not establish that the target has AIDL HALs or verify compatibility. The parser is part of the read-only collector; no standalone complete-manifest comparison was added. E100's `checkvintf` result applies to the separate Android 12 app-testing image.

**Next:** Keep formal VINTF results tied to complete manifests and the correct target. Continue firmware inventory and ELF analysis only when safe, exact-model inputs become available.

# 2026-12-03: Entry 112: Evidence ID reference validator

**Goal:** G010, check evidence-ID references in research documentation.

**Research question:** Do visible `E###` references resolve to unique evidence records or numbered journal entries?

**Method:** Added `scripts/validate_evidence_references.py` and nine synthetic tests. It reuses E109's Markdown file list and code masker, ignores HTML comments, checks inclusive ID ranges and skips symlinked paths. The tracked-input audit counted selected suffixes from `git ls-files` without printing repository paths.

**Tools:** Python 3.14.4, Git 2.54.0 (Apple Git-157), standard library.

**Observed:** The focused suite passed all nine tests; the full `scripts` suite passed all 42 tests. `py_compile` and `git diff --check` exited 0 for tracked changes; a separate whitespace check found no trailing whitespace in new files. The validator checked 110 Markdown files; all 103 visible evidence-ID references resolved to 108 records. The tracked checkout has no `.xml`, `.img`, `.zip`, `.bin`, `.so` or `.elf` inputs. See [E112](../evidence/2026-12-03-evidence-reference-validator.md).

**Independent review:** A separate GPT-6-Luna (max) reviewer raised a possible four-digit journal-entry truncation. The existing trailing word boundary prevents it; a regression test covers `Entry 0012` and `Entry 1000`. The reviewer did not edit files or run tests. No human review was recorded.

**Inference:** The repository supports evidence-reference validation, but the tracked files do not support another end-to-end VINTF check or exact-model firmware and vendor-ELF analysis. E018/E100, E085/E098 and E097/E103 record the input gaps.

**Next:** Leave standalone VINTF comparison, firmware inventory and vendor ELF dependency automation open until exact inputs are available. Do not query the device to fill those gaps.

# 2026-12-03: Entry 113: G008 clean-build input preflight

**Goal:** G008, determine whether the candidate kernel build can be reproduced independently from the recorded inputs.

**Research question:** Are the exact source, toolchain and output inputs addressable from the current repository record for a clean second build?

**Method:** Re-read E104, E107 and E112; checked the tracked checkout for source/toolchain/image artifacts; inspected the recorded Docker image ID with a read-only metadata query. No private artifact directories were searched, no source was extracted, no build or download ran, and no device was queried.

**Tools:** Docker 29.10.1, Python 3.14.4, Git 2.54.0 (Apple Git-157). A separate GPT-6-luna (max) agent reviewed the G008 preflight.

**Observed:** The tracked checkout has no source archives, raw VINTF XML, firmware images or vendor ELF inputs. The recorded `linux/amd64` Docker image is present locally. E107 stores the source and Clang digests, configuration/output hashes, and make invocation, but it does not record host paths to the private source, toolchain or output directories. GCC, binutils and LZ4 are pinned by version only. The first build's exit status was lost; a later incremental invocation returned 0.

**Independent review:** The reviewer agreed that a clean build cannot be launched from the repository record alone and recommended a read-only preflight on the already-preserved inputs when their locations are available. Do not replace unavailable recorded inputs with new downloads during that preflight.

**Assessment:** The local container image is available, but not all exact build inputs are addressable from this checkout. Clean reproducibility remains unverified; this does not establish that the private artifacts are absent elsewhere. See [E113](../evidence/2026-12-03-g008-rebuild-input-preflight.md).

**Next:** If the preserved input locations become available, verify source/Clang digests and exact cross-tool/LZ4 hashes, then build into a fresh output directory while keeping E107's candidate read-only.

# 2026-12-03: Entry 114: Standalone VINTF inventory comparison

**Goal:** G010, add an offline comparator for complete VINTF manifest and matrix files.

**Research question:** Can the existing VINTF parser support a deterministic HAL inventory diff while keeping formal compatibility claims separate?

**Method:** Added `scripts/compare_vintf.py` and ten synthetic tests. Extended `parse_vintf` to retain HAL format, manifest/matrix root level, and exact/regex instance kind. The CLI accepts two VINTF XML files and returns a JSON set diff without printing their paths. Each input is limited to 16 MiB plus one byte. No runtime MLR-W09 XML or device was used.

**Tools:** Python 3.14.4 standard library, Git 2.54.0 (Apple Git-157). A separate GPT-6-luna (max) agent reviewed the parser and comparator.

**Observed:** All ten focused comparator tests and eight collector parser tests passed. The full `scripts` suite passed all 54 tests. `py_compile` exited 0. Tests cover order-independent tuple sets, additions/removals, HIDL/AIDL formats, matrix roots/levels, regex instances, Markdown rendering and escaping, invalid and oversized inputs, and CLI output-path privacy. Local documentation validation checked 112 Markdown files with no broken links; all 105 visible evidence-ID references resolve to 110 records; the privacy audit found no configured markers in 119 text files. See [E114](../evidence/2026-12-03-vintf-inventory-comparator.md).

**Independent review:** The reviewer identified unsupported matrix roots/levels, missing HAL format in the comparison key, unreported regex-instance handling, deduplicated tuples, and unescaped dynamic text in Markdown inline code. The parser/comparator were updated to handle matrix roots, levels, format, and regex-instance kind; the Markdown renderer now escapes backticks and line breaks. Unique-tuple deduplication and remaining omitted XML semantics are stated explicitly. Follow-up review found no remaining actionable issues. No human validation was recorded.

**Correction:** An early matrix fixture tried to read its temporary file after the directory had closed and returned `input_unreadable`. The fixture now reads the file inside the temporary-directory scope. The final focused and full test suites pass.

**Limitations:** The tool compares unique normalized tuple sets. Use `checkvintf` to evaluate compatibility. It does not assemble fragments or evaluate optionality, transport, version ranges, kernel requirements, or other omitted XML semantics. The tracked checkout has no raw target XML, so the tool has not been applied to the exact MLR-W09 capture.

**Next:** Use the tool with complete, provenance-recorded XML when available; use `checkvintf` for formal compatibility. Firmware inventory and vendor ELF dependency automation remain open pending exact inputs.

# 2026-12-03: Entry 115: MLR-W09 public radio certification screen

**Goal:** G012, identify exact-model peripheral components through public sources.

**Research question:** Do public exact-model radio certification records identify the MLR-W09's fitted Wi-Fi module, chipset, or driver?

**Method:** Screened public Wi-Fi Alliance, Anatel, Huawei, and NCC certificate sources. The browser tool could not open the Wi-Fi Alliance product-finder UI or Anatel Mosaico page, so first-party Wi-Fi Alliance API/certificate and Anatel open-data URLs were fetched directly over HTTPS with default TLS verification. The JSON, PDF, and ZIP/CSV were parsed in memory; no artifact was written to the repository or executed. No device query was used. Exact `GFCV150` searches on Huawei, Huawei Developer, and MLR-W09/MatePad Mini queries produced no primary source mapping the value to a chipset, module, or driver.

**Tools:** Browser-backed web search/open (version not exposed); curl 8.7.1 with SecureTransport/LibreSSL 3.3.6; Python 3.14.4 standard library (`json`, `zipfile`, `csv`, `hashlib`); Apple Swift 6.4.2, Foundation URLSession, PDFKit and CryptoKit. Python `urllib` initially failed certificate verification because its trust store could not find the issuer; TLS checks were not disabled. The verified curl and Swift retrievals succeeded. No device commands ran.

**Observed:** The Wi-Fi Alliance API returned one unique WFA139975 / MLR-W09 record. Its fields include `wifiHardware=PCIe`, `wifiFirmware=null`, EMUI, and 2.4/5 GHz bands. The linked three-page public certificate PDF names Wi-Fi Component Operating System `EMUI` and Wi-Fi Component Firmware `GFCV150`, but no chipset or module part number. The API `wifiFirmware` field and the PDF firmware field are different source fields; no equivalence is inferred. Two PDF retrievals returned different byte counts and SHA-256 digests, but both parsed to the same product and firmware fields; the reason for the difference is unknown.

**Observed:** Anatel's official ZIP, last modified at 2026-12-03 10:35:59 UTC, contains a semicolon-delimited 21-column CSV. Its one exact MLR-W09 row records homologation `006632603257`, conformity certificate `NCC 29647/26`, category 2, and product type `Transceptor de Radiação Restrita`. The table contains no chip/module/driver field. The JSON response was 161,834 bytes (SHA-256 `d1c5dcd7ae09cf1e97bd16657ec07434fb5e8bde523331f016e988569eaeed99`). The Anatel ZIP was 8,057,795 bytes (SHA-256 `56bae3ffff56c5b128c3fbaed2f11f1c0c4899e36449f2307fcb85f4c5101374`); its CSV member was 53,865,874 bytes. The retrieved certificate responses were 80,523 bytes (SHA-256 `7024ab94b8305666b6590438109779721c70972e38486ec7f6fda47bc35595ed`) and 80,176 bytes (SHA-256 `07fc1f904d49bc0dbd0f94ae2ea40b29d6a4de17e66ac59f36ddf5478ad1d892`). `curl` data pipelines with `pipefail` exited 0; Swift returned HTTP 200 and exited 0. See [E115](../evidence/2026-12-03-mlr-w09-radio-certification-screen.md).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that `PCIe` and `GFCV150` do not identify a chipset/module and Anatel's row exposes only homologation metadata. The reviewer found no primary MLR-W09 mapping for `GFCV150`. No files were edited by the reviewer and no human validation was recorded.

**Observed:** Exact searches for `NCC 29647/26` and MLR-W09 on the certificate issuer's public domain and for the certificate on official Brazilian government domains returned no indexed technical report. This does not establish that no public copy exists.

**Inference:** The retrieved public product records do not identify the target's fitted Wi-Fi chipset, module, or driver. `PCIe` is not treated as evidence of the physical bus, and `GFCV150` is a certification firmware label rather than a demonstrated chip part number. E035 discarded its runtime driver/firmware values, so the certification value cannot be correlated to the running tablet.

**Limitations:** The certification record's relationship to the owner's hardware revision is unknown. The underlying NCC conformity report and any non-public Anatel attachments were not retrieved or inspected; those may contain details absent from the public product listing. No new device read was attempted, and E047's denied WLAN `uevent` reads remain unrepeated.

**Next:** Leave G012 unresolved unless the underlying conformity report becomes independently accessible or exact-model firmware/device-tree evidence becomes available. See [E115](../evidence/2026-12-03-mlr-w09-radio-certification-screen.md).

# 2026-12-03: Entry 116: G008 Docker container metadata preflight

**Goal:** G008, determine whether Docker retains metadata that can recover the original build input locations.

**Research question:** Is there a surviving container based on E107's image whose mounts expose the original host source, compiler, and output paths?

**Method:** Re-read E107 and queried Docker's image metadata and container list for the recorded image ID. No host directories or shell history were searched; no container was started or executed, and no build, download, or device query ran.

**Tools:** Docker 29.10.1, build `c48360f`.

**Observed:** The image remains available as `linux/amd64`. E107 records that the original container was run with `--rm` and removed. A current container-list query filtered by that image ID returned zero. Both read-only Docker commands exited 0. See [E116](../evidence/2026-12-03-g008-container-metadata-preflight.md).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the zero-result filtered query and E107's `--rm` record support the bounded conclusion that no matching retained container exposes the original mount metadata. No private paths were disclosed; the reviewer made no edits.

**Inference:** Docker no longer has a container object from which the original host mount paths can be read. This does not establish that the private input files are absent elsewhere.

**Next:** If the preserved paths become available, verify the recorded source and Clang hashes, capture exact cross-tool and LZ4 hashes, and then build into a fresh output directory while keeping E107's candidate read-only.
