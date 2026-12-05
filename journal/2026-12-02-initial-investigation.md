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

# 2026-12-04: Entry 117: G008 clean artifact rebuild

**Goal:** G008, verify whether a clean build from the public source can reproduce E107's kernel artifacts.

**Research question:** Do the recorded kernel outputs reproduce with the exact Huawei source archive and an immutable official AOSP Clang tree?

**Method:** Re-fetched Huawei's MLR-W09 HarmonyOS 4.3.0 archive through its official portal and confirmed that its 612,454,394-byte SHA-256 matches E085. Retrieved the AOSP `clang-r416183b1` archive at pinned Gitiles commit `42276f8be3ab82a9a71957ca4943872498bdcdee`. Its SHA-256 differs from E107's compiler archive, so this run used it as an alternate package. Extracted only the kernel subtree and the Clang tree into a private case-sensitive APFS image. The first defconfig attempt exited 2 because the read-only container had no writable `/tmp`; the retry used a fresh output directory and a 512 MiB `/tmp` tmpfs. Source and toolchain mounts stayed read-only. The build ran with no network access and no device queries.

**Tools:** macOS 27.2.1 build 26B131, Docker 29.10.1, curl 8.7.1, Python 3.14.4; Linux/amd64 image `sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf`. A separate GPT-6-luna (max) agent reviewed the alternate-package experiment.

**Observed:** Defconfig and the clean `Image.lz4 -j2` build exited 0. The `.config`, `Image`, `Image.lz4`, and `vmlinux` hashes all match E107 exactly. E117 records the full input digests, tool binary hashes, commands, output sizes, and limits.

**Independent review:** The Luna reviewer agreed that matching outputs establish artifact-level reproducibility from the pinned official tree. They do not establish that the alternate archive is byte-identical to E107's missing archive or recover E107's lost make exit status.

**Inference:** At Entry 117, the original Clang archive identity was unresolved because the pinned archive hash differed from E107. E149 later recovers an archive with E107's exact digest and verifies E117's extracted compiler-tree equivalence; the artifact-level reproduction remains confirmed.

**Limitations:** This run does not verify that the Huawei source matches firmware `4.3.0.118(C301E3R1P2)`, identify the image consumed by Huawei's packaging, or test bootability. No image was packaged or sent to a device. Compiler and linker warnings remain in the private build log.

**Next:** E149 later resolves the local Clang archive identity and compiler-tree equivalence. Keep the exact firmware mapping and packaging input unknown; resume those links only if a verifiable package locator or source-to-firmware record appears. Keep this candidate off the tablet.

# 2026-12-04: Entry 118: G008 source-to-firmware and packaging screen

**Goal:** G008, determine whether the public source archive identifies the exact firmware build or its kernel packaging input.

**Research question:** Does the complete official MLR-W09 HarmonyOS 4.3.0 archive text link to firmware `4.3.0.118(C301E3R1P2)` or identify the non-kernel image consumed by packaging?

**Method:** Queried Huawei's public portal for MLR-W09, streamed the unique HarmonyOS 4.3.0 archive through a read-only tar parser, and required its full size and SHA-256 to match E085. Scanned text-like archive members for both exact firmware identifiers, then scanned non-kernel text for candidate image and packaging tokens. The archive was not written to disk or extracted; no member was executed and no device was queried.

**Tools:** macOS 27.2.1, curl 8.7.1, Python 3.14.4 standard library. A separate GPT-6-luna (max) reviewer checked the archive counts and packaging interpretation; no human validation was recorded.

**Observed:** The unique portal row reports `MLR-W09_ HarmonyOS4.3.0` and `HarmonyOS4.3.0`. The archive matched E085 at 612,454,394 bytes and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The full text scan examined 152,259 regular files, skipped 1,992 NUL-containing files, and found no firmware identifier. The non-kernel scan found no `Image.lz4` or `KBUILD_IMAGE` references and no screened target references under `vendor`; `Image.gz`, `zImage`, `mkbootimg`, and `bootimage` hits under `external` are generic source/test/documentation occurrences. The two package README files retain their conflicting `Image.gz` and `zImage` names. See [E118](../evidence/2026-12-04-g008-source-firmware-packaging-screen.md).

**Independent review:** The Luna reviewer confirmed the archive counts against E085 and found no privacy issue or overclaim. Generic substring matches do not establish the MLR-W09 packaging input.

**Inference:** The official archive's text does not identify the source revision for firmware `.118` or the kernel image consumed by Huawei's package build. This does not exclude mappings in binary or generated metadata, build infrastructure outside the archive, or other unavailable sources.

**Limitations:** No firmware archive or boot-image packaging flow was available for comparison. No packaging, booting, or device operation was performed.

**Next:** Keep the candidate un-packaged and off the tablet. Continue with a separate firmware/build-manifest source only if a public, verifiable input becomes available; do not repeat denied device reads.

# 2026-12-04: Entry 119: G012 Anatel public listing access screen

**Goal:** G012, determine whether the exact-model Anatel certification record exposes evidence about fitted radio components.

**Research question:** Does Anatel's Mosaico public product-listing route expose the MLR-W09 record or an associated technical report to an unauthenticated request?

**Method:** Read Anatel's official service page and made one curl invocation to the official Mosaico public listing URL with redirect following enabled. It may have issued multiple GETs. No form fields were submitted, no login was attempted, and no credentials were provided. No personal data or device identifiers were used.

**Tools:** Browser-backed search/open (version not exposed), curl 8.7.1.

**Observed:** The browser tool could not open the Mosaico route. Curl exited 0; after redirect following, its final response was HTTP 200 with a 6,129-byte body titled `Entrar em internet` and one generic login form containing `credentialId`, `login`, `password`, and `username` fields. It did not expose the product-search form, the MLR-W09 record, or a technical report. The effective URL was not captured. The official gov.br Anatel service page describes the certification/homologation service and links to Anatel systems. See [E119](../evidence/2026-12-04-anatel-public-record-access-screen.md).

**Inference:** The listing route did not provide a public search result in this unauthenticated request. This does not establish whether the record or report is unavailable elsewhere or whether the route was temporarily redirected.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the parser matches the sanitized output and the interpretation leaves report availability unknown. It noted that redirect following may issue multiple GETs and that the final response cannot be attributed to the original URL because the effective URL was not captured. E119 and this entry were updated to state that limit. No human validation was recorded.

**Limitations:** No query was submitted; the exact-model conformity report and any attachments remain uninspected. E115's public Anatel dataset remains the verified source for the approval row, without any chip/module/driver field.

**Next:** Keep G012 unresolved. Revisit only if the report or record becomes accessible through an unauthenticated public source, or exact-model firmware/device-tree evidence becomes available. Do not use credentials or repeat denied device reads.

# 2026-12-04: Entry 120: Kernel subtree license-marker inventory

**Goal:** Phase 1 source inventory, establish the file-level SPDX and license/notice filename markers in the exact official kernel source archive.

**Research question:** What license and notice markers appear in the checksum-matched MLR-W09 kernel subtree when case-colliding archive paths remain distinct?

**Method:** Queried Huawei's public MLR-W09 source listing, downloaded its one HarmonyOS 4.3.0 archive row to a private temporary file, and required its 612,454,394-byte size and SHA-256 to match E085. The first inline scan used incorrectly escaped SPDX and NUL patterns; its counts were discarded. The corrected scan re-fetched the archive, verified the same digest, streamed exact tar members without extracting or executing them, and removed the temporary file afterward.

**Tools:** macOS 27.2.1, curl 8.7.1 with SecureTransport/LibreSSL 3.3.6, Python 3.14.4 standard library. No device queries ran.

**Observed:** The archive matched E085 at SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The kernel subtree has 89,679 regular files, 7,981 directories below `kernel/`, and 13 case-fold collision groups. The corrected scan found 18 NUL-containing files; among the 89,661 other files, 57,965 have an `SPDX-License-Identifier` line in their first 65,536 bytes and 31,696 do not. A filename-only screen found 13 license/notice candidates. E120 lists the paths and method details.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the count arithmetic, exact-path collision scope, and bounded marker interpretation. It found no claim that the scan establishes license coverage or redistribution rights. No human validation was recorded.

**Inference:** The files without a header marker need component or directory-level review to determine applicable terms. Marker counts do not establish that files lack a license or that redistribution obligations are satisfied.

**Limitations:** No license text was interpreted, no component attribution was performed, and no legal or redistribution determination was made. E008's extracted-tree count is 12 kernel filename matches; it did not retain enough path detail to reconcile the 13 matches from the exact archive. No human validation was recorded.

**Next:** Keep the full component/license notice review open before redistribution. See [E120](../evidence/2026-12-04-kernel-license-marker-inventory.md).

# 2026-12-04: Entry 121: G010 VINTF system-manifest tuple comparison

**Goal:** G010, apply the current VINTF tuple comparator to a retained MLR-W09 system manifest and the available official Android 12 app-testing image.

**Research question:** Do the top-level system manifests declare the same normalized HAL tuple set?

**Method:** Reverified the private `aosp_arm64-exp` ZIP against E065 and its `system.img` against E096. Read `/etc/vintf/manifest.xml` from the ext4 image with `debugfs` in read-only mode. Parsed it and a retained private candidate at `device/system/etc/vintf/manifest.xml` with the current `collect_readonly.parse_vintf`, then compared the summaries with `compare_vintf.compare_summaries`. No new ADB query ran and no raw XML was copied into the repository.

**Tools:** Python 3.14.4 standard library, e2fsprogs `debugfs` 1.47.4, macOS 27.2.1. The comparison wrapper exited 0. No test suite ran.

**Observed:** Both documents parse to root type `framework`, root version `4.0`, and 16 normalized tuples. The comparator returned 16 shared tuples, zero unique tuples on either side, and no root metadata differences. The private candidate was 3,004 bytes with SHA-256 `7649f44f4d86cf8362ffec88f3e143f0b6c5827ff8641e6db91fbc97ce5016aa`. Its 16 tuple rows and stored root fields match E094's sanitized system-manifest summary. E094 omits the current schema's `format` and `instance_kind` fields, and it did not record the private XML digest. E121 records that limitation.

**Inference:** The retained device-side candidate and the app-testing image root system manifest have the same normalized tuple set. This does not check all image manifest fragments or libvintf compatibility; E100 remains the formal app-image compatibility result.

**Independent review:** A separate GPT-6-luna (max) reviewer found no actionable issues. It confirmed that the comparison covers only the two root manifests, the conclusion stays within the normalized tuple set, and E121 discloses the candidate's limited link to E094. The reviewer made no edits. No human validation was recorded.

**Limitations:** E094's schema cannot serve as a direct `compare_summaries` input because it lacks two tuple fields. The candidate's relationship to E094 is supported by path and field equality, not by a retained digest. The comparison is limited to two top-level files. It does not establish compatibility of the signed `gsi_arm64-user` image, whose manifest remains unknown.

**Next:** Keep using complete XML inputs for E114. Leave the signed compliance-target manifest, firmware inventory and vendor ELF dependency analysis open. See [E121](../evidence/2026-12-04-vintf-system-manifest-tuple-comparison.md).

# 2026-12-04: Entry 122: G010 stock GLES ELF dependency screen

**Goal:** G010 and G007, record static dependencies for the named stock MLR-W09 GLES library.

**Research question:** What ELF identity and dynamic dependencies does `/vendor/lib64/egl/libGLES_v200.so` declare?

**Method:** Checked the ADB device list and required exactly one connected device. Compared model, device, display ID and incremental build against E094. Streamed only the named GLES library with read-only `adb exec-out cat` to a private mode-0600 file. Ran GNU `readelf` on the file; never executed the binary. The file and tool output remain outside Git.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; Python 3.14.4; macOS 27.2.1. Homebrew installed `binutils` 2.47 and upgraded its `lz4` and `zstd` dependencies. No repository dependency changed.

