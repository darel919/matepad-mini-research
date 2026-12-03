# E106: Source archive and kernel config comparator

**Capture date:** 2026-12-03

**Goal:** G010, improve offline research automation where repeated comparison justifies a tool.

**Research question:** Can the kernel source/archive similarity and defconfig comparisons used by G009 be reproduced with a small tool that does not extract or execute archive content?

**Implementation:** [`scripts/compare_archives.py`](../scripts/compare_archives.py) streams regular files from two tar archives, normalizes case-sensitive relative paths, compares size and SHA-256, and emits JSON counts. `--contains` restricts path comparison to a case-sensitive substring; `--list-identical` adds the matching relative path, size and hash rows. Optional `--config-a` and `--config-b` parse `CONFIG_FOO=value` and `# CONFIG_FOO is not set` assignments from archive members and report equal, different and one-sided counts.

The tool rejects absolute paths, any member path containing a parent-traversal component, duplicate normalized selected paths, unreadable/truncated regular members, invalid UTF-8 config text and conflicting duplicate config values. It ignores non-regular archive members such as symlinks and does not extract files. Local archive paths are not included in the JSON report.

**Tests:** Seven synthetic-fixture `unittest` cases passed on Python 3.14.4. They verify common/changed file hashing, case-sensitive path matching and filtering, symlink exclusion, regular-file/symlink path-collision rejection, traversal and duplicate-path rejection, config value counts, and conflicting duplicate config rejection.

**Reproduction:**

```sh
python3 -m unittest discover -s scripts -p 'test_compare_archives.py' -v
python3 scripts/compare_archives.py \
  --archive-a "$MLR_ARCHIVE" --prefix-a Code_Opensource/kernel/ \
  --archive-b "$MLR_AL_ARCHIVE" --prefix-b kernel/kernel/linux-5.10-lts/ \
  --config-a arch/arm64/configs/merge_charlotte_defconfig \
  --config-b arch/arm64/configs/hisi_charlotte_defconfig
```

The first command ran seven comparator tests and exited 0. The full `scripts` test suite ran 12 tests and exited 0. The second command produced 14,516 common paths, 12,551 identical files, 1,965 differing files, and the G009 defconfig counts. The comparator itself does not authenticate archive provenance, inspect license terms, resolve Kconfig defaults/fragments, compare device-tree semantics, follow symlinks, or prove source/build/hardware compatibility. It compares the text and files presented in the supplied tar archives; publisher checksums must be verified separately.

**Status:** G010 has a tested source/config comparison tool for the questions raised by G009. VINTF parsing, firmware inventory, ELF dependency analysis, provenance tracking and privacy checks remain separate tooling needs and are not claimed complete.
