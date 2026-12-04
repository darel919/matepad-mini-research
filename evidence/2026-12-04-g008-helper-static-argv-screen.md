# E147: G008 helper static argument-resolution screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether shell expansion supplies kernel, ramdisk, or DTB inputs to the Huawei image helper.

**Research question:** Does the hash-verified `pack_kernerimage_cmd.sh` contain shell expansions or other syntax that adds input arguments beyond its literal command text?

**Target and risk:** Research context is the primary global Wi-Fi MLR-W09 baseline on HarmonyOS 4.3.0.118(C301E3R1P2); only the public-source archive was read. Offline, read-only source inspection. No shell script or binary was run, and no device or network operation was used.

**Method:** Re-verified the complete archive against E085's size/SHA-256, read `Code_Opensource/kernel/tools/pack_kernerimage_cmd.sh` into memory, and tokenized its sole non-shebang command with Python 3.14.4 standard-library `shlex.split(posix=True, comments=False)`. Checked the source for `$`, backticks, glob characters, command/control operators, and exact input-option tokens. No files were written.

**Tools:** Python 3.14.4 standard library (`hashlib`, `shlex`, `tarfile`); macOS 27.2.1.

**Observed:** The 612,454,394-byte archive with SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8` matches E085. The helper is 410 bytes with SHA-256 `542882cc0c8afcd7b1b3da3bb2408cf9c8232e85c0cc752268ada4bad83bbeb4`. It contains one non-shebang command, which tokenizes to 19 arguments. The command has no variable expansion, command substitution, glob, redirection, pipeline, or command-control operator.

The fixed arguments include `--cmdline` with one quoted value, `--tags_offset 0x66000000`, `--kernel_offset 0x00080000`, `--ramdisk_offset 0x66800000`, `--header_version 2`, `--base 0x0`, `--os_version 12`, `--os_patch_level 2021-10-05`, and `--output kernel.img`. Exact-option counts for `--kernel`, `--ramdisk`, and `--dtb` are zero; `--kernel_offset` is a separate option. The script contains no `cd` command.

**Inference:** Shell expansion cannot add hidden kernel, ramdisk, or DTB arguments to this command. The relative executable `./mkbootimg` and output `kernel.img` resolve from the caller's current working directory; the helper does not set that directory. The static argv does not supply a kernel/ramdisk/DTB input path, consistent with E140/E141. If the ELF dispatches to E141's embedded Python implementation with this argv, its header-version-2 path would reject the missing DTB. That consequence is conditional because ELF dispatch and behavior are unknown.

**Unknown:** Whether the bundled ELF accepts this argument list, how its bootstrap dispatches, whether it obtains inputs through another mechanism, the caller's working directory, whether Huawei invokes the helper, the exact firmware/package mapping, and E107 bootability remain unknown.

**Limitations:** `shlex` tokenization is static and does not execute or emulate Bash. The no-expansion result follows from the one-command source having no expansion or control syntax; it does not establish the ELF's behavior or environment. No helper, ELF, or image was run or created.

**Independent review:** A separate GPT-6-Luna (max) reviewer re-hashed three local archive copies against E085, verified the helper size and SHA-256, independently tokenized its sole command into 19 arguments, and confirmed the exact input-option absence, lack of expansion/control syntax, and relative-path behavior. The reviewer agreed that the embedded-Python DTB consequence remains conditional on ELF dispatch. No code was executed and no privacy, scope, or claim-boundary issue was found. No human validation has been recorded.

**Sources:** [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E140](2026-12-04-g008-archive-binary-marker-screen.md), [E141](2026-12-04-g008-embedded-mkbootimg-source-screen.md), and [E143](2026-12-04-g008-helper-callsite-screen.md).

**Next:** Keep ELF dispatch, helper invocation, caller working directory, firmware mapping, packaging input, and bootability unknown. Do not execute the helper or assemble/send an image without verified firmware and packaging evidence.