**Observed:** One connected device matched all four recorded MLR-W09 identity properties. The read-only stream exited 0 and returned a 6,875,640-byte file with SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`. `readelf -h -d -V --wide` exited 0 with empty stderr. The file is ELF64 little-endian AArch64 `DYN`, with SONAME `libGLES_v200.so`, no RPATH/RUNPATH tag, and 15 `DT_NEEDED` libraries. E122 lists them. Its version-needs section names five libraries and five version labels.

**Inference:** This records the stock GLES library's static dependency declarations. It does not establish dependency availability or linker-namespace compatibility on Android 12.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the ADB guard, read-only capture, private handling and ELF metadata. It requested clearer time-scoping for E103's earlier no-ELF statements and a more precise README summary of the unresolved dependency questions. Those edits were made. No reviewer edits or human validation were recorded.

**Limitations:** The inventory covers one library and its version-needs metadata. Imported symbols, dependency locations, `sphal` namespace admission, runtime loading, graphics workloads and GSI behavior remain unchecked. No project test suite ran because this step changed no code.

**Next:** Compare the `DT_NEEDED` and version-needs entries with Android 12 LL-NDK/VNDK-SP and `sphal` definitions. Keep the vendor binary private. See [E122](../evidence/2026-12-04-stock-gles-elf-dependency-screen.md).

# 2026-12-04: Entry 123: G010 stock GLES VNDK name mapping

**Goal:** G010 and G007, compare the E122 stock GLES dependency names with Android 12 VNDK 31 source lists and the GSI `sphal` namespace links.

**Research question:** Which E122 dependency names occur in LLNDK, VNDK-SP, or VNDK-core ARM64 inventories, and how does the pinned GSI source link those classes?

**Method:** Reused only the dependency names recorded in E122. `git ls-remote` pinned `platform/prebuilts/vndk/v31` `HEAD`; Gitiles directory JSON was fetched and exact blob-name sets were intersected with E122's list. Retrieved the pinned Android 12 GSI `sphal.cc`, base64-decoded it in memory, and inspected its `ctx.IsVndkAvailable()` branches. No device query or binary fetch ran. An initial Python urllib request failed local certificate verification; a first `sphal.cc` path guess also failed. Switching to curl and using the correct pinned `contents/namespace/sphal.cc` path succeeded.

**Tools:** Git 2.54.0; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The `git ls-remote` and corrected source fetch exited 0. The JSON parser completed with exit 0 and no stderr.

**Observed:** VNDK `HEAD` resolved to `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`. The `llndk-stub`, `vndk-sp`, and `vndk-core` directories contained 22, 38, and 96 file entries. Exact intersection produced 6 LLNDK names, 7 VNDK-SP names, and no VNDK-core names. `libc_secshared.so` and `libbishenggpucompiler_v200.so` matched none of the three directories. The five version-needs library names in E122 all match LLNDK stub names. In pinned `sphal.cc`, the APEX-binary branch links LLNDK vendor libraries to system and requires `:vndksp` if VNDK is available. The non-APEX branch links LLNDK vendor libraries to system and VNDK same-process vendor libraries through `vndk`. E123 records the full sanitized mapping.

**Inference:** Thirteen static dependency names align by filename with the selected Android 12 VNDK 31 LLNDK/VNDK-SP inventories. This supports a source-level dependency-class match for the stock GLES file, while the two unmatched names and exact built-GSI dependency resolution remain unknown.

**Independent review:** A separate GPT-6-luna (max) reviewer reproduced the pinned Gitiles counts and intersections, confirmed the `sphal.cc` branch description, and found no actionable issue with claim boundaries or privacy. No reviewer edits were needed. No human validation was recorded.

**Limitations:** Filename matches do not establish built-image presence, generated linker-list membership, symbol/version compatibility, successful loading, or graphics behavior. The two unmatched names are not identified by this comparison. No GSI boot or graphics workload ran.

**Next:** E124 maps E122's per-library version-needs labels to the selected v31 stub metadata and Android 12 nativewindow source map; E125 screens imported symbol names against the matched standard stubs. Keep providers for unmatched names and built-GSI dependency resolution open. See [E123](../evidence/2026-12-04-stock-gles-vndk-name-mapping.md), [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md) and [E125](../evidence/2026-12-04-stock-gles-undefined-symbol-screen.md).

# 2026-12-04: Entry 124: G010 stock GLES version-needs label screen

**Goal:** G010 and G007, map the E122 ELF version-needs labels to their libraries and compare them with the pinned Android 12 VNDK 31 LLNDK stubs and nativewindow source map.

**Research question:** Which version labels does the guarded stock GLES library require from each dependency, and does the selected Android 12 source/stub metadata declare those labels?

**Method:** Required exactly one ready ADB device and matched four identity properties to E094. Read only `/vendor/lib64/egl/libGLES_v200.so` into a mode-0600 temporary file and required its digest to match E122 before parsing. Ran GNU `readelf -V --wide`; retained only the dependency-to-label mapping. Retrieved five public v31 LLNDK stubs and the Android 12 nativewindow version map/build metadata, inspected them statically, then removed temporary files. Pinned Soong's `android12-gsi` branch with `git ls-remote` and inspected the `Unversioned` property definition. No downloaded binary was executed.

**Tools:** Git 2.54.0; ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1. Codex agent (GPT-6). The branch pin, guarded stream and all six `readelf` calls exited 0 with empty stderr. No repository dependency changed.

**Observed:** The guard matched the MLR-W09 E094 identity; the serial was not retained. The streamed GLES ELF was 6,875,640 bytes with the same SHA-256 as E122. `libc.so` requires `LIBC` and `LIBC_N`; `libdl.so` requires `LIBC`; `liblog.so` requires `LIBLOG`; `libm.so` requires `LIBC`; `libnativewindow.so` requires `LIBNATIVEWINDOW` and `LIBNATIVEWINDOW_PLATFORM`. The first four corresponding v31 LLNDK stubs define the required labels. The nativewindow LLNDK stub reports no version information, while the pinned Android 12 `libnativewindow.map.txt` defines both version names. Its `Android.bp` applies that map to the library and sets `llndk.unversioned: true` for the stub; pinned Soong source documents the property and skips assigning the generated version script when it is true. E124 records the public stub hashes and precise source links.

**Inference:** All five version-needs library/label pairs have Android 12 source-level name matches. The unversioned nativewindow LLNDK stub is explained by the source build configuration and does not, by itself, establish missing nativewindow versions in the Android 12 implementation.

**Limitations:** No imported dynamic symbols or symbol-version hashes were compared. The target or GSI runtime `libnativewindow.so` was not read, and no exact built-GSI exports, dependency resolution, graphics load, or workload were tested. The source branch snapshots do not identify the exact source used for a particular built image. The two dependencies unmatched to the selected VNDK inventories remain unidentified.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the guarded digest match, per-library label mapping, v31 stub definitions, and the explanation for the unversioned nativewindow LLNDK stub. It found no actionable issue and confirmed that E124 does not claim runtime compatibility. No reviewer edits were needed. No human validation was recorded.

**Next:** E125 compares normalized imported dynamic symbol names with the matched LLNDK/VNDK-SP stub exports. It leaves provider identity for unmatched names and runtime loading unknown. See [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md) and [E125](../evidence/2026-12-04-stock-gles-undefined-symbol-screen.md).

# 2026-12-04: Entry 125: G010 stock GLES undefined-symbol screen

**Goal:** G010 and G007, screen the guarded stock GLES ELF's undefined dynamic symbols against the Android 12 VNDK 31 LLNDK/VNDK-SP stubs.

**Research question:** How many distinct GLES undefined base names occur in the selected standard Android 12 stub exports?

**Method:** Repeated the exact-one-device, four-property ADB guard used by E122 and required the streamed GLES file's digest to match E122. Parsed only `.dynsym` with GNU `readelf --dyn-syms --wide`. Fetched the 13 stubs from E123's pinned Gitiles directories, decoded them to mode-0600 temporary files, statically parsed their default/protected defined names, then removed the files. Version suffixes were dropped before set comparison; only aggregate counts and the sorted-name-set digest were retained. The first pass counted non-weak stub definitions only. A corrected pass included weak definitions and supersedes the initial 164/106 result.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1. The guarded stream exited 0 and matched E122's 6,875,640-byte file digest. All 14 `readelf` invocations exited 0 with 0 stderr bytes; 13 curl requests exited 0 with 0 stderr bytes. The wrapper exited 0. No device serial or repository dependency changed.

**Observed:** The target had 270 strong undefined dynamic symbol rows and no weak undefined symbols. The selected LLNDK stubs expose 1,809 unique base names; 118 target names match non-weak definitions and none match weak-only definitions. The selected VNDK-SP stubs expose 2,799 unique base names; 46 target names match non-weak definitions and 41 additional names match only weak definitions. No target name matches both stub classes. Their union contains 205 of 270 target names: 164 non-weak matches, 41 weak-only matches, and 65 absent names. The sorted, newline-joined set of normalized target undefined base names has SHA-256 `6123429dc7af991d64ba54d8c795a5edf08adef89dbf6d6704a01c33daaaedf0`. E125 retains no symbol names or raw `readelf` output.

**Inference:** 205 target symbol base names occur in at least one selected standard stub, while 65 do not occur in those checked exports. The absence is limited to this set and is not an unresolved-symbol result.

**Limitations:** Names are not assigned to particular `DT_NEEDED` libraries. Symbol versions and hashes are not compared. The two dependencies without standard v31 inventory matches, and other system/vendor libraries, may provide names outside the stub union. The screen does not establish link success or runtime loading.

**Independent review:** A separate GPT-6-luna (max) reviewer first requested explicit per-category counts and precise weak-only wording. A follow-up rerun found 118 LLNDK non-weak matches, 46 VNDK-SP non-weak matches, 41 additional VNDK-SP weak-only matches, no cross-category overlap, and 65 names absent from the union. The reviewer confirmed the corrected arithmetic and bounded provider claims. No human validation was recorded.

**Next:** E126 compares those 65 names with exports from the two guarded stock vendor dependencies absent from the selected VNDK inventories. It finds 64 non-weak base-name matches with no overlap and leaves one name absent from the 15 scanned export sets; this does not establish resolution. See [E126](../evidence/2026-12-04-stock-gles-vendor-export-screen.md).

# 2026-12-04: Entry 126: G010 stock GLES vendor export-name screen

**Goal:** G010 and G007, check whether the two stock GLES dependencies outside the selected VNDK inventories export names absent from E125's standard-stub comparison.

**Research question:** Do `libc_secshared.so` and `libbishenggpucompiler_v200.so` export any of the 65 undefined base names absent from E125's 13-stub union?

**Method:** Required exactly one ready ADB device and matched four E094 identity properties. A filename-only listing of E076's four `sphal` search paths found both libraries under `/vendor/lib64`. Streamed only those files and `/vendor/lib64/egl/libGLES_v200.so` to mode-0600 temporary files, checked the GLES digest against E122, parsed `.dynsym` with GNU `readelf`, and compared normalized base-name sets against the 13 E123-pinned stubs. The files were removed afterward. No raw names, serial or full `readelf` output were retained; no binary was executed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1. All 16 `readelf` calls and 13 curl requests exited 0 with zero stderr bytes; the wrapper exited 0. No tests ran because this evidence-only step changed no code.

**Observed:** The two vendor files were 60,728 and 48,202,128 bytes, respectively. `libc_secshared.so` had 51 eligible unique export names and matched 12 of the 65 absent names; `libbishenggpucompiler_v200.so` had 223 and matched 52. All 64 vendor matches are non-weak base-name matches, with no overlap. Combined with E125's 205 names matched by the 13 selected public stubs, the 15 scanned export sets contain 269 of 270 target undefined base names. One name remains absent. E126 records counts only.

**Inference:** These two vendor ELF exports narrow the static name inventory gap from 65 to one. The missing name is absent from the compared export sets, not proven unresolved.

**Limitations:** The comparison drops symbol-version suffixes and does not compare version hashes, assign an import to a specific library, inspect every transitive dependency, model a built GSI namespace, or establish runtime resolution. The remaining name may be supplied by an unscanned library. No GSI was linked or booted, and no graphics workload ran.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the 12 + 52 = 64 match arithmetic, zero overlap, and 269/270 aggregate count. It found no actionable issue and confirmed that the remaining provider and runtime resolution stay unknown. No edits were needed. No human validation was recorded.

**Next:** E127 checks whether these two vendor libraries add direct dependency names beyond E122's inventory. The remaining GLES name and built-GSI resolution stay unknown. See [E127](../evidence/2026-12-04-stock-gles-vendor-dependency-closure.md).

# 2026-12-04: Entry 127: G010 stock GLES vendor dependency closure screen

**Goal:** G010 and G007, check the direct dependency names declared by the two E122 stock vendor libraries absent from the standard VNDK inventories.

**Research question:** Do those two vendor ELF objects introduce library names outside E122's 15-entry `DT_NEEDED` set?

**Method:** Required exactly one ready ADB device and matched four identity properties to E094. Streamed only `/vendor/lib64/libc_secshared.so` and `/vendor/lib64/libbishenggpucompiler_v200.so` to mode-0600 temporary files, parsed `.dynamic` with GNU `readelf --dynamic --wide`, and removed the files. No binary was executed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; Python 3.14.4; macOS 27.2.1. Both captures and both `readelf` calls exited 0; `readelf` stderr was empty. No repository dependency changed.

**Observed:** `libc_secshared.so` declares four dependencies: `libc++.so`, `libc.so`, `libm.so`, and `libdl.so`. `libbishenggpucompiler_v200.so` declares seven: `liblog.so`, `libc_secshared.so`, `libcutils.so`, `libc++.so`, `libm.so`, `libc.so`, and `libdl.so`. Their union contains seven distinct names, all found in E122's 15-entry GLES inventory. Six match the public v31 VNDK inventories in E123; the seventh is the other stock vendor library. Neither object reports RPATH/RUNPATH. The sanitized dependency lists are in E127.

**Inference:** These two libraries add no direct dependency filename beyond E122's inventory. This does not prove that all declared dependencies are present, namespace-accessible, or loadable in a GSI.

**Limitations:** Their own undefined symbols, dependency file hashes and locations, symbol-version requirements, loader order, namespace admission and runtime behavior were not checked. No GSI was linked or booted.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that the seven declared dependency names are a subset of E122's 15 names, that six match E123's VNDK inventories and the seventh is the other vendor library, and that the report leaves namespace admission and runtime behavior unknown. It found no actionable issue. No edits were needed. No human validation was recorded.

**Next:** E128 compares these vendor libraries' imports with their declared direct-dependency exports and finds base-name candidates for all non-weak imports. Version compatibility remains unchecked. See [E128](../evidence/2026-12-04-stock-gles-vendor-symbol-coverage.md).

# 2026-12-04: Entry 128: G010 stock vendor ELF direct-dependency symbol-name screen

**Goal:** G010 and G007, compare the two nonstandard stock GLES vendor dependencies' undefined dynamic-symbol names with the exports of their declared direct dependencies.

**Research question:** Does either vendor library have an undefined base name absent from the selected Android 12 v31 stubs and, for Bisheng, the declared `libc_secshared.so` provider?

**Method:** Required exactly one ready ADB device and matched four E094 identity properties. Streamed only the two vendor libraries to mode-0600 temporary files and required their `DT_NEEDED` lists to match E127. Fetched six public v31 stubs from E123's pinned Gitiles commit. Parsed `.dynsym` without printing names, applying binding-only filters to undefined symbols and default/protected visibility to definitions. Temporary files were removed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1. The final wrapper, 10 `readelf` calls and six curl requests exited 0; `readelf` and curl stderr were empty. No repository dependency changed.

**Observed:** `libc_secshared.so` has 26 non-weak undefined base names, all matched by non-weak definitions in its four declared public dependencies. `libbishenggpucompiler_v200.so` has 333 non-weak undefined base names and no weak undefined names; 242 match non-weak definitions and 91 match only weak definitions in its seven declared dependencies. Neither target has unmatched names in this comparison. The first wrapper stopped due to a local name collision, the second attempt used a malformed Gitiles path, and an initial visibility-filter pass was corrected to apply E125's binding-only rule for undefined rows. The corrected pass reproduced the same counts. E128 retains no raw names or binaries.

**Inference:** Every non-weak undefined base name in these two vendor libraries has an export-name candidate in the selected direct-dependency sets. The 91 weak-only matches do not establish successful symbol resolution.

**Limitations:** The comparison strips symbol versions and does not compare version hashes, symbol types, relocation semantics, exact library version identity, or generated GSI namespace membership. No Android linker processed the files; no GSI was booted.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the binding-only undefined-symbol filter, visibility-filtered definitions, direct-dependency mapping, and count reconciliation: 26/26 non-weak matches for `libc_secshared.so`, and 242 non-weak plus 91 weak-only matches for Bisheng. It found no actionable issue and confirmed that compatibility and runtime resolution remain unknown. No edits were needed. No human validation was recorded.

**Next:** E129 finds six version-needs label names in their corresponding provider definitions. Version-record hashes and built-GSI loading remain unchecked. See [E129](../evidence/2026-12-04-stock-gles-vendor-version-label-screen.md).

# 2026-12-04: Entry 129: G010 stock vendor ELF version-needs label screen

**Goal:** G010 and G007, compare the two nonstandard stock GLES vendor libraries' version-needs labels with the definitions in their declared direct dependencies.

**Research question:** Do the version labels required by the vendor libraries occur in version-definition sections of their declared providers?

**Method:** Required exactly one ready ADB device and matched four E094 identity properties. Streamed only the two vendor libraries, checked their `DT_NEEDED` lists against E127, parsed `readelf --version-info --wide`, fetched six E123-pinned public stubs and compared labels against the corresponding provider definitions. The parser retained only per-library counts; temporary files were removed. No binaries were executed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4; macOS 27.2.1. All 10 `readelf` calls and six curl requests exited 0 with zero stderr bytes; the wrapper exited 0. No repository dependency changed.

**Observed:** `libc_secshared.so` requires one version label from `libc.so`, matched 1/1. Bisheng requires three labels from `libc.so`, one from `liblog.so`, and one from `libm.so`; all 5/5 match the corresponding definitions. No version-needs library was outside the target's `DT_NEEDED` list. E129 records counts without retaining version-label values.

**Inference:** Every parsed version-label name has a corresponding definition by name in its declared provider. This does not establish matching ELF version hashes or successful linking.

**Limitations:** Version-record hashes, individual symbol-version hashes, exact provider build identity, ABI details, linker namespaces and runtime loading remain unchecked. No GSI was linked or booted.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the six-label total, including one requirement for `libc_secshared.so` and five for Bisheng, and confirmed that each provider is a direct dependency listed in E127. It found no actionable issue and confirmed the report leaves version hashes, ABI compatibility, and GSI runtime loading unknown. No edits were needed. No human validation was recorded.

**Next:** E130 compares the ELF version-record hashes for these six labels and finds no mismatch. Per-symbol compatibility and built-GSI loading remain unknown. See [E130](../evidence/2026-12-04-stock-gles-vendor-version-hash-screen.md).

# 2026-12-04: Entry 130: G010 stock vendor ELF version-record hash screen

**Goal:** G010 and G007, compare the two vendor libraries' version-needs hash fields with the matching direct-provider version definitions.

**Research question:** For the six version requirements in E129, do required and provided labels have equal ELF version-record hashes?

**Method:** Required exactly one ready ADB device and matched four E094 identity properties. Captured only the two vendor libraries to mode-0600 temporary files and fetched six E123-pinned stubs. Used a one-off Python standard-library ELF64 little-endian parser to follow `Verneed.vn_aux`/`Vernaux.vna_next` to required names and hashes, then `Verdef.vd_aux`/`Verdaux.vda_next` to each provider's primary name and hash. Compared `Vernaux.vna_name`/`vna_hash` with primary `Verdaux.vda_name`/`Verdef.vd_hash` and checked both values against the SysV ELF hash. Temporary files were removed. No binary was executed; parser code and raw record values were not retained.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141; GNU `readelf` 2.47.20260726; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. All eight `readelf` calls and six curl requests exited 0 with zero stderr bytes; the wrapper exited 0. No repository dependency changed.

**Observed:** All six requirements have a direct provider definition with the same version name and hash. The required and provider hash fields also match the computed SysV ELF hash of each label: 12 of 12 field checks pass. No provider or hash mismatch was found. E130 retains only aggregate counts.

**Inference:** These six version-record pairs are internally consistent by name and ELF hash. This does not establish per-symbol ABI compatibility, exact provider build identity or GSI runtime loading.

**Limitations:** The one-off parser is described in E130 but not retained as a reusable script. No individual versioned symbol relocations, generated linker namespaces, actual GSI providers or runtime loading were checked. E126's one GLES import name absent from the selected export union remains unmatched in this static metadata.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the `Vernaux` and primary `Verdaux` fields, offset-chain description, SysV ELF hash check, six-record arithmetic, and limits on per-symbol/GSI claims. It found no actionable issue. The reviewer can verify the documented method and aggregate arithmetic, but could not independently reproduce the checks because the one-off parser and raw record values were not retained. No edits were needed. No human validation was recorded.

**Next:** E132 and E133 complete the static GLES/vendor version-record hash comparisons and reusable-parser check. Further progress on GSI compatibility needs identified generated-image provider artifacts; until then, per-symbol compatibility and runtime loading remain unknown.

# 2026-12-04: Entry 131: G008 public firmware and toolchain search

**Goal:** G008, check whether public web material identifies the exact MLR-W09 firmware package or E107's original Clang archive.

**Research question:** Does an indexed public result connect firmware `4.3.0.118(C301E3R1P2)` to a downloadable MLR-W09 package or source revision, or identify the Clang archive by E107's recorded SHA-256?

**Method:** Ran the exact, combined, and Huawei-domain public search queries listed in [E131](../evidence/2026-12-04-g008-public-firmware-and-toolchain-search.md), then opened the Huawei support page and a public user-guide mirror. No package or binary was downloaded; no direct Huawei communication or device query/state change occurred.

**Tools:** Web search/open tool; service version not exposed. Accessed 2026-12-04.

**Observed:** The exact Clang SHA search had no indexed result. The Huawei support page text lists the PaperMatte MLR-W09 download entry but returns no firmware build or package locator. A non-Huawei-hosted user guide identifies MLR-W09 and `HarmonyOS 4.3_01`; it gives no `.118` build, CUST tuple, package digest, or source revision.

**Inference:** Public model-level material does not establish that the source archive or E117 candidate corresponds to the owner's exact build. This bounded search does not prove the package or hash is unavailable.

**Independent review:** A separate GPT-6-luna (max) reviewer found the scope and limits bounded, and flagged one uncited aside about unrelated search results. That aside was removed. No remaining actionable issue was found. No human validation was recorded.

**Unknown:** Exact firmware package identity and digest, firmware-to-source mapping, E107's original Clang archive, packaging input/format, and candidate bootability.

**Next:** E149 later resolves E107's local Clang archive identity. Keep the exact firmware package, source mapping, and packaging input unresolved. Require provenance and a digest before examining any package lead; do not execute it or send a candidate image to the device.

# 2026-12-04: Entry 132: G010 stock GLES version-record hash screen

**Goal:** G010 and G007, compare the stock GLES library's version-needs hashes with the selected Android 12 v31 provider-stub definitions.

**Research question:** For each version requirement in the captured `libGLES_v200.so`, does the matching pinned provider stub contain a same-named version definition with an equal ELF hash where that stub has version definitions?

**Method:** Required exactly one ready ADB device and matched the four E094 identity properties. Captured only `/vendor/lib64/egl/libGLES_v200.so` in process memory and required its size and SHA-256 to match E122. Fetched five pinned v31 stubs and required each SHA-256 to match E124. Parsed the ELF64 little-endian `Verneed`/`Vernaux` and `Verdef`/`Verdaux` records using the reusable parser in E132. No binary was executed and no raw file was saved.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The guarded wrapper and all five curl requests exited 0 with empty stderr. Eight synthetic tests passed with `python3 scripts/test_elf_version_records.py`; `python3 -m unittest scripts.test_elf_version_records` first failed to import under the repository's direct-script convention. No repository dependency changed.

**Observed:** The parser found seven version requirements. Five have same-name provider definitions with equal hashes in `libc.so`, `libdl.so`, `liblog.so`, and `libm.so`; the two `libnativewindow.so` requirements have no definition in the selected unversioned stub. The seven required hash fields and five available provider-definition hash fields match their SysV ELF hashes, 12/12. The initial parser assumed nonterminal `vn_next` links followed all `Vernaux` entries; a guarded sanitized boundary check found four counterexamples among five records. The parser was corrected to follow the top-level and auxiliary chains independently, and synthetic fixtures cover both layouts.

**Inference:** The selected v31 stubs provide version-record hash matches for the libc, libdl, liblog, and libm requirements. E124's nativewindow source map still identifies its two labels, but E132 does not infer binary version hashes from that source.

**Limitations:** This does not establish per-symbol version assignment or ABI compatibility, exact provider build identity, generated-GSI contents, linker namespaces, or runtime loading. E130's original vendor parser and raw values were unavailable; E132 did not claim to reproduce them.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the requirement/provider arithmetic, record/auxiliary chain handling, SysV hash fields, and per-symbol/runtime claim limits. It identified an untrusted-provider-path issue in the parser CLI; E134 records the fix and regression tests. A follow-up review confirmed the fix. No human validation was recorded.

**Next:** E133 reproduces E130 with the retained parser, and E134 hardens its provider-path handling. Further GSI compatibility work needs identified generated-image provider artifacts; keep per-symbol compatibility and runtime loading unknown.

# 2026-12-04: Entry 133: G010 stock vendor version-record hash reproducibility

**Goal:** G010 and G007, re-run E130's vendor version-record comparison with E132's retained parser.

**Research question:** Does the reusable parser reproduce E130's six matching vendor requirement/provider hashes and 12 SysV ELF-hash field checks on fresh guarded captures?

**Method:** Required exactly one ready ADB device and matched all four E094 identity properties before capture. Streamed only the two named `/vendor/lib64` vendor ELFs into process memory and required their sizes to match E126. Fetched the three required ARM64 LLNDK stubs (`libc.so`, `liblog.so`, `libm.so`) from the E123-pinned v31 commit and checked each against E124's SHA-256. Passed the in-memory inputs to E132's parser, retaining only aggregate counts. No raw binary was written to disk or executed; no device state changed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The guarded wrapper exited 0. Both ADB captures and all three curl requests exited 0 with empty stderr. No repository dependency changed.

**Observed:** The identity guard matched, both vendor capture sizes matched E126, and all three provider stubs matched E124's hashes. The reusable parser found six version requirements across the two vendor ELFs. All six have a unique same-name definition with an equal version hash in the corresponding provider; all 12 required/provider hash fields match the computed SysV ELF hash. It reported zero missing providers, missing definitions, ambiguous definitions, provider-hash mismatches, or SysV-hash mismatches. This reproduces E130's aggregate totals. E130's original vendor record values and target-file hashes were not retained, so this is not byte-for-byte comparison with its earlier inputs.

**Inference:** On fresh captures from the guarded target, E132's retained parser independently reproduces E130's six version-record matches and 12 hash-field checks.

**Limitations:** The comparison uses selected Android 12 v31 static stubs, not verified generated-GSI providers. It does not establish per-symbol version-index/relocation compatibility, exact provider build identity, symbol ABI compatibility, linker namespace membership, or runtime loading.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the E130/E133 arithmetic and the limits on compatibility/runtime claims. The provider-path finding was fixed and confirmed in follow-up review, documented in E134. No human validation was recorded.

**Next:** Keep per-symbol compatibility and built-GSI loading unknown. Return to G008's exact firmware/toolchain provenance only if a specific attributable source lead becomes available.

# 2026-12-04: Entry 134: G010 ELF parser path containment review

**Goal:** G010, address an untrusted provider-name path issue found in the independent review of E132's reusable ELF version-record parser.

**Research question:** Could an ELF-supplied version-needs library name make the CLI read a provider outside its selected directory or expose a local path in output?

**Method:** Applied the Luna max finding to the CLI and added synthetic regression fixtures. The parser rejects path separators, absolute and drive-relative names, and empty/dot names; provider paths are resolved and constrained to the selected directory before reading. No tablet query or private evidence access occurred.

**Tools:** Python 3.14.4 standard library; macOS 27.2.1. `python3 scripts/test_elf_version_records.py` ran 12 tests and exited 0. No repository dependency changed.

**Observed:** The 12-test suite includes four security regressions for traversal, absolute, drive-relative and symlink-escape paths. The CLI error output contains only fixed error codes; the regression tests confirm no temporary path is emitted. The initial Luna review confirmed E132/E133's result arithmetic; its follow-up confirmed the containment fix and reported no remaining code issue. E130/E132 next pointers now name the current open evidence boundary.

**Inference:** The CLI will not follow provider path inputs outside its selected provider directory through a `vn_file` name or symlink.

**Limitations:** This review does not validate every malformed ELF layout and does not add evidence about a generated GSI or device runtime.

**Independent review:** Separate GPT-6-luna (max) review and follow-up found and then confirmed the fix. No human validation was recorded.

**Next:** Use the parser only for bounded offline comparisons with pinned or otherwise identified provider inputs. Keep GSI runtime claims open pending generated-image artifacts.

# 2026-12-04: Entry 135: G008 AOSP Clang history access screen

**Goal:** G008, check whether AOSP's public prebuilt history lists an earlier `clang-r416183b1` archive snapshot that can be checked against E107's digest.

**Research question:** Does the official Android 12 release-branch history for the `clang-r416183b1` directory expose a candidate archive revision?

**Method:** Read the public Git ref and requested Gitiles JSON path history through a browser open and curl using the literal `+log` URL and its `%2Blog` encoded form. No archive or binary was downloaded or executed. No device query or Huawei contact occurred.

**Tools:** Git 2.54.0; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1.

**Observed:** `git ls-remote` exited 0 and returned Android 12 release-branch commit `3f17560d9bd078537f29294c2bcf80b591821a09`, the same moving-branch commit E117 recorded. Both Gitiles path-history forms returned HTTP 401 with 56-byte bodies; the final status-reporting curl wrappers exited 0 with zero stderr bytes. A browser open reported the encoded URL as inaccessible. An initial `curl -fsSL` request ended with exit 56; forcing HTTP/1.1 exposed the 401 response. The response body was not retained.

**Inference:** This source path and Git ref did not provide older revisions for comparison. E117's current branch-tip and pinned archives remain distinct from E107's recorded archive digest; no new archive candidate was identified.

**Limitations:** The result covers the branch ref and two history URL forms only. It does not show that older objects or other public mirrors are unavailable. E149 later recovers a local archive matching E107's digest, but this screen did not identify its public source history.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the history URL forms, 401 results, and bounded conclusion. It confirmed that E117's moving-branch archive and pinned build archive are distinguished. No edits were needed. No human validation was recorded.

**Next:** E149 later recovers E107's exact archive locally. Keep the public source-history link and firmware mapping unresolved; continue only if a verifiable exact-model source-to-firmware record becomes available, and keep the candidate off the tablet.

# 2026-12-04: Entry 136: G008 Clang manifest revision screen

**Goal:** G008, determine whether E117's pinned AOSP Clang manifest identifies E107's original compiler archive.

**Research question:** Does the prebuilt-repository revision named in `manifest_7485623.xml` expose the same `clang-r416183b1` tree or verify E107's recorded archive digest?

**Method:** Retrieved the pinned Gitiles manifest as base64 text, parsed its prebuilt and LLVM revisions, compared the prebuilt revision with the public `llvm-r416183` Git ref, and inspected Gitiles root/subtree JSON plus `manifest_7211189.xml` metadata at that revision. Queried the public branch and tag refs containing `416183`. No archive was retrieved; no binary was executed; no device or Huawei endpoint was contacted.

**Tools:** Git 2.54.0; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1.

**Observed:** The E117 manifest pins prebuilt commit `17820b0a70527ef1cd46fe7fb12451b3816a0246` and LLVM commit `c935d99d7cf2016289302412d708641d52d2f7ee`; the official `llvm-r416183` ref resolves to the same prebuilt commit. Its root lists `clang-r416183`, not `clang-r416183b1`; the `clang-r416183` tree ID `cebd4ce4ee2334c11072506e9211a3f4a62ed624` differs from E117's pinned `clang-r416183b1` tree ID `17266c320961f151d880715c07ef963aa2e0b572`. The earlier `manifest_7211189.xml` names the same LLVM commit but a different prebuilt revision. The advertised branch/tag query returned only `refs/heads/llvm-r416183`, with no `r416183b1`-named ref. The first Python `urllib` attempt returned `URLError` without more detail. A Gitiles page-format manifest request returned HTTP 200 with HTML and failed XML parsing; the `?format=TEXT` request returned parseable base64 XML.

**Inference:** The manifest records an official source-control association but does not verify E107's original archive bytes. The firmware-to-source mapping and Huawei packaging input remain unknown.

**Limitations:** The Gitiles history route remains inaccessible as recorded in E135. This screen did not retrieve or inspect any compiler archive, and tree IDs do not establish E107's archive SHA-256.

**Independent review:** A separate GPT-6-luna (max) reviewer independently fetched both manifests and the Gitiles JSON, confirmed the revision and tree-ID comparisons, and found no privacy issue or overclaim. It noted the journal entry was missing at review time and that the scope said one ref query although two were documented. This entry was appended and the scope was corrected. No human validation has been recorded.

**Next:** E149 later recovers the exact local Clang archive and confirms compiler-tree equivalence. Keep the firmware mapping and packaging input unknown; continue only if an exact-model source-to-firmware record appears, and keep the candidate off the tablet. See [E136](../evidence/2026-12-04-g008-clang-manifest-revision-screen.md) and [E149](../evidence/2026-12-04-g008-original-clang-archive-recovery.md).

# 2026-12-04: Entry 137: G012 Anatel listing SSO redirect screen

**Goal:** G012, determine whether the Anatel homologation route exposes the MLR-W09 certification record or redirects to sign-in before a search.

**Research question:** Does the official Mosaico listing URL return its public listing page when requested without credentials and without following redirects?

**Method:** Made one GET to the listing URL with redirect following disabled, no query parameters, and no credentials. Retained only the response status and sanitized redirect host/path. Read the official Anatel service page and checked a search-result lead for the official Ato 3939 page; no login, form submission, or contact occurred.

**Tools:** curl 8.7.1; Python 3.14.4 standard library; browser-backed web search/open (version not exposed); macOS 27.2.1.

**Observed:** The no-follow GET exited 0 with zero stderr bytes and returned HTTP 302 to `sso.cloudinfra.anatel.gov.br/realms/internet/protocol/openid-connect/auth`; redirect query values were not retained. No MLR-W09 listing or report was returned. E119's prior redirect-following request ended at a generic sign-in page but did not capture the redirect destination.

**External:** The official Anatel homologation-service page, last modified 2026-09-29 at access, points applicants to CERTIFICA and states that the submission service requires a GOV.BR Prata or Ouro account. This describes the service workflow and does not establish the access policy for the separate public listing. A search result from the official Ato 3939 page mentioned temporary public-visibility restrictions for certain reports, but the browser open failed and direct curl returned HTTP 404 with a 41,226-byte response. Follow-up exact-phrase searches on the official legal domain returned no results; this unverified search-result text was not applied to the MLR-W09 report.

**Inference:** This request confirms the redirect behavior for the listing URL at capture time. It does not establish that the MLR-W09 record or report is absent from every unauthenticated source.

**Unknown:** Whether an independent official unauthenticated route exposes the conformity report, whether that report is temporarily restricted, and whether it identifies any radio component.

**Not tested:** Following the SSO redirect, signing in, submitting the homologation number, or opening report attachments.

**Independent review:** A separate GPT-6-luna (max) reviewer found no actionable issue. It confirmed the no-follow redirect and sanitized host/path, the scope of the GOV.BR requirement, and that the unverified Ato 3939 search result was not applied to the report. No human validation has been recorded.

**Next:** Do not sign in. Revisit only if the report appears on an independent official unauthenticated source or exact-model firmware/device-tree evidence becomes available. See [E137](../evidence/2026-12-04-anatel-sso-redirect-screen.md).

# 2026-12-04: Entry 138: Android 12 GSI CI status revalidation

**Goal:** G010, recheck the official Android 12 GSI CI index for the signed compliance target.

**Research question:** Has the public `aosp-android12-gsi` branch status changed since E058's previous-day capture?

**Method:** Requested the official `last-build-id` and `status.json` endpoints with read-only curl GETs and parsed their JSON in memory. The browser open tool could not access either URL; no artifact request or device query followed because the status was unchanged.

**Tools:** curl 8.7.1; Python 3.14.4 standard library; browser-backed open tool (version not exposed); macOS 27.2.1.

**Observed:** Both GETs returned HTTP 200, exited 0, and had zero stderr bytes. The `last-build-id` response was 28 bytes and remained `17038929`; `status.json` was 2,057 bytes with the same eight targets as E058. Neither `gsi_arm64-user` nor `gsi_arm64-userdebug` appeared.

**Inference:** This refresh found no new signed-target artifact lead. The public index still does not establish artifact or manifest absence through other paths or older builds.

**Limitations:** E058's previously checked artifact routes were not repeated. The separate `aosp_arm64-exp` app-testing image does not resolve the signed compliance target.

**Independent review:** A separate GPT-6-luna (max) reviewer independently requested both metadata URLs and confirmed HTTP 200, unchanged build ID `17038929`, and the same eight targets with neither queried GSI target present. It found no privacy or claim-boundary issue. No human validation has been recorded.

**Next:** Keep the signed target and final manifest unknown. Recheck artifact routes only if the public CI status changes or a new official build ID provides a candidate. See [E138](../evidence/2026-12-04-android12-gsi-ci-status-revalidation.md).

# 2026-12-04: Entry 139: Android 12 GSI release-page revalidation

**Goal:** G010, recheck the official Android 12 GSI release page for a signed compliance image.

**Research question:** Does the current Android Developers GSI release page publish `gsi_arm64-user`, or only the app-testing archive?

**Method:** Opened the current Android Developers GSI release page and AOSP GSI compliance guidance in the browser tool, inspected the Android 12 section, and searched the release page for `gsi_arm64-user`. No archive was requested or downloaded.

**Tools:** Browser-backed web open/find (version not exposed).

**Observed:** The Android 12 section remains dated 2022-07-06, build `SQ3A.220705.003.A1`; it lists `aosp_arm64-exp` for ARM64 with the E065 SHA-256, plus ARM64+GMS and x86_64 entries. The current page-wide search found no `gsi_arm64-user` text. The separate AOSP GSI guidance continues to name signed `gsi_$arch-user` as the Android 12 compliance target, which for ARM64 is `gsi_arm64-user`.

**Inference:** The current developer release page still lists the app-testing image, not the signed compliance target. This page-only check does not establish availability through CI, an older build, or another public artifact route.

**Limitations:** No archive or image was downloaded. E138 separately records the current Android 12 GSI CI status, which still lacks the signed target.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the Android 12 release entry and checksum, the no-match text search, and the AOSP guidance's signed-target distinction. It found no actionable issue and confirmed the page-only limits. No human validation has been recorded.

**Next:** Keep the developer archive separate from the compliance target. Revisit compliance artifacts only if an official CI status/build ID or release-page entry changes. See [E139](../evidence/2026-12-04-android12-gsi-release-page-revalidation.md).

# 2026-12-04: Entry 140: G008 archive binary-marker and kernel helper screen

**Goal:** G008, extend the Huawei source archive scan to NUL-containing member data and the kernel image helper.

**Research question:** Do binary member strings or `kernel/tools/pack_kernerimage_cmd.sh` identify firmware `4.3.0.118(C301E3R1P2)` or connect E107's `Image.lz4` to the archive's packaging command?

**Method:** Re-read the official MLR-W09 portal row and streamed its HTTPS archive through curl into a temporary file. Required the 612,454,394-byte size and SHA-256 to match E085 before scanning every regular tar member's bytes in 1 MiB chunks for case-insensitive ASCII markers. Read the helper and bundled `mkbootimg` metadata from a scoped local archive copy whose size and SHA matched E085. No member was extracted to a persistent path. No scripts or binaries ran; no device was queried. Temporary copies created for this work were removed.

**Tools:** curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1. The archive member inspection used `tarfile` and `hashlib`; no repository dependency changed.

**Observed:** The portal query returned exactly one `MLR-W09_ HarmonyOS4.3.0` row. The download resolved to `download-c1.huawei.com`, returned HTTP 200 and zero curl stderr bytes, and matched E085's complete size and SHA-256. The scan read 169,147 members, 154,251 regular files, and 2,048,141,366 decompressed bytes. It classified 1,992 files as NUL-containing, matching E118. Exact `.118` and `C301E3R1P2` byte strings were absent from all regular members. `Image.lz4`, `KBUILD_IMAGE`, `boot.img` and `vendor_boot.img` had zero NUL-containing member matches. Generic `mkbootimg` occurred in one NUL-containing member and 4 no-NUL members; `ramdisk` occurred in 14 NUL-containing members and 542 no-NUL members.

The hash-verified `kernel/tools/pack_kernerimage_cmd.sh` (410 bytes, mode 0755) calls `./mkbootimg` with header parameters and `--output kernel.img`. It has no `--kernel <file>` or `--ramdisk <file>` argument and contains no `Image.lz4`, `.118`, or CUST marker. The adjacent `kernel/tools/mkbootimg` is a 14,030,447-byte ELF member marked mode 0755; neither file was executed. A case-insensitive static scan of printable ASCII strings of at least four bytes in that ELF found no literal `--kernel`, `--ramdisk`, `--output`, `kernel.img`, `ramdisk.img`, or `Image`. The selected strings yielded no option- or input-name clue and do not establish the ELF's complete argument handling or defaults.

**Inference:** The archive contains a general kernel image helper, but its command does not connect an input image to E107's candidate. This adds no exact firmware mapping or verified packaging input. The archive scan is broader than E118's text-only scan but remains a literal-string screen.

**Failures and corrections:** A first archive request returned HTTP 200 but curl exited 28 at the 300-second limit after 552,022,016 bytes; the partial file was removed and no result was accepted. The next full scan matched E085 but an aggregation bug left per-marker counts at zero; those counts were discarded. The corrected scan completed with the results above. A later helper re-fetch was interrupted before member inspection after I suspected, without verification, that reopening a stream-mode tar member would fail; its partial file was removed. A scoped local search then found exact-hash archive copies, and the final helper inspection read the verified archive members once and reproduced the recorded helper SHA-256.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the archive count arithmetic, E085 size/SHA provenance, marker-count scope, and the helper's explicit arguments. It asked the summaries to name the exact scanned strings; README, `docs/sources.md`, and `docs/roadmap.md` were updated, and the reviewer confirmed that correction. A follow-up review confirmed the hash-verified ELF scan and six selected printable-string searches. It flagged the phrase "no usage clue" as broader than the selected literals supported; E140 and Entry 140 now limit the conclusion to those strings, and the reviewer confirmed the correction. No privacy or remaining claim-boundary issue was identified. No human validation has been recorded.

**Next:** Keep the source-to-firmware mapping and package input unknown. A reviewed exact-model build record or a verifiable firmware package is still needed before claiming that Huawei consumes E107's candidate. Keep the candidate off the tablet. See [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md).

# 2026-12-04: Entry 141: G008 embedded mkbootimg source and helper input screen

**Goal:** G008, determine whether the bundled `mkbootimg` implementation explains the kernel helper's missing inputs.

**Research question:** Does the hash-verified `mkbootimg` ELF contain source for its CLI, and does that code accept the arguments in `pack_kernerimage_cmd.sh`?

**Method:** Reused a local Huawei archive copy only after verifying E085's full size and SHA-256. Rechecked the ELF and helper member hashes from E140, materialized only the ELF temporarily outside the repository, and used file/ELF tools plus REA `open_binary` for static metadata. Read the appended ZIP and selected Python files in memory, verified its entry CRCs, parsed the wrapper and `mkbootimg.py` with Python AST, and tokenized the helper without evaluating shell expansions. Removed the temporary ELF after checking its identity. No binary or script ran, and no device was queried.

**Tools:** macOS 27.2.1; Python 3.14.4 standard library (`ast`, `hashlib`, `io`, `shlex`, `tarfile`, `zipfile`); Git 2.54.0 (Apple Git-157); `file` 5.41; Apple LLVM `objdump` 21.0.0; REA 7.0.0. `readelf` was not available; `objdump` provided ELF metadata. REA reported all four native providers unavailable, so no disassembly was performed.

**Observed:** The archive and ELF member match E085/E140. The x86-64 ELF contains an appended ZIP with 663 Python entries and 11,315,389 uncompressed bytes; `zipfile.testzip()` found no damaged entry. Its 386-byte `__main__.py` hash is `ac7ba461178a486e72130d501bc022b854c749f14df5857fba617191620a65e2`; AST parsing shows the wrapper calls `runpy._run_module_as_main("mkbootimg", alter_argv=False)`. The bundled 27,033-byte `mkbootimg.py` hash is `2a8d05d34110f66c463668f43fc812ce2e46e66459c347eaadb080271df69aa8`.

On 2026-12-04, Git fetched the official AOSP `mkbootimg.py` at tag `android-12.0.0_r1` (commit `d99e2a8144e4dfaff4d228481dc3a2fb14a4040e`) and branch `android12-release` (commit `865de6aa00d3e8523e832747921fb86f387e1954`). Both files were 27,033 bytes and had the same SHA-256 as the embedded source. The temporary repository was removed; no downloaded source was retained.

The retrieval used Python 3.14.4 to create a temporary Git repository, fetch each exact ref with `git -c http.sslVerify=true -C <tmp>/repo fetch --quiet --depth=1 https://android.googlesource.com/platform/system/tools/mkbootimg.git <ref>`, resolve `FETCH_HEAD`, and capture `git show FETCH_HEAD:mkbootimg.py` for an in-memory SHA-256 calculation. The wrapper exited 0; its sanitized output recorded the expected commit IDs, 27,033-byte lengths and matching hashes; stderr was empty. An earlier Python `urllib` request failed certificate verification, and TLS verification was not bypassed.

