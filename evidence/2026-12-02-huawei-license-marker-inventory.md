# E008: Source package license-marker inventory

**Capture date:** 2026-12-02

**Research question:** Does the owner-supplied extracted source tree contain component license and notice files, and is that enough to assess redistribution coverage?

**Scope:** Offline filename inventory only, using Python's standard library to walk the directory tree without following symlink directories. No license text was interpreted, no source was executed, and no source was copied into Git. The extracted tree remains outside Git.

**Tools:** Python 3.14.4 on macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Results

The filename scan found 290 paths whose filenames contain `license`, `copying`, `notice`, `copyright` or `patents`: 249 under `external`, 12 under `kernel` and 29 under `vendor`. Examples include `kernel/COPYING`, `external/libnl/COPYING`, `external/ltp/NOTICE` and license/notice files under `vendor/open_source/` for EROFS utilities, exFAT tools, FFmpeg, NTFS-3G and Samba. The extracted tree root listing contained the three README files and the `external`, `kernel` and `vendor` directories, but no root-level license, copying or notice filename.

**Observed:** Component-level license and notice filename matches are present in multiple subtrees.

**Unknown:** Whether every component and file is covered by the listed notices, whether attribution/source-offer obligations are satisfied, and whether the extracted package is complete. Filename presence is not a license coverage audit or legal conclusion.

**Inference:** The package needs a component-by-component license and notice review before redistribution. This inventory is a starting point only.

## Reproduction

The following Python 3 command was run from the extracted tree root. It counted matching filenames by first-level directory and printed up to the first 100 paths in traversal order:

```sh
python3 - <<'PY'
import os
root = os.getcwd()
markers = ('license', 'copying', 'notice', 'copyright', 'patents')
counts = {}
paths = []
for base, dirs, files in os.walk(root, followlinks=False):
    dirs[:] = [d for d in dirs if d != '.git']
    relbase = os.path.relpath(base, root)
    for name in files:
        low = name.lower()
        if any(marker in low for marker in markers):
            rel = os.path.join(relbase, name) if relbase != '.' else name
            top = rel.split(os.sep, 1)[0]
            counts[top] = counts.get(top, 0) + 1
            if len(paths) < 100:
                paths.append(rel)
print('matching_notice_files=' + str(sum(counts.values())))
for top in sorted(counts):
    print(f'{top}: {counts[top]}')
print('sample_paths:')
for path in paths:
    print(path)
PY
```

The command completed without reported errors. Only counts and selected paths are retained here; no file contents or private absolute paths were captured.
