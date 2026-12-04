# E158: Exact-archive external/u-boot build-reference screen

**Capture date:** 2026-12-04

**Goal:** Phase 1 and G008 source inventory, check whether build metadata outside `external/u-boot/` explicitly links that subtree to the MLR-W09 source package's build.

**Research question:** Do direct archive members outside `external/u-boot/` contain the exact subtree path or a U-Boot token in build metadata, and do member names show other U-Boot references?

**Scope:** Rechecked the official archive against E085's size and SHA-256. Searched regular-member names outside the target subtree and scanned direct regular-member contents for 16,771 selected build-metadata files outside it. The metadata filter covered Android make/blueprint files, Makefiles, Kconfig/Kbuild, board and build config files, and selected shell, Python, CMake, Ninja, GN, XML, JSON, YAML, INI, CFG and RC file suffixes. Searched case-insensitive ASCII literals `external/u-boot`, `u-boot` and `uboot`. No archive was extracted, no code was executed and no network requests were made.

**Tools:** macOS 27.2.1, Python 3.14.4 standard library (`os`, `hashlib`, `tarfile`, `stat`). Collector: Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The archive matched E085's size of 612,454,394 bytes and SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The initial pass read 16,770 metadata files totaling 62,393,038 bytes. One additional 11,417,156-byte file, `kernel/android/abi_gki_aarch64.xml`, was scanned separately, bringing the total to 16,771 files and 73,810,194 bytes; it contained none of the three literals. Across all files, the screen found no `external/u-boot` path reference.

**Observed:** The literal tokens `u-boot` or `uboot` appeared 28 times across 25 selected metadata files. All 25 are under `kernel/`: generic architecture Makefiles/Kconfig, devicetree binding YAML, `kernel/build.config.amlogic`, and `kernel/scripts/mkuboot.sh`. None is under `vendor/` or another `external/` subtree. The screen also found 29 regular-member names outside `external/u-boot/` containing one of those tokens: 27 are generic kernel architecture or build-support files; two are `external/autotest` documentation images with FAFT/U-Boot names.

**Inference:** The scanned direct build-metadata files do not explicitly link the `external/u-boot/` subtree to the product build. The generic kernel references are consistent with support for U-Boot formats or other architectures and do not establish that the MLR-W09 uses the external subtree. No device bootloader identity or product inclusion was established.

**Unknown:** Whether any MLR-W09 product build or firmware packaging system consumes `external/u-boot/` through generated, indirect, external or unrepresented metadata; the device's bootloader identity remains unknown.

**Limitations:** The search was limited to the listed metadata filename classes and direct archive-member contents. It did not inspect nested archives, generated build output, external Huawei packaging systems or proprietary firmware. The absence of a literal reference is not proof that the subtree is unused.

**Not tested:** U-Boot execution, firmware packaging, device operation, bootloader identity or bootability.

**Sources:** [E158](2026-12-04-uboot-build-reference-screen.md), [E157](2026-12-04-uboot-license-metadata-screen.md), [E143](2026-12-04-g008-helper-callsite-screen.md), [E146](2026-12-04-g008-nested-archive-marker-screen.md), and [E085](2026-12-03-huawei-opensource-archive-comparison.md).

**Next:** Keep `external/u-boot/` as an unlinked source-tree candidate. Exact firmware provenance and packaging inputs remain necessary before making device boot or inclusion claims.