In that source, `--kernel`, `--ramdisk`, and `--dtb` are optional and have no configured default path; `--header_version` defaults to 0. The tokenized literal helper text contains `--header_version 2` and `--output kernel.img`, with no literal `--kernel`, `--ramdisk`, or `--dtb` option. Shell expansions were not evaluated. The source maps missing inputs to size zero and skips writing absent file data. For header versions above 1, `write_header` raises `ValueError("DTB image must not be empty.")` when the DTB size is zero.

**Inference:** The embedded `mkbootimg.py` is byte-identical to the inspected AOSP Android 12 release sources. That source match does not establish when or how Huawei incorporated it. The appended ZIP's `__main__.py` calls `runpy._run_module_as_main("mkbootimg", ...)`, but this inspection did not establish that the ELF bootstrap dispatches to that ZIP. If the embedded module is used with the literal helper options and no shell expansion adds arguments, its version-2 path predicts an exception at the non-empty-DTB check before image assembly completes. The literal helper text also contains no kernel input and does not document a path to E107's `Image.lz4`. This is a possible mismatch in the embedded files, not an established runtime failure or firmware packaging path.

**Unknown:** Whether the ELF bootstrap dispatches to the appended ZIP, whether shell expansion supplies arguments, whether Huawei uses this helper or supplies inputs elsewhere, the exact `.118` source mapping and packaging input, E107's original Clang archive, and candidate bootability.

**Limitations:** Static source inspection is not execution. REA identified the ELF but no disassembler provider was configured. The ZIP entrypoint does not prove ELF bootstrap dispatch, and the helper's effective argv after shell expansion remains unknown. The ZIP CRC check is not a signature check. No image was created.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the archive/ELF hashes, ZIP CRC results, Python source hashes, and the source-level DTB guard. It requested that the possible error remain conditional on ELF bootstrap dispatch and unsupplied shell expansions; E141 and its summaries now preserve those limits. It also requested that `file` appear in the Tools list; the recorded version is 5.41. After the AOSP comparison was added, the reviewer independently fetched both pinned Gitiles files over TLS, confirmed HTTP 200, the commit IDs, byte lengths and hashes, and found the command/failure record and claim boundaries consistent. It found no privacy issue or remaining actionable correction. No human validation has been recorded.

