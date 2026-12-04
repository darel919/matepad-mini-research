# E134: ELF version parser provider-path containment review

**Capture date:** 2026-12-04

**Goal:** G010, address a security and privacy issue identified during the independent review of E132's reusable ELF version-record parser.

**Research question:** Can an ELF-supplied `vn_file` name cause the CLI to read a provider outside its selected directory or expose a path in its output?

**Scope:** This code-only review and correction used synthetic ELF fixtures. It did not query or read the tablet, download provider binaries, or access any private evidence artifact.

## Finding and correction

**Observed:** The Luna max review found that the CLI joined untrusted `vn_file` values directly to the provider directory. An absolute path or `../` value could select a file outside that directory, and the unvalidated name could appear in JSON output. E132's captured vendor and GLES names are ordinary library basenames, so the issue did not invalidate E132's or E133's reported aggregate counts.

**Changed:** The parser now rejects provider names containing `/` or `\\`, absolute names, Windows drive names, and empty, `.` and `..` names. Before reading a provider, the CLI resolves its path and requires the result to remain inside the selected provider directory, rejecting symlink escapes. Error output stays limited to fixed codes and does not include paths.

**Verification:** Four regression tests cover a traversal name, an absolute provider name, a Windows drive-relative name, and a provider symlink to a file outside the selected directory. All assert that private temporary paths do not appear in CLI output. `python3 scripts/test_elf_version_records.py` passes all 12 tests. The original eight parser tests remain included. No project dependency changed.

**Independent review:** A separate GPT-6-luna (max) reviewer found the path-escape issue and confirmed the E132/E133 count arithmetic and claim limits. Its follow-up review confirmed that absolute, traversal, drive-relative, and symlink-escape provider paths are blocked, the CLI does not expose temp paths, the 12 tests cover the cases, and no code issue remains. It also requested current next steps for E130/E132; those pointers were updated. No human validation was recorded.

**Limitations:** These checks establish path containment for provider files selected by this CLI. They do not establish the general correctness of every malformed-ELF case or any device/GSI runtime behavior.

**Next:** The parser-path review is complete. Use the parser only for bounded offline metadata comparisons with pinned or otherwise identified provider inputs.
