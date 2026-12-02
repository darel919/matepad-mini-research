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
