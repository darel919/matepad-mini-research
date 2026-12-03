# E112: Evidence ID reference validator

**Capture date:** 2026-12-03

**Goal:** G010, check that evidence-ID references point to repository records.

**Research question:** Can the research Markdown catch missing or duplicate evidence IDs without opening firmware or device artifacts?

## Method

Added [`scripts/validate_evidence_references.py`](../scripts/validate_evidence_references.py) and nine synthetic-fixture tests. The validator reuses E109's Markdown file list and code masker, then masks HTML comments. It scans root-level Markdown and Markdown under `docs/`, `evidence/` and `journal/`. It recognizes IDs in the first heading of an evidence file and uses numbered journal headings as a fallback when no evidence file defines that ID. It checks individual `E###` references and inclusive ranges, reports duplicate or missing records with a repository-relative path and line, rejects descending ranges, and skips symlinked paths.

The check validates references only. It does not check source URLs, evidence contents, provenance claims, or full CommonMark behavior.

## Results

**Observed:** On Python 3.14.4, all nine focused tests passed. The full `scripts` suite passed all 42 tests. `py_compile` and `git diff --check` exited 0 for tracked changes. A whitespace check found no trailing whitespace in the new files. The repository scan checked 110 Markdown files. All 103 visible evidence-ID references resolved to 108 records.

**Observed:** The tracked-file inventory found no `*.xml`, `*.img`, `*.zip`, `*.bin`, `*.so` or `*.elf` inputs. E018 says the 16 runtime XML files were parsed in memory and not saved. E100's staged manifests, system image and checker were kept outside Git. E085/E098 do not establish an exact-model stock firmware package. E097 records a denied vendor pull, and E103 says vendor graphics binaries were unavailable for dependency inspection.

**Inference:** The checked-in material supports an evidence-ID check, but it cannot reproduce the VINTF comparison from its raw inputs or run a firmware or vendor-ELF inventory against exact-model artifacts. Those G010 items remain incomplete until suitable inputs are available.

## Independent review

A separate GPT-6-Luna (max) reviewer questioned whether a four-digit journal entry might be truncated to three digits. The existing trailing word boundary rejects `Entry 0012` and `Entry 1000`; a regression test now covers both forms. The reviewer did not edit files or run tests. No human review was recorded.

## Reproduction

The tracked-file inventory used Git paths and printed suffix counts only:

```sh
python3 - <<'PY'
from collections import Counter
from pathlib import PurePosixPath
import subprocess
raw = subprocess.run(['git', 'ls-files', '-z'], check=True, stdout=subprocess.PIPE).stdout.split(b'\0')
extensions = {'.xml', '.so', '.elf', '.img', '.zip', '.bin', '.dtb', '.dtbo', '.pac', '.app', '.7z', '.tar', '.lz4'}
counts = Counter(PurePosixPath(item.decode('utf-8')).suffix.lower() for item in raw if item)
for suffix in sorted(extensions):
    print(f'{suffix}={counts[suffix]}')
PY
```

The validator and focused tests ran with:

```sh
python3 -m unittest discover -s scripts -p 'test_validate_evidence_references.py' -v
python3 scripts/validate_evidence_references.py --root .
```

The tracked-file inventory returned zero for every listed suffix. The repository scan reported `checked 110 Markdown files; all 103 visible evidence ID references resolve to 108 records`. Git reported version 2.54.0 (Apple Git-157); no device query or external contact occurred.

## Limits and next step

The validator covers only the stated Markdown paths and ID formats. It does not validate linked files, external sources, binary provenance, or artifact contents. Keep standalone VINTF comparison, exact firmware inventory and vendor ELF dependency automation open until suitable inputs can be checked safely.
