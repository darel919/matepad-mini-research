# E148: G008 bundled mkbootimg ELF bootstrap screen

**Capture date:** 2026-12-04

**Goal:** G008, determine what the bundled `mkbootimg` ELF's native entrypoint does with process arguments and whether it explicitly selects its appended Python ZIP.

**Research question:** Does the hash-verified ELF launcher directly dispatch to E141's appended `__main__.py`, or does its native `main` only initialize an embedded Python runtime?

**Target and risk:** Research context is the primary global Wi-Fi MLR-W09 baseline on HarmonyOS 4.3.0.118(C301E3R1P2); only the public-source archive was read. Offline, read-only ELF inspection. The ELF was written only to a temporary directory for static analysis, then removed. The ELF, helper, and device were not executed or accessed.

**Method:** Re-verified the local Huawei archive against E085's complete size and SHA-256, read `Code_Opensource/kernel/tools/mkbootimg` in memory, and verified the member against E140's size and SHA-256. Wrote only that ELF member to a temporary file. Inspected its file format, sections, entrypoint and native `main` disassembly with Apple LLVM `objdump`; used Python 3.14.4 standard-library `struct` to map ELF section virtual addresses to file offsets and decode strings referenced by `main`. Removed the temporary ELF when inspection ended. No source or archive member was retained in the repository.

**Tools:** Python 3.14.4 standard library (`hashlib`, `os`, `struct`, `tarfile`, `tempfile`); Apple LLVM `objdump` 21.0.0; macOS 27.2.1. No repository dependency changed.

**Observed:** The 612,454,394-byte archive matches E085's SHA-256 `1ce0f92049ccfad0e8e5ca2cd5d6713b2b55c90ace24062fe48d0dd16cdb95d8`. The extracted ELF member is 14,030,447 bytes with SHA-256 `f5b8f4b7959f16591bdfc2c8b9d0c5a8302b9d80bde1cd641ed06236ef9040ca`, matching E140. `objdump` identifies ELF64 x86-64 code with entry address `0x4fa000`; native `main` begins at `0x4fa140`.

In the disassembled `main` path, the ELF calls `unsetenv` with the string `PYTHONEXECUTABLE`, obtains the executable path with `android::base::GetExecutablePath`, builds the first path by appending `/internal`, then copies that path and appends `/stdlib` to build a second nested path. It calls `PyConfig_InitPythonConfig`, passes the process's original `argc` and `argv` to `PyConfig_SetBytesArgv`, calls `PyConfig_Read`, appends the two decoded paths through `PyWideStringList_Append`, calls `Py_InitializeFromConfig`, and then calls `Py_RunMain`. These call sites occur at `0x4fa171`, `0x4fa195`, `0x4fa263`, `0x4fa32e`, `0x4fa34d`, `0x4fa3c8`, `0x4fa44f`, `0x4fa506`, `0x4fa5ef`, `0x4fa6a2`, and `0x4fa7df`, respectively. The native `main` disassembly contains no direct module name `mkbootimg` or call to `PyConfig_SetRunModule` or `PyConfig_SetRunFilename`.

The ELF string addresses `0x15e423`, `0x167320`, and `0x17f962` resolve from `.rodata` to `/internal`, `/stdlib`, and `PYTHONEXECUTABLE`. Accordingly, the two constructed paths are executable-path + `/internal` and executable-path + `/internal/stdlib`. E141 separately established that the ELF has an appended ZIP whose `__main__.py` calls `runpy._run_module_as_main("mkbootimg", alter_argv=False)`.

**Inference:** The native launcher initializes embedded CPython, supplies it the original process argv, configures two nested paths relative to the executable, and enters CPython through `Py_RunMain`. It does not explicitly select the appended ZIP's `__main__.py` in the inspected `main` path. The combination of `Py_RunMain`, the executable argument, and E141's appended ZIP is consistent with an archive-based CLI, but this static screen does not prove that CPython's command-line path selects or executes that appended `__main__.py`. If the helper's literal `./mkbootimg` command is invoked, its process argv would begin with that relative path, as recorded in E147. The exact transition from `Py_RunMain` to the appended ZIP remains unknown.

**Unknown at E148 capture:** Whether `Py_RunMain` treats the ELF with its appended ZIP as the script/archive to execute; whether E141's wrapper runs from this ELF; whether the helper is invoked by Huawei's firmware packaging; the helper's effective runtime arguments and working directory; firmware-to-source mapping; packaging input; E107's original Clang archive identity; and candidate bootability.

**Corrections and limitations:** An initial `objdump -s` address-range query did not select the expected data range and was discarded. The string values above were instead resolved by mapping the ELF64 section table's virtual addresses to file offsets. The inspection covered native `main` from `0x4fa140` through `0x4fa8af`; it did not trace every CPython instruction executed after `Py_RunMain`. `Py_RunMain` behavior is therefore not inferred from the entrypoint call alone. The ELF is untrusted vendor-provided material and was treated as data; it was not run or loaded.

**Command and result:** The archive and member SHA-256 checks exited 0. The static disassembly command was `objdump -d --start-address=0x4fa140 --stop-address=0x4fa8b0 <verified-ELF>` and exited 0. `objdump -f` and `objdump -h` exited 0. The bounded section-table parser exited 0 and resolved the three strings listed above. No stdout/stderr indicated an analysis error in the retained results.

**Independent review:** A separate GPT-6-Luna (max) reviewer independently matched the archive hash and ELF member size/SHA, checked the native call sequence and string addresses, and confirmed that the second configured path is nested under `/internal`. It agreed that the appended-ZIP `__main__.py` handoff remains unknown. An earlier concurrent read raised a possible trailing E147 block; inspection of the current 31-line file found no such block. No remaining accuracy, privacy, or scope issue was found. The reviewer did not execute the ELF or helper and did not access a device. No human validation has been recorded.

**Sources:** [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E140](2026-12-04-g008-archive-binary-marker-screen.md), [E141](2026-12-04-g008-embedded-mkbootimg-source-screen.md), and [E147](2026-12-04-g008-helper-static-argv-screen.md).

**Next:** E149 later identifies E107's exact Clang archive and confirms E117 used an equivalent extracted compiler tree. Keep the appended-ZIP dispatch, exact firmware mapping, packaging input, and bootability unresolved. Do not execute the helper or ELF, assemble an image, or send a candidate to the tablet without verified firmware and packaging evidence.