**Sources:** [Official AOSP Android 12 release tag source, commit `d99e2a8144e4dfaff4d228481dc3a2fb14a4040e`](https://android.googlesource.com/platform/system/tools/mkbootimg/+/d99e2a8144e4dfaff4d228481dc3a2fb14a4040e/mkbootimg.py) and [official `android12-release` branch source, commit `865de6aa00d3e8523e832747921fb86f387e1954`](https://android.googlesource.com/platform/system/tools/mkbootimg/+/865de6aa00d3e8523e832747921fb86f387e1954/mkbootimg.py), accessed 2026-12-04; [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E107](../evidence/2026-12-03-kernel-build-result.md), and [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md).

**Next:** Keep the helper output off the device and do not treat this command as a packaging recipe. Resume G008 only with a verifiable exact-model firmware/build mapping or reviewed packaging input. See [E141](../evidence/2026-12-04-g008-embedded-mkbootimg-source-screen.md).

# 2026-12-04: Entry 142: G012 Anatel certification-document visibility screen

**Goal:** G012, determine whether official Anatel sources expose MLR-W09 conformity attachments without authentication.

**Research question:** Does the current Anatel products dashboard or certification system provide an unauthenticated route to the target's conformity report, and what does Anatel's certificate procedure say about document visibility?

**Method:** Read the official Anatel product dashboard and Ato 4084. Fetched the dashboard's static HTML with curl and scanned only its link-like elements in memory for attachment paths. Made a separate no-follow GET to the official certification-system root referenced by the dashboard. Re-fetched the official certified-products archive, checked it against E115's size/SHA-256, and parsed only its model row's date-related fields. Reused E137's direct Mosaico-route result rather than resubmitting the product number. No JavaScript, Qlik request, form, authentication, or device query was used.

**Tools:** Browser-backed web search/open (version not exposed); curl 8.7.1 / libcurl 8.7.1 using SecureTransport and LibreSSL 3.3.6; Python 3.14.4 standard library; macOS 27.2.1.

**Observed:** The official dashboard says its product view includes type, model, manufacturer, homologation number, CCT number, and validity, and points to Anatel's certification system for more detail. Its static HTML returned HTTP 200; the primary body was 85,437 bytes and the independent review capture was 85,357 bytes. Both captures yielded the same 457 link-like values and four unrelated attachment-pattern path matches. JavaScript was not executed. E142's no-follow GET to the certification-system root returned HTTP 302 with `Location` at the Mosaico public listing path; E137's separate no-follow GET to that listing returned HTTP 302 with `Location` at Anatel's SSO. Neither redirect was followed.

The current Anatel certified-products archive matched E115's 8,057,795-byte size and SHA-256 `56bae3ffff56c5b128c3fbaed2f11f1c0c4899e36449f2307fcb85f4c5101374`. Its CSV has 21 columns and 191,702 rows; the one MLR-W09 row records CCT date 2026-04-01, homologation date 2026-04-06, and validity date 2028-04-01. As of 2026-12-04, the two issue/homologation dates are 247 and 242 days old. A bounded search of column names found no attachment/access fields containing `anex`, `document`, `arquivo`, `relat`, `url`, `link`, `visib`, `restri`, or `attachment`; differently named fields are not excluded.

**External:** Ato 4084 section 5.2 says the OCD registers the CCT and other process documents in the Anatel certification/homologation system. Section 7.4 provides for public disclosure of process documents except legal exclusions. Section 7.4.1 allows a one-time restriction of test reports, product photos, manuals, and Anatel seals for up to 120 days when a reason is declared; after that, those documents become public. At capture, the official page marked Ato 4084 `AtoVigente`.

**Inference:** Treating the two slash-formatted dates as DD/MM/YYYY, consistent with the Brazilian source and the same row's ISO-formatted validity date, gives elapsed intervals of 247 days from the CCT date and 242 days from the homologation date to capture. Anatel's general rule supports public visibility of certificate-process documents while allowing a bounded temporary restriction for specified attachment types. Although both recorded dates precede capture by more than 120 days, Ato 4084's inspected clause does not state when the restriction clock begins; the dataset gives no restriction-date/status field matching the screened terms, and legal exemptions remain possible. The dates do not prove expiration. The tested system-root and listing URLs each returned a redirect without following it. The bounded column-name search found no attachment/access field using its selected terms, but does not exclude differently named fields.

**Unknown:** Target attachment existence/ID/content, any temporary restriction request or start date, any legal exemption, and whether another official unauthenticated route exposes the record. The dates narrow the timeline but do not establish the restriction state.

**Exploratory lead:** A separate GPT-6-luna (max) pass reported a generic Anatel public download path returned a PDF for an unrelated block-licensing manual, while HEAD returned 401. No stable landing page or mapping to the target was available; this was not reproduced and no attachment ID was retained or guessed. It is not evidence of target access.

**Limitations and not tested:** The dashboard's JavaScript/Qlik data and export were not queried. Redirects were not followed. No login, form submission, document download, guessed ID, or device operation occurred.

**Independent review:** A separate GPT-6-luna (max) reviewer reproduced the dashboard link scan and both redirect results, confirmed the Ato 4084 and dashboard claims, and found no privacy/scope issue. It observed a different dashboard body length in its capture; the report records both values and does not rely on the length. In a follow-up, it re-fetched the certified-products archive and confirmed its SHA-256 matches E115, interpreted the slash-formatted dates as DD/MM/YYYY using the Brazilian source and same-row ISO validity date, and verified the 247/242-day arithmetic to the 2026-12-04 capture date. It found no date, privacy, or scope issue; README wording was updated to state that the redirects came from separate no-follow requests.

**Sources:** [Anatel Consulta de Produtos dashboard](https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos), [Ato 4084](https://informacoes.anatel.gov.br/legislacao/atos-de-certificacao-de-produtos/2020/1447-ato-4084), and [Sistema de Certificação e Homologação](https://sistemas.anatel.gov.br/sch/), accessed 2026-12-04; [E115](../evidence/2026-12-03-mlr-w09-radio-certification-screen.md), [E137](../evidence/2026-12-04-anatel-sso-redirect-screen.md), and [E142](../evidence/2026-12-04-anatel-certificate-document-visibility-screen.md).

**Next:** Keep G012 unresolved until an official public source exposes the target attachment ID or the listing works without authentication. Do not guess IDs or repeat denied device reads. See [E142](../evidence/2026-12-04-anatel-certificate-document-visibility-screen.md).

# 2026-12-04: Entry 143: G008 packaging-helper call-site reference screen

**Goal:** G008, determine whether Huawei's public MLR-W09 source archive textually connects the kernel image helper to a build caller.

**Research question:** Does any direct regular-file member in the E085 hash-verified archive contain `pack_kernerimage_cmd.sh`, or name the helper's declared `kernel.img` output outside the helper itself?

**Method:** Reused a local archive copy only after checking its full byte count and SHA-256 against E085. Opened the gzip tar stream read-only and searched every regular member's direct contents in two passes for `pack_kernerimage_cmd.sh` and `kernel.img` as case-insensitive ASCII substrings, using 1 MiB chunks with 22-byte and 9-byte overlap respectively. No member was extracted and no code, binary, device, or network operation was used.

**Tools:** Python 3.14.4 standard library (`hashlib`, `pathlib`, `tarfile`); macOS 27.2.1.

**Observed:** The archive was 612,454,394 bytes with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`, matching E085. Each scan read 154,251 regular files and 2,048,141,366 decompressed bytes; 1,992 contained NUL bytes. No member content contained the helper filename. The `kernel.img` output name occurred in one member, the helper itself, and in no other member.

**Inference:** No direct literal filename reference or outside-helper reference to `kernel.img` was found in the exact archive's member contents. This does not establish that Huawei does not invoke the helper: invocation may be generated, indirect, external to the archive, or performed by another packaging system. The helper's effective arguments, exact firmware mapping, packaging input, and bootability remain unknown.

**Limitations and not tested:** The scan did not decompress nested archives, run generated build logic, trace shell expansion, inspect external packaging systems, execute code, assemble images, or query the device. A zero-match result does not prove the helper is unused.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the E085 size/hash match, archive counts, overlap lengths, and both match counts: zero helper-filename hits and one `kernel.img` hit in the helper, with no outside-helper hit. It found no privacy issue and asked README and roadmap to specify that the scan covered regular-file members; those summaries were corrected and confirmed in a follow-up. It also reviewed the `kernel.img` addition and found no actionable issue. No human validation has been recorded.

**Sources:** [E019](../evidence/2026-12-02-huawei-mlr-w09-source-listing.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md), [E141](../evidence/2026-12-04-g008-embedded-mkbootimg-source-screen.md), and [E143](../evidence/2026-12-04-g008-helper-callsite-screen.md).

**Next:** Keep G008's caller relation and exact packaging input unresolved. Do not run the helper or bundled tool, package the candidate, or send it to the tablet without a verified source/firmware mapping and reviewed packaging inputs.

# 2026-12-04: Entry 144: G012 Anatel dashboard static-source screen

**Goal:** G012, check whether public Anatel dashboard source reveals a static data or export route.

**Research question:** Do the dashboard's inline scripts or first-party `custom-portal.js` reveal a Qlik app/data endpoint or export mechanism in a bounded scan?

**Method:** Made read-only HTTPS GETs to the official dashboard and same-host portal script using `curl -q -sS --max-time 30 -w 'HTTP_STATUS:%{http_code}' <URL>` with curl 8.7.1/libcurl 8.7.1; `-q` was first to disable curl configuration loading. Default TLS verification remained enabled and redirects were not followed. Python 3.14.4 standard-library `HTMLParser` isolated the dashboard's five inline blocks and parsed the first-party script. The script path came from the dashboard's reference; its cache-busting query was omitted. No response body was retained. macOS 27.2.1.

**Observed:** The final config-disabled dashboard capture returned HTTP 200, 85,437 bytes, SHA-256 `8788ecc610f387f9a5cd3b95d4fe63c33b95e6a17e909ab57f3543dc4b3672e9`; 13 script references, five inline blocks, one unsubmitted form, zero iframes, and five inputs were parsed. Three same-host script references contain `qlik` in their paths. The selected `qlik`, `openapp`, `websocket`, `engine`, `export`, `download`, `csv`, and `api` markers each occurred zero times across the five inline blocks. `custom-portal.js` returned HTTP 200, 4,457 bytes, SHA-256 `461c0061d15e47c3469b336233fd18efcf699eb1c3b3897b1f437e6699edf315`; selected Qlik, request, and export-call markers occurred zero times, while `download` occurred twice in generic “Dados Brutos” menu-label code.

**Inference:** The inspected static sources did not expose a Qlik app/data endpoint through the selected markers. The three generic Qlik script references do not identify an app or establish runtime behavior.

**Unknown:** Live app configuration/data requests, an export route, and the target report or attachment ID remain unknown.

**Failures and corrections:** The first response wrapper failed to parse the HTTP trailer because its delimiter was escaped incorrectly; no result from that attempt was used. A full-document marker count was discarded because it included script references and markup; only the inline-block-specific count from the consolidated capture is retained. The final replay used `curl -q` to exclude curl configuration. My earlier captures measured 85,435 and 85,437 bytes; the independent review capture measured 85,436 bytes. Their hashes differed, and their raw bodies were not retained, so the changed bytes are unknown.

**Limitations:** Linked Qlik scripts were not fetched or executed; no browser runtime, export, form submission, login, or device query was used.

**Independent review:** A separate GPT-6-luna (max) reviewer repeated the zero-parameter request with curl configuration disabled and reproduced HTTP 403, 417 response bytes, zero forms/inputs, and no `MLR-W09` literal. Its response hash differed from this capture, so the report treats the hash as capture-specific and makes no claim about record existence. The reviewer confirmed the FCC order citation and found no privacy, bypass, form-submission, or device-interaction issue. No human validation has been recorded.

**Sources:** [E144](../evidence/2026-12-04-anatel-dashboard-static-source-screen.md), [E142](../evidence/2026-12-04-anatel-certificate-document-visibility-screen.md), [Anatel dashboard](https://informacoes.anatel.gov.br/paineis/certificacao-de-produtos/consulta-de-produtos), accessed 2026-12-04.

**Next:** Keep G012 unresolved until an official route exposes the target record or attachment. Do not infer a runtime path from generic script references.

# 2026-12-04: Entry 145: G012 FCC EAS endpoint access screen

**Goal:** G012, check a public FCC certification-record route without submitting a model query.

**Research question:** Does a zero-parameter GET to the official FCC EAS generic-search URL return a public search page?

**Method:** Sent a read-only GET using `curl -q -sS --max-time 30 -w 'HTTP_STATUS:%{http_code}'` with curl 8.7.1/libcurl 8.7.1; `-q` was first to disable curl configuration loading. Default TLS verification remained enabled, with no redirects, query parameters, cookies, or credentials supplied. Parsed the response in memory with Python 3.14.4 standard-library `HTMLParser`; no response body was retained. macOS 27.2.1. The official FCC-domain search index exposed FCC 15-92 page 4 while the browser open tool could not retrieve the PDF directly. This config-disabled replay supersedes the initial request, whose curl invocation did not disable configuration-file loading.

**External:** FCC 15-92 paragraph 6 and footnote 12 say that certified equipment is listed in a Commission database containing applications, test reports, and other material, and identify the EAS generic-search endpoint.

**Observed:** The config-disabled zero-parameter GET returned HTTP 403, 417 response bytes, and no stderr. The response had zero forms, zero input elements, and no literal `MLR-W09`; its SHA-256 was `020d23a3eee745ad96c3c1113da9c4648b5336c921305d6282fd8c2b3b3c5d33`. An earlier request also returned HTTP 403 and 417 bytes but had a different hash; its body was not retained, so the difference is unknown.

**Inference:** This request was denied before a public search form was available. It says nothing about whether a record exists for MLR-W09.

**Unknown:** MLR-W09's FCC ID and any corresponding FCC record remain unknown.

**Limitations:** No model search, form submission, alternate route, credential use, or bypass was attempted. The EAS denial applies only to this zero-parameter request.

**Independent review:** A separate GPT-6-luna (max) reviewer repeated the zero-parameter request with curl configuration disabled and reproduced the HTTP 403, 417-byte response, zero form/input counts, and absence of the model literal. Its response hash differed, which the evidence records as capture-specific. It confirmed that the FCC order supports the endpoint description and that the denial does not establish record presence. No privacy or scope issue was identified. No human validation has been recorded.

**Sources:** [E145](../evidence/2026-12-04-fcc-eas-endpoint-access-screen.md), [FCC 15-92, page 4](https://docs.fcc.gov/public/attachments/FCC-15-92A1.pdf#page=4), [FCC EAS generic search](https://apps.fcc.gov/oetcf/eas/reports/GenericSearch.cfm), accessed 2026-12-04; [E115](../evidence/2026-12-03-mlr-w09-radio-certification-screen.md).

**Next:** Keep G012 unresolved. Do not infer record absence from HTTP 403.

# 2026-12-04: Entry 146: G008 one-level nested archive marker screen

**Goal:** G008, check whether first-level nested packages in Huawei's official MLR-W09 source archive contain a helper caller, kernel output reference, or exact firmware identifier.

**Research question:** Do recognized nested containers and compressed payloads contain `pack_kernerimage_cmd.sh`, `kernel.img`, `4.3.0.118`, or `C301E3R1P2` in their child member names or directly scanned contents?

**Method:** Re-verified the archive's size and SHA-256 against E085, streamed the gzip tar, and scanned first-level ZIP/TAR child names and contents, decompressed gzip/bzip2/xz payloads once, and searched ar candidates as raw bytes. The scan used Python 3.14.4 standard-library modules, 1 MiB chunks with needle-length overlap, 64 MiB per-container input, 128 MiB per child file, 256 MiB per container, 3 GiB total content, and a 300,000-entry ZIP cap. No files were extracted to disk or executed. macOS 27.2.1.

**Observed:** The 612,454,394-byte archive and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8` match E085. The inventory identified 763 recognized archive/compressed candidates (10 ar, 393 bzip2, 234 gzip, six tar, 20 xz, 100 ZIP), totaling 211,466,827 bytes. They were under `external` (747) or `vendor` (16). Two other `.zip`-named members were zero-byte files and had no signature.

The final scan parsed 100 ZIP and 287 TAR containers, decompressed 366 raw compressed payloads, and searched ten ar candidates as raw bytes. It scanned 13,106 nested TAR members and 44,711 nested ZIP members; 57,814 child files were scanned. Three oversized exFAT test-image members were skipped: declared sizes 2,199,023,910,912, 1,073,741,824, and 268,435,456 bytes. It scanned 872,735,132 child/payload bytes and 575,582 ar bytes, 873,310,714 total; no archive parsing errors or global cap hits occurred. None of the four selected markers occurred in scanned names or content.

**Inference:** No literal helper, output-name, or exact firmware marker was found in the scanned first-level containers and payloads. This does not establish that Huawei does not invoke the helper or package the candidate through generated, indirect, deeper, external, or otherwise uninspected mechanisms.

**Unknown:** The three skipped test-image contents, deeper/undetected containers, exact `.118` source mapping, helper caller/effective arguments, packaging input, and E107 bootability remain unknown.

**Failures and corrections:** The first inventory summary raised a formatting `TypeError` after the archive candidate counts had printed; the inventory was rerun with corrected sorting. A first scan's 16 MiB ZIP bound excluded a 48,245,785-byte compiler JAR and its 64 MiB file bound skipped the three large exFAT images. The ZIP bound was raised to 64 MiB and the file bound to 128 MiB; the scan was repeated and included the JAR, leaving only the three oversized test images unscanned.

**Independent review:** A separate GPT-6-luna (max) reviewer independently verified the E085 archive size/SHA and reproduced the candidate format counts, archive/member counts, byte arithmetic, three skipped image sizes, and zero-hit result using an in-memory bounded scan. Its initial ZIP-magic reconstruction was discarded after it omitted raw TAR candidates; the corrected pass matched the recorded counts. It found no privacy, scope, or link issue. No human validation has been recorded.

**Sources:** [E146](../evidence/2026-12-04-g008-nested-archive-marker-screen.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E143](../evidence/2026-12-04-g008-helper-callsite-screen.md), and [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md).

**Next:** Keep G008's packaging and firmware links unresolved. Do not execute the helper, assemble a boot image, or test on the tablet without verified source, firmware, and packaging evidence.

# 2026-12-04: Entry 147: G008 helper static argument-resolution screen

**Goal:** G008, determine whether shell expansion supplies image inputs to Huawei's kernel helper.

**Research question:** Does the hash-verified helper contain shell expansions or syntax that add kernel, ramdisk, or DTB arguments beyond its literal command?

**Method:** Re-verified the E085 source archive and read the 410-byte helper member in memory. Python 3.14.4 standard-library `shlex.split` tokenized the only non-shebang command, with static character checks for variable/substitution/glob/control syntax. No script or binary was executed; no files were written. macOS 27.2.1.

**Observed:** The archive matches E085's 612,454,394-byte size and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The helper hash is `542882cc0c8afcd7b1b3da3bb2408cf9c8232e85c0cc752268ada4bad83bbeb4`. The sole command tokenizes to 19 arguments. It sets a quoted cmdline, offsets, header version 2, base, OS version/patch level, and `--output kernel.img`; exact `--kernel`, `--ramdisk`, and `--dtb` arguments are absent. There are no variable expansions, substitutions, globs, redirections, pipelines, or control operators, and no `cd` command.

**Inference:** Shell expansion cannot provide hidden input arguments. The `./mkbootimg` executable and `kernel.img` output are relative to the caller's current directory. The shell command supplies no kernel, ramdisk, or DTB path; if the ELF dispatches to E141's embedded Python with this argv, its header-version-2 path would reject the missing DTB. This is conditional; ELF behavior remains unknown.

**Unknown:** ELF argument handling/dispatch, environment-dependent input behavior, caller and working directory, firmware-to-source mapping, packaging input, and bootability remain unresolved.

**Limitations:** Static tokenization is not Bash execution and does not establish ELF behavior. No output image was created.

**Independent review:** A separate GPT-6-Luna (max) reviewer re-hashed three local archive copies against E085, verified the helper size and SHA-256, independently tokenized its sole command into 19 arguments, and confirmed the exact input-option absence, lack of expansion/control syntax, and relative-path behavior. It agreed the embedded-Python DTB consequence remains conditional on ELF dispatch. No code was executed and no privacy, scope, or claim-boundary issue was found. No human validation has been recorded.

**Sources:** [E147](../evidence/2026-12-04-g008-helper-static-argv-screen.md), [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md), [E141](../evidence/2026-12-04-g008-embedded-mkbootimg-source-screen.md), and [E143](../evidence/2026-12-04-g008-helper-callsite-screen.md).

**Next:** Keep ELF dispatch and firmware/package mapping unknown. Do not run the helper or send a candidate image to the tablet without reviewed inputs and an exact model/firmware mapping.

# 2026-12-04: Entry 148: G008 bundled mkbootimg ELF bootstrap screen

**Goal:** G008, identify the native launcher path for the bundled `mkbootimg` ELF and check whether it directly selects the appended Python ZIP.

**Question:** Does the ELF's native `main` dispatch to E141's `__main__.py`, or initialize CPython and leave dispatch to its generic command-line path?

**Method:** Re-verified the E085 archive size/SHA and E140 ELF member size/SHA. Wrote only the ELF to a temporary file for static `objdump` inspection of its header, sections, entrypoint, and `main`; resolved static string VAs using the ELF64 section table and Python 3.14.4 standard-library `struct`. The temporary file was removed. No binary or script ran and no device was queried. Apple LLVM `objdump` 21.0.0; macOS 27.2.1.

**Observed:** The 14,030,447-byte x86-64 ELF matches E140. Its entry address is `0x4fa000`, and `main` begins at `0x4fa140`. The inspected path unsets `PYTHONEXECUTABLE`, obtains the executable path, builds executable-path + `/internal` and executable-path + `/internal/stdlib` paths, initializes `PyConfig`, passes original `argc`/`argv` through `PyConfig_SetBytesArgv`, reads and initializes the config, then calls `Py_RunMain`. The native `main` disassembly has no direct `mkbootimg` module selection or `PyConfig_SetRunModule`/`PyConfig_SetRunFilename` call. E141 independently records an appended ZIP with a `__main__.py` that calls `runpy._run_module_as_main("mkbootimg", ...)`.

**Inference:** The ELF is an embedded-CPython launcher that passes through process arguments and enters `Py_RunMain`; its native `main` does not explicitly select the appended ZIP. Whether CPython then executes that ZIP's `__main__.py` from the helper's argv remains unknown. The evidence bounds, but does not close, the conditional relationship between the helper argv and E141's embedded source.

**Corrections and limitations:** A first `objdump -s` range query returned unrelated data and was discarded; Python section-header mapping resolved the referenced strings. The review covered `main`, not all CPython internals after `Py_RunMain`. No runtime or image behavior was tested.

**Independent review:** A separate GPT-6-Luna (max) reviewer independently matched the archive hash and ELF member size/SHA, checked the native call sequence and string addresses, and confirmed that the second configured path is nested under `/internal`. It agreed that the appended-ZIP `__main__.py` handoff remains unknown. An earlier concurrent read raised a possible trailing E147 block; inspection of the current file found no such block. No remaining accuracy, privacy, or scope issue was found. The reviewer did not execute the ELF or helper and did not access a device. No human validation has been recorded.

**Sources:** [E148](../evidence/2026-12-04-g008-elf-bootstrap-screen.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E140](../evidence/2026-12-04-g008-archive-binary-marker-screen.md), [E141](../evidence/2026-12-04-g008-embedded-mkbootimg-source-screen.md), and [E147](../evidence/2026-12-04-g008-helper-static-argv-screen.md).

**Next:** E149 later identifies E107's exact Clang archive and confirms E117 used an equivalent extracted compiler tree. Keep the appended-ZIP dispatch, firmware `.118` mapping, packaging input, and bootability unknown. Do not execute or package the ELF/helper or test an image on the tablet without verified mapping and inputs.

# 2026-12-04: Entry 149: G008 recovery of E107's original Clang archive

**Goal:** G008, identify E107's exact Clang archive and check whether the successful E117 clean build used the same extracted compiler tree.

**Question:** Is the local archive with E107's recorded SHA recoverable, and do its members match E117's extracted tree and preserved build outputs?

**Method:** Searched Downloads, the checkout, private temporary storage (treating `/tmp` as the `/private/tmp` alias), and the cache directory. The search used case-insensitive `clang`/`416183` filename markers, known archive suffixes, a 10 MB to 1 GB size range, inode de-duplication, and full SHA-256. Read the matching tar stream and compared members with E117's extracted tree on case-sensitive APFS; checked the E085 kernel source tree and hashed E117's four retained outputs. Python 3.14.4 standard library; macOS 27.2.1. No archive was extracted, no binary or build ran, no paths were printed, and no device was accessed.

**Observed:** One 446,458,761-byte local archive matches E107's exact Clang SHA-256 `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`. It has 5,557 regular files, 380 directories and 31 symlinks, with no duplicate or unsafe paths. The separate Luna max reviewer independently found the same exact digest and size within the bounded search.

Two extracted E117 Clang trees match all archive file contents, symlink targets, directories and paths; the selected tree also matches file/directory modes and mtimes. E085's 89,679 kernel files on the selected build volume match the archive. The saved E117 `.config`, `Image`, `Image.lz4` and `vmlinux` hashes all still match E107.

**Inference:** The original compiler archive is now identified. Although E117's compressed archive SHA differs, the clean build used an extracted tree matching E107's archive member by member and metadata. The preserved outputs match E107, so the artifact-level clean-build result is confirmed with the exact compiler tree. This does not establish Huawei's firmware mapping or package input.

**Limitations and corrections:** No second build was run. The existing E117 clean build has the matching outputs and the extracted toolchain tree matches E107's archive. A fresh duplicate output would exceed available space on the selected volume. An initial comparison wrapper expected a `clang-r416183b1/` tar prefix and returned zero members; the archive actually stores the toolchain at its root, so the corrected pass compared all members. A first plist pipeline also failed because its input was not seekable; reading the plist into memory fixed the query. Neither attempt changed files.

**Sources:** [E149](../evidence/2026-12-04-g008-original-clang-archive-recovery.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E107](../evidence/2026-12-03-kernel-build-result.md), [E113](../evidence/2026-12-03-g008-rebuild-input-preflight.md), [E116](../evidence/2026-12-03-g008-container-metadata-preflight.md), and [E117](../evidence/2026-12-04-g008-clean-rebuild.md).

**Independent review:** A separate GPT-6-Luna (max) reviewer first confirmed the archive search result and, in a follow-up, reproduced the digest and inventory, both extracted-tree comparisons, E085 source-tree comparison, and all four E117 output size/hash matches. It flagged stale next-step statements and an overbroad E107 inventory attribution; the journal, evidence, and summary wording now distinguish E107's recorded counts from the full E117 inventory. No privacy or remaining claim-boundary issue was identified. No human validation has been recorded.

**Next:** Keep the `.118` source mapping, firmware packaging input, and bootability unknown. Do not run packaging or test on the tablet without exact-model evidence and reviewed inputs.

# 2026-12-04: Entry 150: G008 public package-metadata recheck

**Goal:** G008, check whether a broader public index surfaces a MLR-W09 firmware package or source mapping for the exact `.118` build.

**Question:** Did searches for `MLR-W09` and `4.3.0.118(C301E3R1P2)` return a verifiable package, digest, or source-revision link?

**Method:** Ran two batches of exact and model-focused queries with the browser-backed web search tool; its version was not exposed. The searches included the full model/build tuple, `UPDATE.APP`, firmware download, and selected firmware database and Huawei source domains. Opened one returned HalabTech result with the web tool; the tool reported it inaccessible. No package was downloaded, no device was queried, and no contact occurred.

**Observed:** The searches did not surface an exact MLR-W09 `.118` package locator, checksum, or source mapping. A third-party search result showed KOB2-W09 and KOB2-W09A listings for version `10.1.0.310(C301E3R1P2)`; one result gave 2.35 GB and a 2021-09-27 listing date. The opened-result request returned an internal access error. This is a search excerpt for different models and a different release, not MLR-W09 package evidence.

**Inference:** The shared `C301E3R1P2` suffix alone is not sufficient to identify MLR-W09 firmware. No new exact-model mapping was established.

**Unknown:** Exact firmware identity and digest, firmware-to-source mapping, Huawei's packaging input, and candidate bootability remain unknown.

**Limitations:** Search indexes can omit unindexed or dynamically served records. The third-party result page was inaccessible through the search tool, and no package content or checksum was inspected. The result does not prove that no MLR-W09 package exists.

**Independent review:** A separate GPT-6-Luna (max) reviewer confirmed that the KOB2 search-result claims remain scoped to different models and a different release, the inaccessible page is disclosed, and no target-package absence is claimed. It flagged one uncited generic retail-result sentence and a missing baseline evidence link; both were corrected. No privacy or remaining scope issue was found. No human validation has been recorded.

**Sources:** [E150](../evidence/2026-12-04-g008-public-package-metadata-recheck.md), [E098](../evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md), [E131](../evidence/2026-12-04-g008-public-firmware-and-toolchain-search.md), and [E149](../evidence/2026-12-04-g008-original-clang-archive-recovery.md).

**Next:** Keep the exact MLR-W09 firmware/source mapping and packaging input unknown. Continue only if an exact-model package or source record with verifiable provenance and integrity metadata appears.

# 2026-12-04: Entry 151: G008 bounded local firmware-candidate screen

**Goal:** G008, check whether a firmware package is present in known local research and download roots.

**Question:** Do the searched roots contain a filename-marked MLR-W09 firmware package or a model-marked ZIP whose directory metadata identifies expected firmware images?

**Method:** Python 3.14.4 standard library scanned Downloads, the checkout, private temporary storage, and the cache directory without following symlink directories. It matched file path components and names against exact model/build and generic update/firmware markers and de-duplicated files by device/inode. No path or filename was printed. It read only the ZIP central directory of one model-marked ZIP and streamed the hash of a source-sized `.archive` against E085. No file was extracted or executed; no device was accessed.

**Observed:** The scan covered 154,472 Downloads files, 586 checkout files, 288,107 private temporary files, and 6,512 cache files, with no traversal errors. Downloads had no model/build-marked file or path; five generic firmware/OTA archive-suffix files totaled 1,094,841 bytes. The checkout had 60 model/build-marked evidence files and no marked archive. The cache had no matches.

Private temporary storage had two model/build-marked files. A 612,454,394-byte `.archive` matched E085's source-archive SHA-256. The other was an 8,762,708-byte ZIP with 10,854 ZIP central-directory entries and 53,399,376 uncompressed bytes. Its central directory had no duplicate names, absolute paths, parent-traversal components, backslash-containing names, or symlink entries. None of the selected `UPDATE.APP`, `boot.img`, `kernel`, `firmware`, `vbmeta`, `dtb`, or `C301E3R1P2` member-name markers appeared; one entry name contained `MLR-W09`. ZIP member contents were not read.

**Inference:** The scan found no exact-model firmware package. The model-marked ZIP lacks conventional firmware image names in its directory metadata, but its contents remain unknown. The source-sized `.archive` is the E085 Huawei source package, not new firmware evidence.

**Limitations and corrections:** The scan is name/path based; five generic Downloads archives were not opened or hashed, and generic filenames or files outside the searched roots may be missed. A first metadata reporter emitted an unbounded suffix histogram and its output was truncated; its magic-byte check also loaded the full E085 archive into memory. The bounded follow-up verified E085's digest with a streaming hash and printed only sanitized counts. No files were changed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked E151's claim limits and privacy handling but did not access candidate paths, verify the local archive hash, or inspect ZIP metadata. It requested clarifying the ZIP central-directory entry count and path-safety checks; the wording was corrected. No remaining scope or privacy issue was found. No human validation has been recorded.

**Sources:** [E151](../evidence/2026-12-04-g008-local-firmware-candidate-screen.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E098](../evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md), [E131](../evidence/2026-12-04-g008-public-firmware-and-toolchain-search.md), and [E150](../evidence/2026-12-04-g008-public-package-metadata-recheck.md).

**Next:** Keep the exact firmware package and mapping unknown. Do not treat the temporary ZIP as firmware without provenance and integrity metadata; do not extract it or send a candidate to the tablet.


# 2026-12-04: Entry 152: exact-archive external and vendor license-marker screen

**Goal:** Phase 1 source inventory, extend the exact-archive marker screen beyond the kernel subtree.

**Question:** What SPDX header and license/notice filename markers appear in the checksum-matched `external/` and `vendor/` source trees?

**Method:** Python 3.14.4 standard library rechecked the local archive's size and SHA-256 against E085, then streamed regular tar members under those two source roots without extraction. It inspected at most 65,536 bytes per member for SPDX lines and NUL bytes. The filename screen matched six selected basename tokens. Only aggregate counts were retained; no paths or source text were printed.

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. `external/` contained 53,098 regular files: 12,512 had an SPDX identifier line in the scanned header window, 40,586 had no match there, 1,590 scanned windows contained NUL, and 270 files had a selected license/notice basename token. Its 41 first-level directories all contained a filename match; 10 contained SPDX-marked files. `vendor/` contained 11,471 regular files: 67 had an SPDX line in the scanned window, 11,404 had no match there, 381 windows contained NUL, and 29 files had a selected filename token. Its single first-level directory contained both marker types.

**Inference:** E152 extends E120's exact-archive marker census. These counts identify review locations only; they do not establish component coverage, notice compliance or redistribution terms.

**Limitations:** SPDX lines are limited to the first 65,536 bytes and were not normalized or interpreted. NUL-window counts may overlap SPDX counts. Filename tokens are heuristic. No component attribution, license interpretation, compatibility, notice or source-offer review was performed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the count arithmetic, marker scope and claim boundaries from the report and aggregate outputs without accessing the source archive; it requested no corrections. No human validation was recorded.

**Sources:** [E152](../evidence/2026-12-04-non-kernel-license-marker-inventory.md), [E120](../evidence/2026-12-04-kernel-license-marker-inventory.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), and [E008](../evidence/2026-12-02-huawei-license-marker-inventory.md).

**Next:** Keep component/license coverage unknown until a component-level review is completed; do not infer redistribution rights from marker counts.

# 2026-12-04: Entry 153: bounded content screen for E151's local ZIP

**Goal:** G008, determine whether E151's model-marked ZIP has bounded content evidence of a kernel, boot image, DTB or target firmware package.

**Question:** Do regular entries or the single small nested ZIP expose selected image/firmware member names or recognizable Android image signatures?

**Method:** Python 3.14.4 standard library reidentified one local ZIP from E151's size and central-directory metadata plus its model-name marker. It read at most 4,096 decompressed bytes per outer regular entry. The nested ZIP's outer-entry declared uncompressed size was no more than 8,000,000 bytes; that entry was read in full into memory so the nested directory could be inspected, with nested inspection capped at one level. The nested archive metadata was checked for selected image/build names and up to 4,096 bytes were read from each of its four members. No paths, member names, local hashes or raw bytes were recorded; nothing was extracted or executed.

**Observed:** The outer archive matched E151's 8,762,708-byte size, 10,854 central-directory entries and 53,399,376 declared uncompressed bytes. Its 10,854 entries included no directories, duplicate or unsafe names, symlinks or encrypted entries. E151's central-directory scan had already found no selected firmware-image or target-build name markers in the outer ZIP. One outer entry had a ZIP signature; the other 10,853 prefixes, including the 4,096-byte prefix of a 40,354,900-byte entry, matched none of the selected Android boot/vendor-boot, DTB, sparse-image, AArch64 kernel, ELF, ZIP, gzip, XZ, bzip2, LZ4, PDF, PNG, JPEG, SQLite or ext-filesystem signatures. The nested archive had four entries and 5,662,437 declared uncompressed bytes, no duplicate/unsafe names, symlinks or encryption, no selected `UPDATE.APP`, boot, vendor-boot, DTB/DTBO, vbmeta, kernel-image or `C301E3R1P2` name markers, and no selected Android image, kernel, ELF or ZIP signature in its four bounded prefixes.

**Inference:** The candidate remains unattributed. The inspected prefixes and nested directory provide no positive identification of it as MLR-W09 firmware or a kernel/boot image package. This does not establish that it contains no firmware.

**Limitations:** The outer nested-ZIP entry was read through its declared uncompressed size and Python `zipfile` returned without a CRC error. The other outer entries and four inner entries were prefix-read only, so their CRCs were not verified. The large entry and deeper nested archives remain uninspected beyond the stated prefixes. Custom or wrapped image formats may not match the selected signatures. The local ZIP's provenance, `.118` relationship and purpose remain unknown.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the report and aggregate outputs without accessing the private candidate. It requested clearer wording about raw member names, outer versus nested checks, the nested-entry size cap and CRC scope; those points were clarified. No remaining issue was found. No human validation was recorded.

**Sources:** [E153](../evidence/2026-12-04-g008-local-zip-prefix-screen.md), [E151](../evidence/2026-12-04-g008-local-firmware-candidate-screen.md), [E150](../evidence/2026-12-04-g008-public-package-metadata-recheck.md), and [E098](../evidence/2026-12-03-huawei-stock-firmware-distribution-screen.md).

**Next:** Keep the ZIP unattributed and the exact firmware/source mapping, Huawei packaging input and bootability unknown. Do not treat the signature screen as firmware verification.


# 2026-12-04: Entry 154: exact-archive root-level license-marker screen

**Goal:** Phase 1 source inventory, verify the package-root filename screen in the exact archive.

**Question:** Does the checksum-matched MLR-W09 source archive contain a root-level regular file whose basename suggests license/licence, copying, notice, copyright or patent material?

**Method:** Python 3.14.4 standard library rechecked the local archive against E085's size and SHA-256, then streamed tar member metadata for direct children of `Code_Opensource/`. It counted regular files, directories and other member types and matched six basename tokens. No member names or contents were printed; no files were extracted or changed.

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. Its source root had three direct regular files and three direct directories, with no symlink or other direct member type. None of the three regular-file basenames contained a selected license/notice token.

**Inference:** The exact-archive root filename result agrees with E008's extracted-tree screen. It does not show whether the root README files contain licensing information or whether source subtrees meet component-level obligations.

**Limitations:** This was a direct-root basename screen only. No content, component attribution, license terms or redistribution obligations were reviewed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the aggregate results, claim boundaries and privacy wording without accessing the source archive. It requested naming the British spelling `licence` in the question; the wording was corrected. No remaining issue was reported. No human validation was recorded.

**Sources:** [E154](../evidence/2026-12-04-source-archive-root-license-marker-screen.md), [E008](../evidence/2026-12-02-huawei-license-marker-inventory.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), and [E152](../evidence/2026-12-04-non-kernel-license-marker-inventory.md).

**Next:** Keep component/license coverage unknown; the root-level filename screen found no additional marker-based lead.


# 2026-12-04: Entry 155: exact-archive first-level license-marker map

**Goal:** Phase 1 source inventory, distribute E152's marker totals across first-level `external/` and `vendor/` directories to guide later component review.

**Question:** Which first-level source directories contain files with SPDX identifier lines in the scanned header window, and how many license/notice filename markers appear in each?

**Method:** Python 3.14.4 standard library rechecked the local archive's size and SHA-256 against E085, then streamed regular files under the two source roots. The scan read at most 65,536 bytes per file for SPDX and NUL markers, matched six basename tokens, and grouped aggregate counts by the first path component below `external/` or `vendor/`. It retained first-level directory names and aggregate counts only; no deeper file paths or content were retained.

**Observed:** The 612,454,394-byte archive matched E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The 41 first-level `external/` directory totals plus the one `vendor/` directory reconcile exactly with E152. Ten `external/` directories contain one or more files with an SPDX identifier line in the scanned header window; 31 contain none in that window. All 41 have at least one selected filename marker. The `vendor/` directory has both marker types. The sanitized per-directory counts are in [the TSV](../evidence/2026-12-04-source-component-license-marker-totals.tsv).

**Inference:** The directory map helps prioritize later inspection, but first-level directories are not assumed to be package boundaries and marker presence does not establish coverage.

**Limitations:** SPDX matching is limited to the first 65,536 bytes; expressions were not normalized or interpreted. NUL counts may overlap SPDX counts. Filename tokens are heuristic. No component attribution or legal/redistribution assessment was performed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the TSV arithmetic, package-boundary wording and privacy limits against the report and table; it requested no corrections. No human validation was recorded.

**Sources:** [E155](../evidence/2026-12-04-source-component-license-marker-map.md), [E152](../evidence/2026-12-04-non-kernel-license-marker-inventory.md), [E120](../evidence/2026-12-04-kernel-license-marker-inventory.md), and [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Use the map to select a concrete source subtree for package-boundary and license/notice inspection; do not infer redistribution rights from this inventory.


# 2026-12-04: Entry 156: exact kernel license pointer and guide screen

**Goal:** Phase 1 source inventory, inspect the kernel license pointer and the source's file-level tagging guide before any redistribution assessment.

**Question:** What does the exact kernel subtree's `COPYING` file reference, and are the referenced license, exception and SPDX guide files present in the archive?

**Method:** Python 3.14.4 standard library rechecked E085's archive size and SHA-256, then read four exact archive members in memory without extracting or saving source text. It recorded each member's byte size and SHA-256 and summarized the pointer, identifiers and guide markers.

**Observed:** The 612,454,394-byte archive matched SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The 496-byte `kernel/COPYING` file carries `GPL-2.0 WITH Linux-syscall-note`, says version 2 only, points to `LICENSES/preferred/GPL-2.0`, `LICENSES/exceptions/Linux-syscall-note` and `Documentation/process/license-rules.rst`, and says other licenses may also apply. All three referenced members exist; the GPL text identifies version 2, June 1991, and the exception file carries the `Linux-syscall-note` identifier. The 18,024-byte guide contains 32 SPDX identifier references and documents header placement and expression syntax, including versioned `-only` and `-or-later` examples. A case-insensitive line search for the literal terms `default`, `fallback`, `no SPDX`, `without SPDX`, `missing`, `not specified`, `licenseless` and `license tag` found no matches in the 485-line guide; this does not establish that it has no fallback rule. Per-member hashes and sizes are recorded in [E156](../evidence/2026-12-04-kernel-license-text-and-guide-screen.md).

**Inference:** The kernel subtree contains a license pointer, referenced terms and a file-level tagging guide. Because the pointer says other licenses may apply, it does not assign GPL-2.0 to every file. E120's 31,696 files without an SPDX line in its scanned header window remain unassigned by this screen.

**Limitations:** Only four named members were inspected. No file-by-file mapping, license interpretation, notice compliance, compatibility or redistribution assessment was performed.

**Independent review:** A separate GPT-6-Luna (max) reviewer checked the claim boundaries, source pointers and limited keyword-screen wording. It flagged an article typo in a file-size phrase, which was corrected, and found no issue with the keyword-screen limitation; no remaining scope issue was reported. No human validation was recorded.

**Sources:** [E156](../evidence/2026-12-04-kernel-license-text-and-guide-screen.md), [E120](../evidence/2026-12-04-kernel-license-marker-inventory.md), and [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Keep unmarked-file terms and distribution obligations unknown; use the kernel guide to structure a later per-file review.


# 2026-12-04: Entry 157: exact-archive external/u-boot license metadata screen

**Goal:** Phase 1 source inventory, inspect license and notice metadata in the large `external/u-boot/` subtree identified by E155.

**Question:** What license and notice markers are present in this subtree, and do its root documents assign terms to every file or establish device use?

**Method:** Python 3.14.4 standard library rechecked E085's archive size and SHA-256, streamed the subtree's regular files and read selected license/notice files in memory. The scan counted SPDX lines in the first 65,536 bytes and matched six basename tokens. No extraction, code execution or source-text copying occurred.

**Observed:** The 14,844-file subtree reconciles with E155: 9,210 files have an SPDX identifier line in the scanned header window, 5,634 have no match, 34 windows contain NUL, and six basenames match the selected license/notice tokens. Fourteen regular files and 22 directories are direct children; no symlink or other member type was found.

**Observed:** The six filename matches are `LICENSE`, `MODULE_LICENSE_GPL`, `NOTICE`, `cmd/license.c`, `fs/jffs2/LICENCE`, and `lib/lzma/license.txt`. `MODULE_LICENSE_GPL` is empty; `cmd/license.c` has a `GPL-2.0+` SPDX header. The JFFS2 license text states GPL version 2 or later, and the LZMA file states that the LZMA SDK is in the public domain. `LICENSE`, `NOTICE`, and `Licenses/README` are identical 7,110-byte files with SHA-256 `7e354ab349b7c11f1fe93639c3096bfe2bb4591659caaa712e2ee101299cf1d4`. They each contain 13 SPDX identifier lines and refer to per-file exceptions; the `Licenses/` directory contains 13 direct files.

**Inference:** The subtree has multiple license/notice signals, and its root text itself refers to per-file exceptions. A filename match is not always a license document, and the root text does not assign terms to every file with no detected SPDX header. The source tree's presence does not establish that the tablet uses or ships U-Boot.

**Limitations:** The SPDX count is a bounded header scan; expressions were not normalized or interpreted. Only selected license files were read. No build-inclusion graph, license compliance or redistribution assessment was performed.

**Independent review:** A separate GPT-6-Luna (max) reviewer confirmed the counts reconcile with E155 and the report does not claim device use or package boundaries; it requested no corrections. No human validation was recorded.

**Sources:** [E157](../evidence/2026-12-04-uboot-license-metadata-screen.md), [E155](../evidence/2026-12-04-source-component-license-marker-map.md), [E156](../evidence/2026-12-04-kernel-license-text-and-guide-screen.md), and [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Treat `external/u-boot/` as a source-review lead only. Do not infer product use, file-level license coverage or redistribution rights.


# 2026-12-04: Entry 158: external/u-boot build-reference screen

**Goal:** G008 and Phase 1, determine whether the official MLR-W09 source archive's build metadata explicitly links `external/u-boot/` to the product build.

**Question:** Do direct archive members outside that subtree reference its exact path or contain U-Boot tokens in build metadata?

**Method:** Python 3.14.4 standard library rechecked E085's archive size and SHA-256. It scanned direct regular-member names outside the target subtree and 16,770 selected build-metadata files, totaling 62,393,038 bytes. The metadata filter included Android make/blueprint files, Makefiles, Kconfig/Kbuild, board/build config, and selected shell, Python, CMake, Ninja, GN, XML, JSON, YAML, INI, CFG and RC files. A separate pass read the only metadata member over 8 MiB, the 11,417,156-byte `kernel/android/abi_gki_aarch64.xml`. Searches were case-insensitive ASCII literals `external/u-boot`, `u-boot` and `uboot`. Nothing was extracted or executed, and no network requests were made.

**Observed:** The archive matched E085's 612,454,394-byte size and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. Across all 16,771 selected metadata files (73,810,194 bytes), no exact `external/u-boot` path reference was found. The tokens `u-boot` or `uboot` appeared 28 times across 25 metadata files, all under generic kernel architecture/configuration, device-tree binding, build-config or script paths; no hit was under `vendor/` or another `external/` subtree. Twenty-nine regular archive-member names outside `external/u-boot/` contained a U-Boot token: 27 under generic kernel architecture/build support and two external/autotest documentation images.

**Inference:** The scanned build metadata does not explicitly link the external subtree to an MLR-W09 product build. Generic kernel references do not identify the device bootloader or establish use of the external subtree.

**Limitations:** Only the specified metadata filename classes and direct member contents were searched. Nested archives, generated outputs, unrepresented build systems, external Huawei packaging services and proprietary firmware were not inspected. No literal match is not proof the subtree is unused.

**Independent review:** A separate GPT-6-Luna (max) reviewer requested that the initial-pass NUL-byte claim be removed or supported and that the method state no network requests were made. The NUL-byte claim was removed and the method clarified. After the recorded 11,417,156-byte XML scan output was supplied, the reviewer confirmed that the three literal-negative result is supported and found no remaining actionable issue. No human validation was recorded.

**Sources:** [E158](../evidence/2026-12-04-uboot-build-reference-screen.md), [E157](../evidence/2026-12-04-uboot-license-metadata-screen.md), [E143](../evidence/2026-12-04-g008-helper-callsite-screen.md), [E146](../evidence/2026-12-04-g008-nested-archive-marker-screen.md), and [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Keep the external U-Boot subtree as an unlinked source lead. Exact firmware provenance, bootloader identity and packaging inputs remain unknown.


# 2026-12-04: Entry 159: MLR-W09 read-only bootloader-property screen

**Goal:** G008, check whether the running exact-build Android property exposes a bootloader-related marker.

**Question:** Does `ro.bootloader` on MLR-W09 `4.3.0.118(C301E3R1P2)` contain any of the selected bootloader-related markers?

**Method:** With the previously recorded owner authorization for read-only ADB, a Python 3.14.4 guard required exactly one ready target and checked `ro.product.model`, `ro.product.device`, `ro.build.display.id`, and `ro.build.version.incremental` against E002 before querying `ro.bootloader`. The ADB serial and raw property value were omitted; the collector retained only empty/nonempty status and matches for the selected case-insensitive markers. No state change, special mode, or network request occurred.

**Observed:** Android Debug Bridge 1.0.41 on macOS 27.2.1 reported exactly one ready target and all four guard values matched. `getprop ro.bootloader` exited 0 with a nonempty value. The case-insensitive screen found none of `u-boot`, `uboot`, `fastboot`, `uefi`, `edk2`, or `lk2nd` as substrings, or `abl` and `lk` as whole tokens. The raw value was not retained. `fastboot` is an interface/protocol label, not a bootloader family.

**Inference:** This property does not identify the bootloader family or connect the device to the archive's `external/u-boot/` subtree. No selected literal is not proof that the device does not use U-Boot.

**Limitations:** This covers one property and the listed literals only. It does not establish the underlying boot chain, source revision or acceptance of the candidate kernel.

**Independent review:** A separate GPT-6-Luna (max) reviewer noted that Fastboot is an interface/protocol label, not a bootloader family. E159 and Entry 159 now describe selected bootloader-related markers; a follow-up confirmed no remaining actionable issue. No human validation was recorded.

**Sources:** [E159](../evidence/2026-12-04-mlr-w09-ro-bootloader-property-screen.md), [E002](../evidence/2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md), [E086](../evidence/2026-12-03-mlr-w09-4.3.0.118/E086-slot-property-cmdline-screen.md), and [E158](../evidence/2026-12-04-uboot-build-reference-screen.md).

**Next:** Keep bootloader identity unknown pending a verifiable bootloader, firmware or packaging artifact. Do not test Fastboot, unlock, flash or change device state.


# 2026-12-04: Entry 160: G019 stock GLES unmatched-import classification

**Goal:** G019, classify the single stock GLES undefined base name absent from E126's 15 inspected exports.

**Question:** What are the remaining import's ELF binding, type, visibility and version metadata, and which examined providers export its base name?

**Method:** Using the previously recorded owner authorization for read-only ADB, a Python guard required one ready target and matched the four MLR-W09/HWMLR/firmware properties recorded in E094. It streamed only the GLES library and the two E126 vendor dependencies to mode-0600 temporary files. The GLES digest matched E122. The collector fetched 13 ARM64 VNDK 31 stubs from the E123-pinned Gitiles revision, checked the five LLNDK digests against E124, and parsed dynamic symbols and the GLES version-needs table with GNU readelf. No binary was executed; temporary files were removed.

**Observed:** The capture reproduces E125's 270-name digest using a sorted newline-joined set without a trailing newline. All 270 undefined imports are strong. The 13 stubs match 205 names (164 non-weak and 41 weak-only); the vendor exports add 64 non-weak names, leaving one unmatched in the combined 15-provider set. That import is a single `FUNC GLOBAL DEFAULT UND` entry with version label `LIBNATIVEWINDOW_PLATFORM`, version index 8, mapped to `libnativewindow.so`. The selected v31 nativewindow stub is unversioned, while E124's pinned source map defines the label.

**Inference:** The remaining import is absent by base name from the examined stubs and stock vendor exports. The result covers static provider metadata; actual generated-provider exports and runtime resolution remain unknown.

**Corrections:** An initial normalized-set digest included a final newline and was corrected to match E125's newline-joined digest. A secondary five-stub digest check used one mistyped expected literal; a follow-up read the expected values from E124 and verified all five. Neither issue changed the final symbol result.

**Unknown:** The raw symbol name remains private. The actual generated nativewindow provider, version hash/definition, GSI namespace eligibility, linker resolution, graphics initialization and acceleration remain unknown. No GSI was built or booted.

**Independent review:** A separate GPT-6-Luna reviewer repeated the exact target guard and fresh read-only capture, reproduced the GLES digest, 270-import digest, provider counts and unmatched-import metadata, and found no actionable corrections. No human validation recorded.

**Sources:** [E160](../evidence/2026-12-04-g019-gles-unmatched-import.md), [E122](../evidence/2026-12-04-stock-gles-elf-dependency-screen.md), [E123](../evidence/2026-12-04-stock-gles-vndk-name-mapping.md), [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md), [E125](../evidence/2026-12-04-stock-gles-undefined-symbol-screen.md), [E126](../evidence/2026-12-04-stock-gles-vendor-export-screen.md), and [E127](../evidence/2026-12-04-stock-gles-vendor-dependency-closure.md).

**Next:** Continue with G021 if an attributable, legally available compiled `libnativewindow.so` provider can be assessed; leave generated-provider and runtime resolution unknown otherwise.


# 2026-12-04: Entry 161: G021 compiled nativewindow provider comparison

**Goal:** G021, compare the two outstanding GLES nativewindow requirements with an actual compiled Android 12 provider.

**Question:** Does the official Android 12 `aosp_arm64-exp` image's `libnativewindow.so` define both required version nodes and export symbols matching the corresponding stock GLES imports?

**Method:** The archive from E065 was downloaded to private temporary storage. Its 776,920,909-byte file matched the published SHA-256. Python checked the two expected ZIP entries and streamed `system.img` to EOF; its 1,774,059,520-byte size and CRC verified. The image SHA-256 was recorded. Read-only e2fsprogs `debugfs -R dump` extracted `/system/lib64/libnativewindow.so`; its size and digest were recorded. A fresh owner-authorized ADB guard matched E094 and recaptured the GLES file, which matched E122's digest. The existing version-record parser compared the two nativewindow requirements and definitions. GNU readelf compared the dynamic symbol names, labels, bindings and visibility in memory. No image or vendor binary was executed.

**Observed:** The compiled provider defines both `LIBNATIVEWINDOW` and `LIBNATIVEWINDOW_PLATFORM` exactly once. Each requirement hash matches its provider definition, and all four SysV hash checks pass. Three GLES imports require `LIBNATIVEWINDOW`; one requires `LIBNATIVEWINDOW_PLATFORM`. The provider has one same-name, same-version `FUNC GLOBAL DEFAULT` export for each import, all with the default version marker. E160's import now has one matching provider candidate in this image. The selected VNDK 31 LLNDK stub remains unversioned; E124's Android 12 source map declares both labels.

**Inference:** The actual compiled provider in this official Android 12 app-testing image satisfies the two nativewindow version-label/hash requirements and has matching versioned exports for the four associated imports. This result applies to that archive's `aosp_arm64-exp` image. It does not establish linker namespace eligibility or runtime loading on MLR-W09.

**Corrections:** A first `debugfs ls -p /` summary parser failed to identify the `system` directory entry. Direct `debugfs stat` checks found the library at `/system/lib64/libnativewindow.so`, and the read-only extraction succeeded. The failed summary did not inform the provider conclusion.

**Unknown:** Whether this app-testing provider matches the signed compliance target, which exact source revision built it, whether the Android linker admits these exports in the GSI namespace, and whether GLES initializes or accelerates on MLR-W09 remain unknown.

**Independent review:** A separate GPT-6-Luna reviewer independently verified the archive size and SHA-256, two-entry ZIP inventory, streamed image digest and CRC, extracted provider identity, version-label/hash checks, and 3/3 plus 1/1 per-label import/export counts. No actionable corrections were found. No human validation recorded.

**Sources:** [E161](../evidence/2026-12-04-g021-nativewindow-provider.md), [E065](../evidence/2026-12-03-android12-aosp-arm64-release-archive.md), [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md), [E132](../evidence/2026-12-04-stock-gles-version-record-hash-screen.md), and [E160](../evidence/2026-12-04-g019-gles-unmatched-import.md).

**Next:** Obtain independent review, then implement G020's per-symbol version association while keeping namespace and runtime resolution open.


# 2026-12-04: Entry 162: G020 per-symbol ELF version compatibility audit

**Goal:** G020, associate each eligible stock GLES undefined symbol with its required ELF version and compare it with the selected provider set.

**Question:** Does every eligible import receive a defensible static classification using its actual version index, symbol metadata and provider candidate?

**Method:** Extended the existing standard-library ELF parser and CLI in `scripts/elf_version_records/audit.py` for `.dynsym`, `.gnu.version`, `.gnu.version_r`, and `.gnu.version_d`. The parser maps version indices within each ELF, compares the required library, symbol name, version label and hash, preserves binding/type/visibility and hidden/weak flags, and emits aggregate-only CLI output. Provider inputs were 12 pinned Android 12 VNDK stubs, the two stock vendor files recaptured after the exact E094 guard, and the compiled `libnativewindow.so` from E161's official app-testing image. The GLES digest matched E122. Ran `python3 scripts/elf_version_records/audit.py --symbols <private-consumer-ELF> <private-provider-directory>` and `python3 scripts/test_elf_version_records.py`.

**Observed:** All 270 eligible undefined imports were classified: 118 exact symbol/version candidates and 152 unversioned imports. The 118 exact candidates divide into 103 from `libc.so`, 4 from `libdl.so`, 2 from `liblog.so`, 5 from `libm.so`, and 4 from the compiled `libnativewindow.so`. There were no version mismatches, weak-only candidates, ambiguous candidates, missing providers, insufficient metadata cases or provider parse errors. All 270 imports were required; none was optional. The CLI saw 15 provider ELFs and reported `all_imports_classified: true`. The 24 synthetic tests passed, including malformed metadata, hidden versions, weak/optional imports, ambiguous candidates, local version index 0, path containment and aggregate-output privacy.

**Inference:** For this scoped set, all imports with version requirements have one exact symbol/name/version/hash candidate in the library named by the version-needs record. This is static metadata evidence only; it does not establish ABI or Android linker resolution.

**Corrections:** The first stub-fetch pass stopped at a Gitiles request after creating a private partial stage; the existing stage was resumed and the remaining fetches completed. No target query ran before all stubs were available. An independent parser audit found that defined symbols with version index 0 could be admitted as unresolved candidates. The export filter now excludes that local-version index and a regression fixture checks for `missing_provider`; the reviewer confirmed the fix and unchanged real-artifact counts. The module-form unittest invocation failed at import due to the repository's sibling-import layout; the established direct-script invocation passed.

**Independent review:** A separate GPT-6-Luna reviewer reviewed the parser and fixtures and independently reproduced the sanitized 270-import result. After the index-0 correction, it reran the suite (24/24) and confirmed 118 exact candidates, 152 unversioned imports, zero optional imports and no provider parse errors. No actionable issues remain. No human validation recorded.

**Limitations:** The 152 unversioned imports are not assigned to a specific `DT_NEEDED` provider. The comparison does not validate function signatures, relocations, calling conventions, SONAME identity, namespace admission, load order, runtime loading, GLES initialization or acceleration. VNDK stubs and stock vendor inputs are not shown to be present in a generated or signed GSI image; the compiled nativewindow provider is from the separate app-testing image.

**Sources:** [E162](../evidence/2026-12-04-g020-per-symbol-elf-version-audit.md), [E122](../evidence/2026-12-04-stock-gles-elf-dependency-screen.md), [E123](../evidence/2026-12-04-stock-gles-vndk-name-mapping.md), [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md), [E126](../evidence/2026-12-04-stock-gles-vendor-export-screen.md), and [E161](../evidence/2026-12-04-g021-nativewindow-provider.md).

**Next:** Use E162 as input for G022's Android linker namespace model. Continue the independent G016/G017 kernel-inclusive VINTF work without changing device state.


# 2026-12-04: Entry 163: G016 kernel-inclusive Android 12 VINTF assessment

**Goal:** G016, run the Android 12 framework kernel requirements against the captured MLR-W09 kernel and the reproducible candidate separately.

**Question:** Does the E065 app-testing image pass the pinned Android 12 kernel version and config requirements with either input set?

**Method:** The previously authorized ADB guard required one ready target and exact E094 model, device, display ID and incremental build properties. Read-only `uname`, `getprop`, `find` and `cat` queries captured the kernel release, the full `/proc/config.gz` stream and the VINTF files under vendor and ODM. The config was decompressed in memory and its SHA matched E004. Read-only `debugfs` extracted the official app-testing image's system and system_ext VINTF tree. The E099 CI checker and all XML/config inputs were mounted read-only in a networkless linux/amd64 container with no Linux capabilities, no-new-privileges, a read-only root filesystem and an unprivileged UID. No device state changed, and no image/vendor binary was executed.

**Observed:** `uname -r` returned `5.10.43`. The full live config decompressed to 236,315 bytes and 8,529 lines with the same digest recorded in E004. The E117 candidate config and `Image.lz4` digests still match their recorded hashes; both candidate release files report `5.10.43`. The resolved candidate config differs from the live config in 138 normalized symbol presence/value entries.

The guarded capture found 11 vendor VINTF XML files and one ODM file. The product VINTF directory was missing, with no permission denial. The image supplied 13 system and system_ext XML files. The private capture manifest records file hashes and partition query status.

**Observed:** The app-testing image has framework kernel matrices with 13, 34, 25 and 26 entries at source levels 3, 4, 5 and 6. `5.10.43` appears only in level 6 and has nine entries. Four requirement sets apply to both configs, with 269 config assertions. Five conditional fragments do not match and are skipped. Using the pinned `KernelConfigParser` defaults, the live config satisfies 260 assertions and misses nine required enabled values. The candidate satisfies 259 and misses ten. Neither has an unsupported config type or a value mismatch.

The missing live settings are `CONFIG_ANDROID_BINDERFS`, `CONFIG_BPF_JIT`, `CONFIG_TRACE_GPU_MEM`, `CONFIG_VETH`, `CONFIG_ARM64_SW_TTBR0_PAN`, `CONFIG_SHADOW_CALL_STACK`, `CONFIG_BPF_JIT_ALWAYS_ON`, `CONFIG_KFENCE` and `CONFIG_EXT4_FS_POSIX_ACL`. The candidate also lacks `CONFIG_STACKPROTECTOR_STRONG=y`; the live config has it.

**Observed:** The no-kernel-argument check exits 0 with `COMPATIBLE`, matching E100's metadata-only scope. With `--kernel 5.10.43:<config>`, both live and candidate invocations exit 65 with `INCOMPATIBLE`. The checker reports kernel FCM level unspecified and rejects the 5.10.43 version before config comparison. The device manifest has target level 4 and no `<kernel>` level. Its plain release string also carries no recognized GKI Android-release suffix.

A separate diagnostic added a private synthetic manifest fragment with kernel target level 6. This is not captured device metadata. Both diagnostic runs exit 65 and first report `Missing config CONFIG_ANDROID_BINDERFS`, consistent with the source-based requirement counts.

**Inference:** The Android 12 app-testing image is metadata-compatible with the captured vendor/ODM inputs, but the kernel-inclusive result is incompatible. The kernel FCM level is not declared, and the live and candidate config sets both miss level-6 required settings. The E117 candidate is not the installed kernel, and neither result establishes boot or runtime behavior.

**Corrections:** An initial `debugfs rdump` used the VINTF directory itself as the destination and created an extra directory layer. That extraction was not used; a second read-only extraction produced the canonical 13-file tree. The first formal kernel check also stopped at the missing kernel FCM before comparing configs, so the level-6 config counts are reported separately from the captured-metadata result.

**Unknown:** The signed `gsi_arm64-user` compliance artifact; a kernel FCM level for the installed firmware; the exact source revision of the standalone CI checker; bootability, service startup and runtime compatibility.

**Not tested:** VTS/CTS, AVB boot, device changes, GSI boot or hardware operation.

**Sources:** [E163](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md), [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), [E099](../evidence/2026-12-03-android12-checkvintf-ci-artifact.md), [E100](../evidence/2026-12-03-android12-checkvintf-offline-result.md), [E117](../evidence/2026-12-04-g008-clean-rebuild.md), and the pinned Android 12 GSI [`check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp), [`KernelInfo.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/KernelInfo.cpp), and [`HalManifest.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/HalManifest.cpp), accessed 2026-12-04.

**Primary researcher:** Codex GPT-6-luna (max). No independent review or human validation recorded.

**Next:** Use the private hash-bound capture as input to G017's reproducible VINTF runner. Keep the kernel FCM gap explicit and do not promote the candidate config into a claim about the installed firmware.


# 2026-12-04: Entry 164: G017 reproducible Android 12 VINTF validation

**Goal:** G017, make the VINTF result reproducible from attributable, hash-bound private inputs and verify optional HAL and negative checker behavior.

**Question:** Can a second researcher reproduce the metadata-only result and distinguish absence, optional HALs, required-instance failures, version mismatches and malformed XML?

**Method:** Fixed the shared VINTF parser to read `<hal optional>` from the correct attribute, default it to `false`, and include it in normalized comparison tuples. Added a private-bundle validator and a networkless, read-only-container runner for the pinned Android 12 CI `checkvintf` artifact. The bundle contains 25 partition XML files and separate live/candidate configs. The manifest SHA-256 is `a83ad8afcf9132aa858027c8496b72b3eb55f1132345c75643e966db593cb2ed`. The fresh guarded system-manifest read matched E121's 3,004-byte private candidate digest. Raw XML/config inputs and the bundle remain outside Git.

**Observed:** Focused parser and comparator tests passed 9/9 and 11/11; the runner and fixture tests passed 8/8. The checker returned metadata-only `COMPATIBLE` with exit 0. Live and candidate kernel-inclusive cases returned `INCOMPATIBLE` with exit 65 because kernel FCM is unspecified. Four fixtures returned expected results: absent optional HAL compatible; missing required instance incompatible; version mismatch incompatible; malformed manifest checker error with exit 70.

**Independent reproduction:** A second GPT-6-luna agent verified the private manifest and independently reran all three real-input cases and four fixtures. It matched the 25-file count, checker/image/config digests, result codes and stable stdout summaries. No human validation recorded.

**Operational limitation:** After the successful full fixture run and independent reproduction, a redundant rerun initially exceeded host storage while copying the checker. The harness was changed to reuse a hard link; three fixtures passed before Docker stopped responding on the malformed case. Docker Desktop reported that it was already running, but the engine query did not return. No Docker data or volumes were removed; the earlier successful full run and independent reproduction remain the fixture evidence.

**Goal status:** Complete for the hash-bound offline runner and four fixtures. Exact checker source revision, signed compliance-image result and runtime behavior remain unknown.

**Sources:** [E164](../evidence/2026-12-04-g017-reproducible-vintf-validation.md), [E163](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), [E121](../evidence/2026-12-04-vintf-system-manifest-tuple-comparison.md), and pinned Android 12 GSI `VintfObject.cpp`, `check_vintf.cpp` and `HostFileSystem.cpp` at commit `2e4ae1d2b76dc696733d57b556e616d658682145` (accessed 2026-12-04).

**Next:** Use the guarded filtered linker-config capture for G022; keep provider-file presence and runtime behavior separate from namespace-policy admission.


# 2026-12-05: Entry 165: G022 Android linker namespace model

**Goal:** G022, compare the captured stock linker namespace with pinned Android 12 source and model the stock GLES dependency graph.

**Question:** Do the stock GLES `DT_NEEDED` names pass Android 12 `sphal` namespace rules, and which static, physical-presence and dynamic-loading questions remain unresolved?

**Method:** With the previously authorized read-only ADB flow, required one ready target and the exact four E094 device/build properties before streaming `/linkerconfig/ld.config.txt`. The stream was 141,666 bytes with SHA-256 `e94f38dfc7de30036dbc27cd16df7416738439ac81dfa6bd416246010eab24a9`. Parsed only allowlisted namespace metadata in memory; retained the filtered capture privately. Ran a second guarded read-only query for E122 dependencies under the allowlisted vendor/ODM library directories. No raw linker config, ELF, serial, symbol name or unfiltered output entered Git. No device state changed.

**Observed:** The captured `[system]` `sphal` section is isolated and visible. Its search paths, permitted paths and ordered links match the pinned Android 12 GSI source model. The stock and source-model VNDK search paths also match. The candidate default namespace begins with `/system/${LIB}`. All 15 GLES direct dependencies are namespace-policy eligible: six LLNDK names pass the `default` link allowlist, seven VNDK-SP names pass `vndk`, and two vendor-private names are in the local `/vendor/lib64` search path. E127's 11 transitive edges remain within the same 15-name direct dependency set.

The two local vendor names were physically found on the stock target but are absent from the checked LLNDK/VNDK-SP inventories. Namespace path admission does not establish that they satisfy the SP-HAL VNDK contract. E161 confirms candidate `libnativewindow.so` at `/system/lib64` in the `aosp_arm64-exp` app-testing image; presence of the other candidate system provider files was not checked. E162's 270 GLES imports are all strong: 118 have exact versioned static candidates and 152 are unversioned. The consumer and inspected nativewindow provider are ELF64 little-endian AArch64. The GLES ELF imports `dlopen` and `dlsym`; no literal dynamic targets were identified.

**Synthetic verification:** `python3 -m unittest discover -s scripts/linker_namespace -p 'test_*.py'` passed 10/10. The model CLI consumed the private filtered capture and exited 0, reporting 15 direct route/name-filter results, the transitive closure, the stock/source namespace comparison and candidate provider-presence limits.

**Corrections and limits:** An attempted private binary copy failed when host storage was low; the inspection continued in memory and retained no raw binary. The host did not have `debugfs` available for a separate candidate provider-file scan, so file presence beyond E161's `libnativewindow.so` remains unknown. Android generates the exact linker config at boot from runtime/Apex/product state; the candidate profile is source-backed, not an exact generated file. This model does not establish process assignment, loaded-object order, relocations, dynamic `dlopen` targets, boot or GLES runtime behavior.

**Goal status:** Complete as a source-backed static namespace model. Runtime resolution and candidate file availability for most providers remain unknown.

**Sources:** [E165](../evidence/2026-12-05-g022-linker-namespace-model.md), [E076](../evidence/2026-12-03-mlr-w09-4.3.0.118/E076-live-vulkan-sphal-search-paths.md), [E122](../evidence/2026-12-04-stock-gles-elf-dependency-screen.md), [E123](../evidence/2026-12-04-stock-gles-vndk-name-mapping.md), [E127](../evidence/2026-12-04-stock-gles-vendor-dependency-closure.md), and E160–E162.

**Next:** Keep Track A conclusions bounded to the evidence. The signed compliance image, exact generated candidate linker config and runtime behavior remain unverified; no device-state experiment was performed.


# 2026-12-05: Entry 166: Android 17 QPR2 feasibility Wave 1

**Goals:** G047–G052, identify the current Android release target and assess QPR2 source/build, VINTF, kernel, VNDK 31 and Maleoon GLES feasibility.

**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, target FCM 4, VNDK 31. Starting repository commit: `00350c2518c853f84e87b8f8ec565cc82129dd95`.

**Method:** Reviewed official Android/AOSP release documentation and Gitiles metadata. Delegated separate read-only G048–G052 investigations to Claude Haiku 5.5 with xhigh effort; the parent independently checked the QPR2 manifest hash, FCM enum/matrix listing and selected source revisions. No ADB command or device access occurred in this Wave 1 work. G049 and G052 researchers accessed an `aosp_arm64-exp` app-testing image by direct URL without completing the agreement step on the official GSI page. The published Android 17 GSI license limits use to application compatibility testing; this ROM-feasibility work is outside that stated purpose. No agreement was accepted. All image-derived findings are excluded from E168/E171, and no image, extracted XML or provider binary was added to Git. No further GSI artifact retrieval or use is planned for this goal.

**Observed:** E166 identifies Android 17 QPR2 as the latest AOSP QPR release branch on 2026-12-05 (SDK/API 37.2, CTS 17.2, 26Q4) and pins manifest head `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821`. Android 18 Beta 1 is tracked separately as the forward experimental target. The GSI release page still labels QPR2 images Beta.

**Observed:** E167 records `default.xml` SHA-256 `8b0658adb6eb4d90336edf5b955356936706e668cad3829dacf56778ce8a2fcb` (1,089 projects) and an `aosp_arm64` source product.

**Build blocker:** due to the host environment, unable to run the documented full source build. No sync or build occurred.

**Observed:** E168 finds no FCM 4 matrix in the checked QPR2 source set, which is a source-level upgrade gate under AOSP's FCM documentation. A formal QPR2 `checkvintf` result is unavailable. Any previous scratch output derived from the GSI image accessed without agreement is excluded.

**Observed:** E169 verifies that the checked QPR2 source matrix directory omits FCM 4. The Android common-kernel table marks Android 12/13 5.10 branches unsupported in Android 17 QPR1+, but the device has a plain non-GKI 5.10.43 kernel and that table does not classify its vendor-specific implementation. The research memo's earlier FCM count was corrected; the matrix listing, not that count, supports the FCM concern.

**Observed:** E170 finds QPR2 source snapshots and product configuration for VNDK 31–34. This does not establish that a candidate product packages every required provider, routes each Huawei dependency through generated namespaces, or loads the libraries at runtime. Android 17's ION deprecation also intersects E122's `libion.so` dependency; actual vendor use remains unknown.

**Observed:** E171 records source-level EGL property ordering, VNDK version routing and graphics matrix entries. The existing stock properties do not resolve the QPR2 loader path. Android 17 provider symbol compatibility remains unassessed; all image-derived import counts and provider claims are excluded.

**Inference:** Android 17 QPR2 is an identifiable source target. The existing evidence does not establish a formal QPR2 VINTF pass, support for the installed kernel, preservation of all VNDK 31 dependencies or accelerated Maleoon rendering.

**Not tested:** `repo sync`, Soong build, Android 17 official `checkvintf`, kernel build/requirements against exact release matrices, Android 17 system boot, graphics initialization, Vulkan, gralloc/mapper/HWC runtime, or any tablet state change.

**Goal status:** G047 complete for release identification; G048 build blocked; G049 formal VINTF assessment blocked; G050 incomplete with official policy blockers; G051 and G052 partial. Evidence E166–E171 contains citations, source pins, limitations and goal status.

**Independent review:** Claude Haiku 5.5 xhigh reviewed the initial evidence drafts, identified the GSI agreement condition, corrected source/product details and flagged overclaims. Source-only revisions were applied; no re-review after edits. No human validation recorded.

**Next:** Continue with source-only provider/VINTF analysis or inputs whose separate license expressly permits this OS feasibility work. Separately, build a source-complete QPR2 VINTF checker against the attributable E164 bundle. Do not query or modify the tablet for this step.


# 2026-12-05: Entry 167: QPR2 product and kernel source follow-up

**Goals:** G048, G050 and G051, clarify the generic ARM64 product outputs, package declarations and Android 12 5.10 kernel requirements present in the QPR2 source.

**Method:** Read-only Gitiles inspection of QPR2 `platform/build`, `platform/build/release` and `kernel/configs`, with file SHA-256 checks. Compared the kernel config requirements with E163's existing sanitized live/candidate results. No product build, GSI download or device query occurred.

**Observed:** E172 finds two ARM64 system products. `aosp_arm64` is the generic GSI product and requests VNDK snapshots 31–34 while disabling vendor, super and userdata image builds. `generic_system_arm64` builds a system image only and does not inherit the GSI VNDK settings. AOSP's base-system package list declares multiple `com.android.*` module names, but the final package/APEX closure was not resolved.

**Observed:** E173 finds the QPR2 branch still contains the S/5.10 kernel config set with `minlts="5.10.43"`. Its base and conditional fragments declare nine enabled settings that E163 records as missing from both live and candidate config inputs. The candidate also lacks `CONFIG_STACKPROTECTOR_STRONG=y`, which the live config has.

**Observed:** The QPR2 framework matrix `Android.bp` includes only FCM 7, 8, 202404, 202504 and 202604 for its Android 17 matrix set. Its Android 18 set adds 202704. Neither set includes FCM 4–6, and neither references the retained `kernel_config_s_5.10` module. E168 now records the build dependency evidence; E173 narrows the kernel-config comparison to the Android 12 launch baseline.

**Inference:** The existing kernel release meets the 5.10 minimum string but the recorded config inputs do not satisfy the compared S/5.10 requirements. This is not a QPR2 formal check or proof of boot failure. The QPR2 FCM 4 matrix remains absent per E168.

**Build blocker:** due to the host environment, unable to run a full Android 17 QPR2 product build.

**Goal status:** G048 source product comparison expanded, build blocked; G050 source config gaps identified, formal result incomplete; G051 VNDK product request confirmed, provider runtime compatibility partial. No GSI terms-dependent findings were used. No device state changed.

**Sources:** E172, E173, QPR2 source refs `platform/build` `db2af4273fbe327f4d082f92e42193fbbedc3d1`, `platform/build/release` `1dd4bb079b8d31788dded6bb16758b868944e225`, and `kernel/configs` `0fa04baabcdbb9583a8441936679932a81b325de`.

**Next:** Resolve the generated QPR2 kernel-matrix selection from source. Keep the full product build and formal VINTF/kernel run blocked until an appropriate build environment is available.


# 2026-12-05: Entry 168: QPR2 VNDK 31 source namespace trace

**Goals:** G051 and G052, resolve whether QPR2 source defines a linker path for the seven VNDK-SP names in the stock GLES dependency inventory.

**Method:** Read-only Gitiles inspection of pinned QPR2 `system/linkerconfig`, `build/soong`, `packages/modules/vndk` and `prebuilts/vndk/v31` source. Decoded and hashed four ARM64 list files, then compared exact names against E123. No GSI archive, provider binary, device query or tablet state change occurred.

**Observed:** E174 traces `ro.vndk.version` to `VENDOR_VNDK_VERSION`. When the v31 VNDK APEX exists, linkerconfig loads VNDK-SP, core, private and LLNDK lists from its `/etc` directory. It fills `VNDK_SAMEPROCESS_LIBRARIES_VENDOR` and `LLNDK_LIBRARIES_VENDOR` after subtracting the private list. `VNDK_USING_CORE_VARIANT_LIBRARIES` comes from the system's unversioned core-variant list, also minus the v31 private list.

**Observed:** All seven E123 names occur in the ARM64 v31 VNDK-SP list and none occurs in its LLNDK, VNDK-core or private list. In non-APEX linkerconfig, `sphal` links the VNDK-SP variable to the `vndk` namespace, which searches the versioned VNDK APEX path. This resolves the source-level admission question conditionally on the APEX and generated list files being present.

**Unknown:** The generated `/system/etc/vndkcorevariant.libraries.txt`, final product package closure, installed APEX contents, actual linker configuration, provider ABI and runtime resolution. The source inspection does not prove that a particular product instantiates the conditional route.

**Goal status:** G051 source-level namespace admission is conditionally supported for the seven names; package, provider ABI and runtime compatibility remain open. G052 provider comparison remains unassessed. The GSI terms condition is unchanged, and no binary-derived finding was used.

**Independent review:** GPT-6 Luna xhigh independently reproduced the variable flow and per-name list classification; it agrees with the conditional source-only conclusion. No human validation recorded.

**Sources:** [E174](../evidence/2026-12-05-g051-qpr2-vndk31-linker-admission.md), [E123](../evidence/2026-12-04-stock-gles-vndk-name-mapping.md), [E170](../evidence/2026-12-05-g051-vndk31-preservation.md), and [E172](../evidence/2026-12-05-g048-arm64-product-and-apex-closure.md).

**Next:** Treat the v31 namespace route as source-conditionally available. Use only provider inputs with terms that expressly permit this OS feasibility work; keep the full product build gated on a suitable build environment.


# 2026-12-05: Entry 169: QPR2 VNDK 31 providers and GLES candidate names

**Goals:** G051 and G052, verify QPR2 VNDK 31 provider build inputs and compare their pinned prebuilt exports with the stock GLES imports.

**Method:** Read the QPR2 VNDK 31 ARM64 module declarations, Soong APEX collection and package declaration. Reused the owner-authorized four-property read-only ADB guard and streamed only the E122 GLES file, requiring its SHA-256 to match E122. Fetched seven pinned public VNDK-SP provider files from Gitiles into process memory and parsed them with the existing ELF version audit. An initial Python `urllib` request failed certificate verification; the collector switched to curl with default TLS verification, then reproduced the counts. No GSI archive, extracted image, retained binary, raw symbol output or state-changing device command was used.

**Observed:** E175 verifies that all seven VNDK-SP names are declared as version 31 `vndk_prebuilt_shared` modules with `support_system_process: true`; QPR2 also declares `com.android.vndk.v31` and Soong's `apex_vndk` gathers the requested version's providers. This is a source build-graph path, not proof of a built or installed APEX.

**Observed:** The seven provider files yield 87 candidate matches among the 152 unversioned imports in E162: 46 have at least one non-weak candidate and 41 match only weak candidates. No candidate name appears in more than one of the seven files. The consumer digest and 270-import count match E122/E162. This compares names and binding classes only; it does not establish dynamic binding, signature compatibility or runtime resolution.

**Observed:** QPR2 source maps retain the version-label names required by E124. Compiled QPR2 provider definitions and hashes for the 118 versioned imports were not compared.

**Unknown:** Product inclusion of `com.android.vndk.v31`, final APEX contents, generated linker configuration, compiled LLNDK compatibility, framework/vendor VINTF result and all runtime graphics behavior remain open. The per-module licenses of the downloaded AOSP VNDK prebuilt files were not audited; no binary is redistributed.

**Goal status:** G051 advanced to source-graph and provider-input evidence; final package, namespace and runtime state remain unverified. G052 advanced to source-level route and candidate-name evidence; provider ABI and graphics behavior remain unverified. G048 remains blocked on a capable build environment; G049 has no formal QPR2 checkvintf verdict; G050 still has its FCM and kernel-policy concerns. All image-derived results from the earlier GSI access-condition deviation remain excluded.

**Independent review:** GPT-6 Luna xhigh reviewed the collector and evidence. It confirmed the `DT_NEEDED` scope, payload-limit wording and license caveats after edits; it did not run the collector. No human validation recorded.

**Sources:** [E170](../evidence/2026-12-05-g051-vndk31-preservation.md), [E174](../evidence/2026-12-05-g051-qpr2-vndk31-linker-admission.md), [E175](../evidence/2026-12-05-g051-qpr2-vndk31-provider-candidates.md), [E122](../evidence/2026-12-04-stock-gles-elf-dependency-screen.md), [E162](../evidence/2026-12-04-g020-per-symbol-elf-version-audit.md).

**Next:** Run E175's guarded collector after its independent review, then continue the source-complete QPR2 VINTF checker work for G049.


# 2026-12-05: Entry 170: Android 17 stable-channel correction

**Goal:** G047, distinguish the latest stable release channel from the latest AOSP source branch.

**Observed:** The official GSI release page lists Android 17 QPR1 as stable and QPR2 as Beta. Android Developers identifies QPR1 as SDK 37.1 and QPR2 as SDK 37.2. A read-only `git ls-remote --heads` query for `android17-qpr1-release`, `android17-qpr2-release` and `android-latest-release` returned QPR2 and `android-latest-release`; it returned no QPR1 branch ref.

**Correction:** The goalset's initial classification of QPR2 as the stable deployment target is not supported by the checked GSI status page. The registry now identifies QPR1 as the latest stable channel and keeps QPR2 as the latest AOSP source branch and Wave 1 feasibility target. The QPR1 manifest source remains unpinned. No GSI archive was accessed for this correction.

**Goal status:** G047 release status is updated. G048–G052 remain scoped to QPR2 feasibility; the stable-channel correction does not change their source findings.

**Sources:** [E166](../evidence/2026-12-05-android17-release-target.md), [release target registry](../docs/android-release-targets.md), [Android 17 QPR2 announcement](https://developer.android.com/blog/posts/android-17-qpr-2-is-live-in-aosp), [official GSI release page](https://developer.android.com/topic/generic-system-image/releases).

**Next:** Keep QPR2 labeled as a beta GSI channel and avoid promoting it as the stable deployment target until the official release status changes.


# 2026-12-05: Entry 171: Independent Wave 1 evidence review

**Goals:** G047–G052, reconcile the independent review with the current QPR2 evidence and preserve the limits of source-only findings.

**Review result:** The reviewer found most source citations and core conclusions supported. The current evidence records the stable QPR1 versus latest AOSP QPR2 distinction (E166), the ARM64 GSI-capable product source path (E167/E172), the QPR2 matrix build-dependency gap for FCM 4 (E168), the non-GKI limitation on ACK policy claims (E169), corrected VNDK list counts (E170), and source citations for EGL keys and required AIDL graphics entries (E171). E170/E172 establish source product configuration only; no claim about the downloaded image's APEX contents is retained.

**License/access-condition correction:** The GSI archive had been fetched by direct URL without completing the page's agreement step. The current Android 17 GSI license limits use to application compatibility testing, which does not cover this OS feasibility task. All image-derived results remain excluded from E168/E171, no GSI binary is committed, and no further GSI retrieval/use is planned for this goal. Continue with source-only analysis or inputs whose separate license expressly permits this work.

**Open items:** The earlier image-versus-source VNDK APEX discrepancy is not reconciled because all image-derived evidence is excluded. G049 remains a source-level FCM gate rather than a formal `checkvintf` result. G048 remains host-blocked; G050 remains incomplete; G051/G052 remain partial without product-generated linker configuration, compiled provider ABI results, VINTF closure or runtime behavior.

**Independent review:** Claude Haiku 5.5 xhigh provided the initial issue list. GPT-6 Luna xhigh follow-up found no remaining discrepancies in its nine checks; it identified build-host requirements text contrary to the repository privacy rule. That text and citation were removed. No human validation recorded.

**Goal status:** The review corrections are reflected in the current reports. No device access or state change occurred. Wave 1 is not complete: G047 is complete for release identification; G048 build is blocked; G049–G052 remain incomplete or partial as stated in the roadmap.

**Sources:** [E166](../evidence/2026-12-05-android17-release-target.md), [E167](../evidence/2026-12-05-g048-android17-source-build-feasibility.md), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), [E169](../evidence/2026-12-05-g050-android17-kernel-feasibility.md), [E170](../evidence/2026-12-05-g051-vndk31-preservation.md), [E171](../evidence/2026-12-05-g052-android17-maleoon-gles.md), [E172](../evidence/2026-12-05-g048-arm64-product-and-apex-closure.md), and [official Android 17 GSI release terms](https://developer.android.com/topic/generic-system-image/releases).

**Next:** Continue source-only work; do not access or use GSI artifacts for this OS feasibility goal absent a separate license that permits it. The full product build remains blocked: due to the host environment, unable to run a full Android 17 QPR2 product build.


# 2026-12-05: Entry 172: QPR2 checker source confirms the FCM 4 error gate

**Goal:** G049, strengthen the source-level explanation of the missing FCM 4 matrix gate without using a GSI image or checker binary.

**Method:** Retrieved `VintfObject.cpp` and `check_vintf.cpp` as Gitiles text at `system/libvintf` commit `4bb656a28cd971ec7577415d5b473624f9443075`; decoded and hashed both in memory. No device or image was accessed.

**Observed:** E168 finds no FCM 4 framework matrix in the QPR2 `hardware/interfaces` system-matrix build dependency list. The pinned `VintfObject::checkDeprecation` selects matrices matching the device manifest's target FCM and returns `NAME_NOT_FOUND` when none exists. It also scans `system_ext` and `product` matrix paths, so E168 alone does not prove the complete product set has no FCM 4 matrix. QPR2 `check_vintf.cpp` accumulates this result; the top-level classification also depends on earlier compatibility checks.

**Inference:** If the complete framework matrix set lacks FCM 4, the pinned checker source predicts a missing-framework-matrix error. No checker was executed, and the product's system_ext/product matrix outputs are unavailable, so G049's formal offline compatibility assessment remains incomplete.

**Goal status:** G049 advanced from a matrix-list observation to a source-verified expected checker path. Complete QPR2 framework VINTF outputs and an official source-built checker result remain unavailable. No GSI image-derived finding was used.

**Sources:** [E176](../evidence/2026-12-05-g049-qpr2-checkvintf-matrix-gate.md), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md).

**Next:** Continue the source-only cross-version matrix survey; preserve the formal G049 status as incomplete until a complete licensed framework input set is available.


# 2026-12-05: Entry 173: Cross-version FCM 4 source boundary

**Goal:** G049, determine when AOSP stops publishing the FCM 4 system matrix in the checked Android release branches.

**Method:** Queried pinned `hardware/interfaces` branch heads for Android 12–17 QPR2, fetched each `compatibility_matrices/Android.bp`, and fetched `compatibility_matrix.4.xml` where present. SHA-256 hashes and XML element counts are recorded in E177. No GSI artifact, output image, device input, or private artifact was used.

**Observed:** FCM 4 XML and its build module are present in the checked Android 12, 13, and 14 branches. Both are absent from the checked Android 15, Android 16, and Android 17 QPR2 branches. Android 15 is the earliest missing branch in this survey. The Android 12–14 files each contain 61 HIDL HAL entries; their required and optional counts differ.

**External:** AOSP's FCM lifecycle documentation says devices whose target FCM is outside a framework release's supported set cannot upgrade to that release. E005 records MLR-W09's target FCM as 4.

**Inference:** The source sequence supports treating the QPR2 system-matrix gap as an FCM upgrade gate. E176 shows the pinned checker returns a missing-matrix error if the complete framework matrix set lacks level 4. The product's system_ext/product matrix outputs are unknown, and no QPR2 checker was run.

**License scope:** The owner confirmed that no separately licensed Android 17 framework/provider output set is available for this task. The follow-up remained source-only. Findings from the previously accessed app-testing GSI remain excluded.

This input also applies to G052. E171 now records that no formal provider check is possible with the available source-only inputs. E175's pinned AOSP VNDK 31 provider candidates remain limited to name-level evidence; they are not a complete Android 17 provider output set.

**Independent review:** GPT-6 Luna xhigh reproduced E177's branch refs, file hashes, and XML counts. It confirmed the conditional G049 wording and requested that output-set availability be scoped to this task. Its follow-up also tightened E176's source references for the `SetErrorCode` and deprecation accumulation paths.

**Goal status:** G049 remains incomplete. No formal Android 17 VINTF verdict, HAL tuple comparison, or runtime result is claimed.

**Sources:** [E177](../evidence/2026-12-05-g049-cross-version-fcm4-source-survey.md), [E176](../evidence/2026-12-05-g049-qpr2-checkvintf-matrix-gate.md), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), and [AOSP FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm).

**Next:** Keep G049 formal status blocked until complete framework inputs with terms that permit this check become available. Continue source-only work meanwhile.


# 2026-12-05: Entry 174: QPR2 kernel matrix and VTS source path

**Goal:** G050, determine which 5.10 kernel config profile QPR2 attaches to its framework matrix and how the VTS kernel test consumes it.

**Method:** Queried the Android 17 QPR2 Gitiles sources and the `android-vts-17.2_r1` tag; decoded the pinned matrix, kernel-config, matrix-generator, libvintf and VTS files in memory and recorded hashes in E179. Compared the T/5.10 setting names with E163's sanitized live/candidate summary. No GSI output, private raw config, device query or state change was used.

**Observed:** The QPR2 Android 17 system matrix set has FCM 7, 8, 202404, 202504 and 202604. FCM 7 attaches `kernel_config_t_5.10`, whose conditional metadata sets `minlts=5.10.107`; the S/5.10 module is not attached. The matrix generator passes declared kernel-config outputs to `assemble_vintf` and installs the assembled matrix under `etc/vintf`.

**Observed:** T/5.10 contains the ten enabled config settings summarized in E173. E163 records nine as missing their enabled values in both live and candidate inputs, and `CONFIG_STACKPROTECTOR_STRONG=y` missing from the candidate only. The pinned VTS 17.2 `KernelCompatibility` test checks runtime kernel info against `GetFrameworkCompatibilityMatrix()`. QPR2 libvintf combines framework matrices from system, system_ext and product; the final installed product matrix is not available.

**Inference:** The retained 5.10.43 release is below the attached FCM 7 T/5.10 minimum of 5.10.107. With the recorded target FCM 4 and unspecified kernel FCM level, the pinned source path indicates a kernel compatibility problem if FCM 7 supplies the earliest applicable 5.10 entry. This remains conditional because the full generated framework matrix was not built or inspected and VTS did not run.

**Correction:** E173's S/5.10 config comparison remains an accurate source comparison, but launch API level alone did not establish QPR2 VTS profile selection. E179 documents the actual QPR2 matrix dependency and narrows the prior inference.

**Independent review:** GPT-6 Luna xhigh verified the E178 tuple counts and E179 matrix/VTS source path. It flagged E179's byte count and stale E173 selection wording; both were corrected, and the follow-up passed.

**Goal status:** G050 remains incomplete. The QPR2 source matrix and VTS path are identified; no formal kernel verdict, generated framework output, VTS run or boot result exists. G049 remains formally unavailable without a complete licensed matrix set. G051/G052 remain source-level partial assessments without an Android 17 provider output set. GSI image-derived findings remain excluded; no device state changed.

**Sources:** [E179](../evidence/2026-12-05-g050-qpr2-kernel-matrix-vts-path.md), [E173](../evidence/2026-12-05-g050-qpr2-5-10-kernel-configs.md), [E163](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), and [E177](../evidence/2026-12-05-g049-cross-version-fcm4-source-survey.md).

**Next:** Keep the VINTF and VTS conclusions conditional until complete Android 17 framework inputs with terms permitting this OS-feasibility check are available.


# 2026-12-05: Entry 175: QPR2 kernel requirement and graphics path refinement

**Goals:** G050 and G052, separate normative Android 17 kernel requirements from AOSP profile checks, and compare QPR2's source-level graphics routes with the retained main vendor manifest.

**Method:** Read the pinned QPR2 `kernel/configs` README and Android 17 CDD, then fetched and hashed QPR2 `frameworks/native` composer and gralloc sources. Source refs and hashes are recorded in E171 and E173. No device, GSI, provider output or binary was accessed.

**Observed:** The kernel-config README distinguishes required base config fragments from optional recommended settings, but its general launch-level upgrade discussion does not override E179's explicit QPR2 FCM 7 → T/5.10 matrix dependency. The Android 17 CDD separately defines MUST requirements and strongly recommended protections. E173 now records the requirements that can be separated from the available sanitized evidence, and does not treat the absence of `CONFIG_ARM64_SW_TTBR0_PAN` alone as a CDD failure because the CDD allows hardware PAN/PXN or equivalent implementations.

**Observed:** QPR2 SurfaceFlinger source selects the HIDL composer path for a non-AIDL service name and its HIDL client handles Composer 2.4. QPR2 gralloc source can use the HIDL mapper/allocator 2.x path when the product predicate does not require mapper 4 or newer. Those paths correspond to E001's main-manifest composer 2.4, passthrough mapper 2.1 and allocator 2.0 declarations. The product flag, complete vendor/ODM declarations, runtime service registration and load behavior remain unknown.

**Limit:** The owner confirmed that no separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks. All findings derived from the previously accessed app-testing GSI remain excluded. No formal QPR2 VINTF or provider result is claimed; no device or runtime work was performed.

**Independent review:** GPT-6 Luna xhigh checked E171's EGL, composer and gralloc source claims and their conditional comparison with E001. It confirmed that E173 separates CDD MUST requirements from strong recommendations and does not treat the missing SW-PAN symbol alone as a CDD failure. No further correction was requested. No human validation recorded.

**Goal status:** G050 remains incomplete pending complete generated matrices and formal validation. G052 remains partial at source-route and provider-name-candidate level. G049 remains formally unavailable without complete licensed framework inputs. G047 remains complete for release identification; G048's full build remains blocked.

**Sources:** [E171](../evidence/2026-12-05-g052-android17-maleoon-gles.md), [E173](../evidence/2026-12-05-g050-qpr2-5-10-kernel-configs.md), [E179](../evidence/2026-12-05-g050-qpr2-kernel-matrix-vts-path.md), [Android 17 CDD](https://source.android.com/docs/compatibility/17/android-17-cdd), and [QPR2 kernel-config README](https://android.googlesource.com/kernel/configs/+/0fa04baabcdbb9583a8441936679932a81b325de/README.md).

**Next:** Keep G049/G052 formal checks excluded until a separately licensed output set becomes available; continue only source analysis that can establish a bounded fact without those outputs.


# 2026-12-05: Entry 176: Android 17 kernel interface inventory

**Goal:** G050, map the Android 17 kernel interfaces and feature requirements relevant to the retained Huawei kernel against pinned QPR2 source profiles and sanitized existing evidence.

**Method:** Fetched and hashed the QPR2 `kernel/configs` T/5.10 module, base config and conditional XML at commit `0fa04baabcdbb9583a8441936679932a81b325de`. Reviewed the Android 17 CDD, Memory Limiter, graphics synchronization, ZRAM writeback, ION release note and DMA-BUF documentation. Compared only against E004, E061, E122 and E163 summaries; no raw config or new device data was accessed.

**Observed:** E179 shows the QPR2 Android 17 FCM 7 system matrix attaches T/5.10 with minimum 5.10.107; the target declares FCM 4, and the complete generated product matrix is unavailable. E180 records T/5.10's Binder, cgroup, sync and security settings with this conditional source applicability stated explicitly.

**Observed:** Android 17 Memory Limiter documentation requires cgroup v2 with the memory controller and required controls. `CONFIG_CGROUPS=y` appears in the QPR2 profile, but neither E004 nor E163 establishes cgroup v2 mode, memory-controller state, control-file permissions or per-process activation. This is an unresolved platform requirement, not an observed device failure.

**Observed:** The Android 17 release note says ION is unsupported and vendor code attempting ION use should fail. E122 records `libion.so` in the stock GLES dependency list, which establishes a link dependency only. Runtime ION use, DMA-BUF heap support and graphics fences remain unknown. Per-process ZRAM writeback is documented as a feature with separate prerequisites, not a baseline result in this evidence.

**Correction:** E180 keeps QPR2 T/5.10 config assertions, Android 17 CDD MUST clauses, platform documentation and strongly recommended protections as separate categories. It does not interpret missing `CONFIG_ARM64_SW_TTBR0_PAN` alone as a CDD violation because the CDD permits hardware PAN/PXN or equivalent implementations.

**Goal status:** G050 remains incomplete. Binder device list, cgroup/memory-controller behavior, graphics fence support, ION use, ZRAM feature state, generated product matrices, formal VTS, and custom non-GKI feasibility remain unresolved. No device, GSI or runtime action occurred.

**Independent review:** GPT-6 Luna xhigh verified the QPR2 branch SHA and T/5.10 hashes, checked the CDD/platform classifications and conditional device conclusions, and requested one privacy wording clarification. E180 now explicitly says no private device config was opened or reproduced; the reviewer confirmed the correction. No human validation recorded.

**Sources:** [E180](../evidence/2026-12-05-g050-android17-kernel-interface-inventory.md), [E179](../evidence/2026-12-05-g050-qpr2-kernel-matrix-vts-path.md), [E173](../evidence/2026-12-05-g050-qpr2-5-10-kernel-configs.md), [E163](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), and [Android 17 Memory Limiter guidance](https://source.android.com/docs/core/perf/memory-limiter).

**Next:** Keep G050 at source-inventory level until attributable system/system_ext/product matrices and applicable, permitted validation inputs are available.


# 2026-12-05: Entry 177: QPR2 Vulkan driver-name route

**Goal:** G052, determine whether the QPR2 Vulkan loader source recognizes the stock driver's property and filename route.

**Method:** Fetched and hashed `frameworks/native/vulkan/libvulkan/driver.cpp` at QPR2 commit `593e3052380a5890d9c5fcefcda1e7275f6a2c01` and `system/linkerconfig/contents/namespace/sphal.cc` at `9568790a80c6e3ff4d395bd34db66f0f1dd11327`. Compared their source paths with the already sanitized E070 property and E072 library basename. No device query, GSI or provider output was used.

**Observed:** The QPR2 loader checks `ro.hardware.vulkan` before `ro.board.platform` and constructs `vulkan.<value>.so`. When `ro.vulkan.apex` is unset, the built-in driver uses `android_load_sphal_library`; when set, it loads through the exported APEX namespace with `android_dlopen_ext`. Its `sphal` namespace searches `/vendor/${LIB}/hw`. E070 records `ro.hardware.vulkan=hvgr_v200`; E072 records `vulkan.hvgr_v200.so` in the stock vendor hardware-library directories. This is a conditional source-level route, not proof of driver loading. E171 records source hashes and citations.

**Limit:** The `ro.vulkan.apex` value, property persistence under QPR2, generated linker configuration, Vulkan library contents, dependencies and initialization are unknown. This is a property/name/search-path match only. No Vulkan compatibility or accelerated-rendering claim follows.

**Goal status:** G052 remains partial. The source-level driver-name route is identified; the licensed provider output set, library ABI and runtime behavior remain unavailable or untested. No GSI-derived evidence was used.

**Independent review:** GPT-6 Luna xhigh verified the pinned Vulkan source hashes and requested that the `ro.vulkan.apex` condition be stated; E171 and this entry now include that distinction. No human validation recorded.

**Sources:** [E171](../evidence/2026-12-05-g052-android17-maleoon-gles.md), [E070](../evidence/2026-12-03-mlr-w09-4.3.0.118/E070-live-hvgr-gpu-match.md), [E072](../evidence/2026-12-03-mlr-w09-4.3.0.118/E072-vendor-graphics-library-names.md), and [QPR2 `sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/9568790a80c6e3ff4d395bd34db66f0f1dd11327/contents/namespace/sphal.cc).

**Next:** Keep Vulkan at source-route level until a permitted Android 17 provider set is available.


# 2026-12-05: Entry 178: QPR2 graphics matrix source screen

**Goal:** G052, map the Android 17 QPR2 graphics HAL matrix requirements and compare them with the retained sanitized MLR-W09 main vendor-manifest inventory.

**Method:** Confirmed the pinned QPR2 `hardware/interfaces` revision, fetched and hashed the Android 17 FCM 7, 8, 202404, 202504 and 202604 matrix XML as public source text, and parsed graphics HAL format/version/interface/instance/optional fields. Compared these rows with E001's sanitized main-manifest inventory. No GSI, binary, private raw XML or device input was accessed.

**Observed:** The checked Android 17 QPR2 source set has mandatory graphics rows for HIDL allocator/composer/mapper at FCM 7, AIDL allocator/composer3 rows at FCM 7 and 8, and AIDL allocator/composer3 rows at FCM 202404, 202504 and 202604. E001's main manifest matches three HIDL rows at FCM 7 and the HIDL mapper row at FCM 8; it has no AIDL graphics rows. FCM 202404 and above show two required AIDL rows not found in E001.

**Limit:** E001 does not include vendor fragments or ODM, so these are main-manifest inventory results only. The device declares FCM 4, which is absent from the checked Android 17 QPR2 system-matrix source/build set (E168/E177). The higher-level comparisons do not provide a formal device compatibility verdict.

**License:** The owner confirmed that no separately licensed Android 17 framework/provider output set is available. All results derived from the previously accessed app-testing GSI remain excluded; this entry uses public AOSP source and the already sanitized E001 inventory only.

**Goal status:** G052 remains partial. E181 adds a bounded source matrix screen; a formal VINTF result, provider ABI comparison, generated product linker configuration and runtime graphics validation remain unavailable or untested.

**Independent review:** GPT-6 Luna xhigh verified E181's matrix hashes, tuples, optionality and the QPR2 HIDL version rule. The QPR2 `VersionRange.h` pin was added after review. No human validation recorded.

**Sources:** [E181](../evidence/2026-12-05-g052-qpr2-graphics-matrix-source-screen.md), [E001](../evidence/2026-12-02-mlr-w09-4.3.0.118/hal-inventory.tsv), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), and [E177](../evidence/2026-12-05-g049-cross-version-fcm4-source-survey.md).

**Next:** Keep the higher-level graphics tuple comparison labeled as source context until the complete, permitted product framework and vendor/ODM inputs are available.


# 2026-12-05: Entry 179: Retained Huawei kernel source interface screen

**Goal:** G050, compare the retained Huawei kernel source defconfig and selected implementation paths with Android 17 kernel-interface requirements.

**Method:** Read selected source files from the retained Huawei kernel tree, whose official HarmonyOS 4.3.0 archive provenance is recorded in E085 and whose full kernel subtree match is recorded in E149. Hashed the selected defconfig and implementation files, then compared allowlisted config settings with QPR2 T/5.10 sources and Android 17 guidance. No device query, build, raw device config, GSI or framework/provider output was used.

**Observed:** The retained source `merge_charlotte_defconfig` enables `CGROUPS`, `MEMCG`, and `MEMCG_SWAP`; its cgroup v2 implementation registers `memory.high`, `memory.max`, and `memory.swap.max` in the default hierarchy. It also enables `SYNC_FILE`. This is source-level feasibility for Android 17's documented memory-control interfaces and kernel sync-file support.

**Observed:** The selected source defconfig disables Binderfs and generic DMA-BUF heaps, while enabling ION. The corresponding Binderfs, generic heap and ION code exists in the tree. Android 17's release note says vendor code attempting ION use should fail; E122's `libion.so` dependency alone does not establish that the GLES driver calls ION. ZRAM is enabled, but writeback is disabled and the source screen found no per-process Android 17 writeback interface identifiers.

**Limit:** E085/E149 anchor the source package and kernel subtree, but the archive-to-firmware `.118` mapping is unknown. A source defconfig is not the effective firmware configuration. E004/E163 remain the only retained live-config evidence, and neither establishes cgroup2 mounting, memory-controller permissions, ION usage, DMA-BUF heap behavior, sync-file driver integration, or ZRAM writeback behavior.

**Goal status:** G050 remains incomplete. This source screen adds positive cgroup v2 interface evidence and identifies Binderfs/ION source-profile differences; it does not establish QPR2 compatibility, formal VTS, or boot feasibility.

**Independent review:** GPT-6 Luna xhigh verified the Huawei source additions and nine of ten selected-file hashes, found the Binderfs hash typo, and requested a cgroup source-line clarification. Both corrections are recorded in E180. No human validation recorded.

**Sources:** [E180](../evidence/2026-12-05-g050-android17-kernel-interface-inventory.md), [E085](../evidence/2026-12-03-huawei-opensource-archive-comparison.md), [E149](../evidence/2026-12-04-g008-original-clang-archive-recovery.md), [E163](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), and [Android 17 Memory Limiter guidance](https://source.android.com/docs/core/perf/memory-limiter).

**Next:** Keep source defconfig observations separate from firmware runtime claims until attributable firmware-specific evidence is available.


# 2026-12-05: Entry 180: QPR2 LLNDK source-map label screen

**Goal:** G052, determine which source-map checks remain possible for the stock GLES versioned imports without an Android 17 compiled provider output set.

**Method:** Rechecked the five pinned QPR2 version maps and compared their label sets with E124's per-library version-needs labels. Hashes and exact source pins are recorded in E175. This step used public source text and sanitized evidence only; no raw symbol names, GSI, provider ELF, device query or image output was accessed.

**Observed:** Each label recorded in E124 is present in its corresponding QPR2 source map: `LIBC`/`LIBC_N` for libc; `LIBC` for libdl and libm; `LIBLOG` for liblog; and `LIBNATIVEWINDOW`/`LIBNATIVEWINDOW_PLATFORM` for libnativewindow.

**Limit:** This is a library/label-set check. E160/E162 do not retain per-import symbol identifiers, so source-map membership cannot be matched per symbol. Text maps also do not establish compiled provider exports, hashes, generated linker namespaces or runtime binding. E175's VNDK 31 snapshot name candidates are not a compiled Android 17 provider output.

**Owner input:** No separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks; all findings from the earlier app-testing GSI remain excluded.

**Goal status:** G052 remains partial; source-map label presence is established, not per-symbol or provider ABI compatibility.

**Independent review:** GPT-6 Luna xhigh verified the map hashes and label presence and confirmed that no per-symbol conclusion follows without identifiers. No human validation recorded.

**Sources:** [E171](../evidence/2026-12-05-g052-android17-maleoon-gles.md), [E175](../evidence/2026-12-05-g051-qpr2-vndk31-provider-candidates.md), [E124](../evidence/2026-12-04-stock-gles-version-label-screen.md), and [E162](../evidence/2026-12-04-g020-per-symbol-elf-version-audit.md).

**Next:** Keep the versioned-import finding at source-map label level until sanitized per-import identifiers and a permitted compiled Android 17 provider set are available.


# 2026-12-05: Entry 181: QPR2 VNDK 31 system-image dependency

**Goal:** G051, determine whether the pinned QPR2 `aosp_arm64` system-image source explicitly depends on the VNDK 31 APEX.

**Method:** Rechecked the QPR2 `platform/build` and `platform/build/soong` branch SHAs, then fetched and hashed `aosp_arm64.mk`, `gsi_release.mk`, `target/product/gsi/Android.bp`, `core/soong_config.mk`, the Soong filesystem implementation, and the VNDK APEX declaration. This was read-only public source inspection; no GSI, output image, provider binary or device state was accessed.

**Observed:** `aosp_arm64.mk` selects `aosp_system_image`. That image inherits `android_gsi_defaults`, whose literal `deps` list includes `com.android.vndk.v31` through `.v34`. The same product inherits `gsi_release.mk`, which requests extra VNDK snapshots 31–34; `core/soong_config.mk` exports that variable separately to Soong. The Soong filesystem source defines the image module as packaging dependencies and their transitive dependencies. E182 records the source pins, hashes and excerpts.

**Inference:** QPR2 source therefore contains a package-relevant dependency path from the selected `aosp_arm64` system image to the VNDK 31 APEX module. The direct dependency list is a separate source declaration from `PRODUCT_EXTRA_VNDK_VERSIONS`.

**Limit:** No product resolution or build was run, and no separately licensed Android 17 framework/provider output set is available. Actual APEX inclusion and contents, generated linker configuration, provider ABI, formal VINTF outcome and runtime behavior remain unknown or untested. All GSI image-derived findings remain excluded.

**Goal status:** G051 advances to source-declared image dependency evidence; package output and compatibility remain partial. G048's full product build remains blocked: due to the host environment, unable to run a full Android 17 QPR2 product build. No device state changed.

**Independent source cross-check:** GPT-6 Luna xhigh independently traced the product and Soong dependency path and confirmed the distinction between the variable and literal image dependencies. No human validation recorded.

**Sources:** [E182](../evidence/2026-12-05-g051-qpr2-vndk31-system-image-dependency.md), [E172](../evidence/2026-12-05-g048-arm64-product-and-apex-closure.md), [E174](../evidence/2026-12-05-g051-qpr2-vndk31-linker-admission.md), and [E175](../evidence/2026-12-05-g051-qpr2-vndk31-provider-candidates.md).

**Next:** Keep G051 at source-declared dependency level until a permitted product output set can establish actual APEX contents and generated linker configuration.


# 2026-12-05: Entry 182: QPR2 libvintf HAL matrix semantics

**Goals:** G049 and G052, check whether the QPR2 framework graphics matrix rows support a formal missing-HAL conclusion from E001.

**Method:** Read and hash `MatrixHal.h`, `parse_xml.cpp`, `HalManifest.cpp`, `VintfObject.cpp`, `check_vintf.cpp`, `CompatibilityMatrix.h`, `CompatibilityMatrix.cpp`, and `LibVintfTest.cpp` at QPR2 `platform/system/libvintf` commit `4bb656a28cd971ec7577415d5b473624f9443075`. Opened the Android compatibility-matrix documentation. No GSI, image output, provider binary, new device query, or private raw manifest was used. E001's existing sanitized main-manifest inventory was consulted for comparison scope.

**Observed:** `MatrixHal` has no `optional` field, and the QPR2 XML parser does not read that attribute. QPR2 can combine higher-level HAL rows as optional for target FCM 4. The pinned runtime `checkCompatibility` path compares sepolicy and kernel data for the device manifest; it does not compare HAL-row presence. A pinned `FullCompat` unit test confirms that a device manifest can omit a HAL listed in its framework matrix and still pass this method. `check_vintf --check-compat` also calls `checkDeprecation`, which returns `NAME_NOT_FOUND` if the complete loaded matrix set has no exact target-level matrix. The checked system matrices lack FCM 4, but system_ext and product inputs remain unknown. `check_vintf --check-one /system` instead checks source HAL metadata against framework matrix fragments and checks that matrix interfaces have source definitions.

**External:** The Android compatibility-matrix documentation describes framework matrix HAL rows as requirements. It says `optional` is deprecated after Android 15 and has no effect, and tests should enforce requirements for installed HALs.

**Correction:** E181 previously treated every QPR2 row as a mandatory device-side check based on the `optional` attribute. E183 withdraws that inference. E181 now reports source-declared rows and a limited comparison with E001. E178's Android 12–14 FCM 4 optional and required counts remain scoped to those pinned matrices. E171 says the lack of AIDL rows in E001 is not a formal device mismatch. This does not establish that Android 17 can run without those HALs.

**Limit:** E001 contains the main vendor manifest only. The checked QPR2 system-matrix sources lack FCM 4; system_ext and product inputs remain unknown. The owner reports that no separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks. The documentation points to tests for installed-HAL requirements, but no applicable QPR2 graphics test was identified or run.

**Goal status:** G049 remains without a formal QPR2 VINTF verdict. G052 remains a source-level graphics and provider assessment. GSI-derived results remain excluded; no device state changed.

**Independent review:** GPT-6 Luna xhigh reviewed the matrix merge, exact-level deprecation check, compatibility method, and source-check paths. The review prompted corrections to the target-matrix description and the scope of the E178/E181 wording; the parent applied them and rechecked the source ranges. No human validation recorded.

**Sources:** [E183](../evidence/2026-12-05-g052-qpr2-libvintf-matrix-semantics.md), [E181](../evidence/2026-12-05-g052-qpr2-graphics-matrix-source-screen.md), [E171](../evidence/2026-12-05-g052-android17-maleoon-gles.md), and [Android compatibility-matrix documentation](https://source.android.com/docs/core/architecture/vintf/comp-matrices).

**Next:** Keep the HAL comparison at source-inventory level until applicable generated matrices and complete, permitted device inputs are available.


# 2026-12-05: Entry 183: QPR2 higher-level kernel matrix behavior

**Goal:** G050, determine whether QPR2 carries higher-level kernel requirements into the combined matrix for a device that declares FCM 4.

**Method:** Rechecked `CompatibilityMatrix.cpp`, `VintfObject.cpp`, `KernelInfo.cpp`, and `Level.h` at QPR2 `platform/system/libvintf` commit `4bb656a28cd971ec7577415d5b473624f9443075`. Compared the pinned source path with E179's QPR2 T/5.10 matrix trace and E163's sanitized kernel metadata. No device query, GSI, output image, or provider binary was used.

**Observed:** The QPR2 matrix combiner makes HAL and XML rows from levels above the target FCM optional, but still adds their kernel rows. `VintfObject` combines loaded system, system_ext, and product matrix fragments using the device manifest's FCM. `KernelInfo` rejects matching R-or-later kernel requirements when the device manifest omits the kernel FCM, before checking the minLTS value.

**Inference:** If the generated matrix set includes the FCM 7 T/5.10 requirement, E163's kernel metadata is expected to fail the source path because it records no kernel FCM. If an explicit kernel FCM selects that T/5.10 group, the recorded 5.10.43 version is below its 5.10.107 minimum. This is a conditional source result, not a generated-matrix or VTS result.

**Limit:** The complete generated system/system_ext/product matrix set was not available. No `checkvintf`, VTS, build, or device operation ran. The common-kernel ACK note does not classify this non-GKI Huawei kernel.

**Goal status:** G050 has a conditional source-level kernel blocker. The formal framework matrix, VTS outcome, and non-GKI boot feasibility remain unknown.

**Independent review:** GPT-6 Luna xhigh rechecked the matrix merge and kernel-level behavior against the pinned source. No human validation recorded.

**Sources:** [E179 QPR2 kernel matrix and VTS path](../evidence/2026-12-05-g050-qpr2-kernel-matrix-vts-path.md), [E163 sanitized kernel metadata](../evidence/2026-12-04-g016-kernel-inclusive-vintf.md), and QPR2 [`CompatibilityMatrix.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/CompatibilityMatrix.cpp#L336-L434), [`VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/VintfObject.cpp#L181-L252), [`KernelInfo.cpp`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/KernelInfo.cpp#L71-L164), and [`Level.h`](https://android.googlesource.com/platform/system/libvintf/+/4bb656a28cd971ec7577415d5b473624f9443075/include/vintf/Level.h#L40-L45).

**Next:** Keep the kernel conclusion conditional until the complete generated QPR2 matrix set and corresponding test output can be examined under permitted terms.


# 2026-12-05: Entry 184: QPR2 product and system_ext matrix paths

**Goal:** G049, determine whether an explicit product or system_ext FCM 4 matrix could satisfy the QPR2 checker's exact target-level gate.

**Method:** Read and hash the QPR2 `hardware/interfaces`, `platform/build`, `system/libhidl`, and `system/libvintf` source paths pinned in E184. Inspected the `aosp_arm64` generic product chain, product/system_ext image defaults, product matrix generator, libvintf matrix directory loader, `checkDeprecation()`, and matrix combine path. Public AOSP documentation describes product and system_ext framework matrices. No build, GSI, output binary, device query, private XML or runtime test was used.

**Observed:** QPR2 system matrix sources have FCM 7, 8, 202404, 202504 and 202604, with no FCM 4. The generic ARM64 product includes the product-matrix module, but the generator produces no output if `DEVICE_PRODUCT_COMPATIBILITY_MATRIX_FILE` is unset. The generic system_ext image defaults include a system_ext manifest and no FCM module. libvintf searches system, system_ext and product directories. `checkDeprecation()` selects an explicitly matching FCM level before matrix combination; an unspecified-level product/system_ext fragment does not satisfy the exact-level gate by itself. An explicit FCM 4 fragment in either partition could satisfy it.

**Inference:** The default generic AOSP product path does not add an FCM 4 product or system_ext matrix. This does not resolve the exact-level result for a future MLR-W09 build because its device-specific product configuration and generated matrices are unavailable.

**Owner input:** No separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks. All findings derived from the earlier app-testing GSI remain excluded.

**Goal status:** G049 remains incomplete without a formal QPR2 checker result. The source-level FCM gate is now bounded to the complete generated set, including custom product and system_ext matrices. No device state changed.

**Independent review:** GPT-6 Luna xhigh traced the product/system_ext load path and the exact-level versus combined-matrix distinction; the parent independently checked the cited libvintf control flow and key product source lines. No human validation recorded.

**Sources:** [E184](../evidence/2026-12-05-g049-qpr2-product-systemext-matrix-path.md), [E168](../evidence/2026-12-05-g049-android17-vintf-assessment.md), [E176](../evidence/2026-12-05-g049-qpr2-checkvintf-matrix-gate.md), [E183](../evidence/2026-12-05-g052-qpr2-libvintf-matrix-semantics.md), and the [AOSP VINTF matrix documentation](https://source.android.com/docs/core/architecture/vintf/comp-matrices).

**Next:** Keep G049 formal status incomplete until a complete, permitted framework matrix set and attributable MLR-W09 inputs are available.


# 2026-12-05: Entry 185: G050 FCM conclusion narrowed to available source inputs

**Goal:** G050, assess the Android 17 QPR2 kernel path without treating the absence of an FCM 4 system matrix as proof about all product inputs.

**Correction:** E169 now incorporates E184. The checked system-matrix sources lack FCM 4, and the generic `aosp_arm64` chain provides no FCM 4 product or system_ext matrix by default. A device-specific product or system_ext source could add an explicit FCM 4 matrix. Because the MLR-W09 product inputs are unavailable, the complete target-FCM gate is unresolved.

**Interpretation:** E179 still identifies the FCM 7 T/5.10 profile and its `minlts=5.10.107`, with kernel-FCM handling that may reject the recorded 5.10.43 case before config evaluation. This remains conditional on the complete generated matrix set. The common-kernel ACK table does not classify Huawei's non-GKI kernel.

**Owner input:** No separately licensed Android 17 framework/provider output set is available for formal G049/G052 checks. All findings derived from the previously accessed app-testing GSI remain excluded. This correction uses pinned public source only.

**Goal status:** G050 remains incomplete. The source review does not support a compatibility claim, but it does not establish a boot failure. No VTS, build, device or runtime check was performed.

**Sources:** [E169](../evidence/2026-12-05-g050-android17-kernel-feasibility.md), [E179](../evidence/2026-12-05-g050-qpr2-kernel-matrix-vts-path.md), and [E184](../evidence/2026-12-05-g049-qpr2-product-systemext-matrix-path.md).

**Next:** Keep the kernel result conditional until the complete MLR-W09 product/system_ext matrix inputs and a permitted validation set are available.


# 2026-12-05: Entry 186: Wave 1 source-only closeout

**Goals:** G048–G052, finish the permitted source-only review after the owner confirmed that no separately licensed Android 17 framework/provider output set is available.

**Correction:** E175 no longer references an image-derived `libdl` weak-export result. Its VNDK 31 snapshot candidates are explicitly limited to source-available snapshot inputs, not a product-built Android 17 provider set. E168, E171, E175 and E183 exclude all findings derived from the app-testing GSI.

**Observed:** E184 shows that the standard QPR2 `aosp_arm64` source chain supplies no FCM 4 product or system_ext matrix by default. A custom product or system_ext matrix could provide an explicit FCM 4 entry, so the complete MLR-W09 matrix set remains unknown. E169 now states the kernel conclusion at the same conditional level.

**Validation:** `git diff --check` passed. `scripts/validate_evidence_links.py` checked 183 Markdown files with no broken local links. `scripts/validate_evidence_references.py` resolved all 175 visible evidence references to 181 records. `scripts/audit_public_evidence.py` checked 191 public evidence text files and found no configured privacy markers or private artifacts.

**Goal status:** The source-only records and roadmap are updated. G048 still lacks a full product build. G049 has no formal QPR2 VINTF result. G051 lacks a resolved product package and generated namespace. G052 lacks an attributable product-built provider set and runtime results. The Wave 1 goal is blocked on external inputs; no device, GSI, build or runtime operation occurred in this closeout.

**Sources:** [Wave 1 roadmap status](../docs/roadmap.md#android-17-qpr2-wave-1-status), [E175](../evidence/2026-12-05-g051-qpr2-vndk31-provider-candidates.md), [E169](../evidence/2026-12-05-g050-android17-kernel-feasibility.md), and [E184](../evidence/2026-12-05-g049-qpr2-product-systemext-matrix-path.md).

**Next:** Resume formal checks only when a separately licensed framework/provider output set or a capable Linux build host becomes available. Keep all GSI-derived findings excluded.


# 2026-12-05: Entry 187: Gate-first cycle decision package

**Goals:** G053, G054, G066, and G065. Close the source and documentation cycle without device access or state changes.

**Baseline and ending commit:** `aec7308981da057f2ea7ad15ebf5585434711dbe` at both start and end. `HEAD` and `origin/main` still match. The branch remains `main`. No commit or push was made. Local evidence records E185–E187 and this journal entry are uncommitted.

**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2). Other models and firmware remain out of scope.

## Decision summary

**Recommended mode:** Mode B — Maintained archive, the goalset default after G054 is BLOCKED. Stop new offline engineering and evidence generation until the owner records a decision or a documented tripwire fires. Archive maintenance and a tripwire check at an owner-selected interval remain available.

**Release ceiling:** The actual MLR-W09 ceiling is **undetermined**. Android 14 is the highest checked release with FCM 4 in system source. Its T/5.10 profile has a 5.10.107 minimum when selected, above the retained 5.10.43 kernel. Complete product matrices and generated kernel results are unavailable. See [E185](../evidence/2026-12-05-g053-release-ceiling.md).

**Boot and restoration:** G054 is **BLOCKED**. No lawful, model-specific boot path and verified restoration route were established for MLR-W09 on firmware `.118`. Gate D stays **BLOCKED**. Physical deployment is **NO-GO**. See [E186](../evidence/2026-12-05-g054-boot-authorization-restoration-decision.md).

## Goal status and outputs

| Goal | Status | Result |
|---|---|---|
| G053 | COMPLETE_SCOPED | Compared Android 12 through 17 QPR2 source requirements, pinned the checked repositories, and left the actual ceiling undetermined. E185 is within the eight-entry budget. |
| G054 | BLOCKED | One bounded pass per public source class found no authorized MLR-W09 boot path with verified restoration. E186 is within the six-entry budget. |
| G066 | COMPLETE_SCOPED | Recorded validators and tests in E187. Prepared an owner-applied README/evidence-index/roadmap patch proposal; no README or roadmap file was changed. E187 uses the one-entry budget. |
| G065 | COMPLETE_SCOPED | This entry records the reviewed decision package. No device action or release claim was made. |

**Repository readiness:** The index proposal contains 177 sorted evidence records through E187. The current README lists 155 entries through E165. The roadmap proposal shortens 17 goal evidence cells and four phase-status cells longer than 250 characters. The proposed unified diff has SHA-256 `a48446724aad4e98be764b05939532e8e66d9aab4fe831432d90705c9baff4a3`; `git apply --check` passed. The patch remains outside the repository for the owner to apply.

**Executed validation:** The three repository validators passed: 186 Markdown files with no broken local links; 178 visible evidence references resolved to 183 records; 194 public evidence text files with no configured privacy marker or private artifact. The three test directories passed 86 + 8 + 10 = 104 existing tests. A focused 29-test run also passed after correcting the invocation directory. The failed initial invocation was an import-path error, not a test failure. E187 records commands and outputs.

## Technical findings and corrections

- E177 and E185 show FCM 4 in checked Android 12, 13, and 14 system source, with no FCM 4 in the checked Android 15, 16, or Android 17 QPR2 source. The Android 14 row is a source candidate, not a device compatibility result.
- The Android 12 kernel-inclusive VINTF input remains `INCOMPATIBLE` under E163/E164. The Android 13–14 5.10.107 profile is conditional on selected generated inputs; it is not a generated MLR-W09 result.
- E185 pins Android 13–14 `sphal.cc`, `vndk.cc`, `gsi_release.mk`, and the VNDK 31 library list. It confirms source-level VNDK 31 snapshot requests and seven VNDK-SP names, not a built APEX or runtime resolution.
- E122's `libion.so` dependency does not prove ION API use. Runtime ION or DMA-BUF behavior remains unknown.
- The current official GSI listing shows Android 17 and QPR1 stable, QPR2 and QPR3 Beta, with QPR3 the latest listed beta. This is GSI channel status, not a source-availability or MLR-W09 target claim.
- The independent review found that the first E185 draft omitted the QPR3 Beta result and Android 13–14 VNDK/linker source pins. E185 now records both corrections. The reviewer re-fetched all 12 Android 12–14 selected files and matched the recorded SHA-256 values.
- The independent reviewer opened the generic Huawei restore page and saw generic HiSuite/eRecovery guidance that did not name MLR-W09 or `.118`. This differed from the browser error recorded in E186 but did not change the restoration conclusion.

## Gate and blocker status

| Gate | Status | Blocking input |
|---|---|---|
| A — Lawful source and artifacts | Partial | Per-file license coverage and a separately licensed framework/provider output set remain unavailable. |
| B — Reproducible device product | Not demonstrated | No device-specific product build or attributable generated artifacts. |
| C — Offline compatibility | Incomplete | Full product matrices, provider closure, policy, and API artifact checks are absent. |
| D — Authorized boot and recovery | **Blocked** | No authorized exact-model route and verified restoration package/path. |
| E — Native boot | Not tested | Depends on Gate D and separate owner approval. |
| F — Hardware and security | Not tested | No authorized native boot or hardware validation. |
| G — Modern APIs | Not tested | No generated target build or native device execution. |
| H — Safe installation and release | Not demonstrated | Authorization, restoration, licensing, independent human validation, and a tested install path are missing. |

## Alternatives, reversibility, and risk

| Mode | Assessment | Reversibility and risk | Change condition |
|---|---|---|---|
| A — Engineering | Not recommended while Gate D is blocked and the release ceiling is undetermined. Source work does not authorize boot or installation. | Returning to an archive is administratively reversible. Any future device action carries unacceptable unverified recovery risk under current evidence. | A public tripwire establishes a model-specific authorized path and verified restoration; the owner separately decides to enter engineering. |
| B — Maintained archive | Recommended by G054 and the goalset default. It preserves the tablet and the useful negative decision. | Reversible by owner decision or a tripwire. No device risk when no device operation is made. | Reopen G054 only when a listed public tripwire appears, then perform one bounded pass. |
| C — Pivot | Not selected. It would change safety rules, device, or target and requires a new goalset. | The research scope can be changed, but a new target introduces new evidence and hardware risks. | Owner explicitly chooses a different device or rules. |

**Offline engineering:** **NO-GO** for new builds, ROM engineering, or evidence generation under Mode B. Archive maintenance and tripwire checks are allowed at the owner's chosen interval. **Physical deployment:** **NO-GO**, separately from the offline decision.

## Ranked human-validation list

1. **Gate D and restoration, highest consequence.** Re-run the four source-class queries in E186, open the cited public documentation, and check that any proposed route names the exact model and firmware and identifies a verified restore target. Do not infer absence from inaccessible records. Stop after one bounded pass; do not query or change the tablet.
2. **Release ceiling and source pins.** Re-run E185's `git ls-remote` commands and Gitiles SHA checks, compare FCM 4 files, kernel profiles, API levels, and VNDK linker inputs, then verify whether complete generated MLR-W09 matrices exist under permitted terms. Stop before claiming a product result without those inputs.
3. **Android 12 reference VINTF result.** With the private hash-bound manifest available, run the five E164 reproduction commands: `validate`, metadata, live, candidate, and fixtures. Compare checker, config, and input hashes and preserve the distinction between app-testing metadata `COMPATIBLE` and kernel-inclusive `INCOMPATIBLE`. This does not validate boot or runtime behavior.
4. **Source provenance and licensing.** Compare the exact Huawei archive provenance with E085/E120/E152/E156, inspect file-level license and notice coverage for any proposed reuse, and leave unknowns open. Marker counts do not grant redistribution rights.
5. **Hardware, security, and installability.** Before any future release claim, require a separately authorized path after Gate D, a human-reviewed restoration plan, and independent validation of boot, display, touch, graphics, storage, radio, power, and security on suitable hardware. This cycle performed no such test.

No human validator has been assigned. Agent review does not count as human or hardware validation.

## License options and owner decisions

The following are options only; no license was selected. Code options include MIT, BSD-3-Clause, Apache-2.0, MPL-2.0, GPL-2.0-only, and GPL-3.0-only. Documentation options include CC-BY-4.0. Existing third-party material keeps its own terms. E185 records that AOSP defaults do not replace file-level review.

| # | Owner decision | Default if unanswered |
|---:|---|---|
| 1 | Keep the current no-exploit, no-vendor-contact, no-hardware-work rules for this device? | Yes; G054 remains blocked and Mode B applies. |
| 2 | Accept the FCM-bounded target or retain Android 17 as a Stretch goal? | Accept the ceiling; park Stretch. |
| 3 | Provide compute for AOSP builds or declare builds out of scope? | Builds out of scope. |
| 4 | Name a human validator and rank the findings for review? | None; claims remain agent-reviewed only. |
| 5 | Select a license for original code and documentation? | Unlicensed; no reuse promise. |
| 6 | Choose the Mode B tripwire review interval? | Quarterly is a suggestion, not yet agreed. |
| 7 | Continue on this device or pivot to hardware with an open bootloader? | Continue as a maintained archive. |

## Next experiment and stop condition

No technical experiment is open now. If the owner retains Mode B and a dated public tripwire appears, perform one bounded public-source check of that exact claim, with access date and source recorded. The check depends on a new model-specific unlock/recovery source, reproducible Kirin 9010-class prior art, an exact `.118` package with restoration support, or a published unlock-policy change. Stop after checking whether authorization and restoration are both established. If not, keep Gate D blocked. No device access or state-changing action is authorized by this entry.

**Cycle status:** Complete. Evidence generation pauses until the owner records a decision.
