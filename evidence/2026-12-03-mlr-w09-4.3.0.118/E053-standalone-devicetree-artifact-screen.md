# E053: Standalone compiled device-tree artifact screen

**Capture date:** 2026-12-03

**Research question:** Does the extracted Huawei source tree contain an obvious standalone compiled Device Tree Blob (DTB), overlay (DTBO) or FIT artifact that can be compared with the live device-tree root properties?

**Scope:** Offline, read-only inventory of the extracted source tree. Listed all files outside `.git` directories, checked known DTB/DTBO/FIT filename suffixes and read only the first four bytes of every listed file for the standard flattened-device-tree magic value. No file was executed or modified.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Ripgrep listed 154,138 files. None used the checked `.dtb`, `.dtbo`, `.dtb.gz`, `.dtbo.gz`, `.dtb.lz4`, `.dtbo.lz4`, `.dtimg`, `.itb` or `.fit` suffixes. All 154,138 files could be opened for a four-byte header read; none began with the standard FDT magic bytes `d0 0d fe ed`.

**Inference:** The extracted tree has no obvious standalone, uncompressed FDT blob at a file's start. E051 and E052 therefore remain the available source-string comparisons for this tree.

**Unknown:** Whether a DTB is embedded at a nonzero offset, compressed, generated during a build or stored in an unrecognized container.

**Not tested:** Decompression, archive extraction, full binary scans, builds or device changes.

## Reproduction notes

```sh
rg --files --hidden --no-ignore --null --glob '!**/.git/**' <owner-supplied-extracted-tree>
```

A Python standard-library collector counted files with the listed suffixes and read four bytes from each listed file, printing counts only. It retained no file contents or private paths. The host collector's exit status was not retained separately.
