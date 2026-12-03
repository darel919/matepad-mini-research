# E110: Public evidence privacy audit

**Capture date:** 2026-12-03

**Goal:** G010, add a repeatable privacy and private-artifact check for repository evidence.

**Research question:** Can public research text be checked for likely personal identifiers, credentials, personal paths and private artifacts without exposing matched values in the report?

**Scope:** Inspected root-level repository files and the `docs/`, `evidence/` and `journal/` trees. Text-content checks cover Markdown, TSV and TXT files. Private directory contents are skipped; private directory names, artifact filenames and symlinks in the scanned scope are reported by opaque item ID. Source files under `scripts/`, Git metadata, ignored directories and external targets were not scanned.

**Implementation:** [`scripts/audit_public_evidence.py`](../scripts/audit_public_evidence.py) uses Python's standard library. It flags configured patterns for emails, MAC addresses, selected identifier fields, personal and temporary paths, private IPv4 addresses, credential/token forms, private-key markers, credentialed URLs and private artifact types. Reports contain only an opaque item ID, line number when applicable and category. The scanner does not include matched values or filesystem paths in reports or read outside-root symlink targets.

**Tests:** Nine synthetic-fixture tests cover sensitive-value withholding, quoted identifier and credential fields, short password values, reserved examples and package names with `@`, private artifact paths and directories, TSV/TXT content, and symlink handling.

**Observed:** On Python 3.14.4, all nine focused tests passed. The full `scripts` suite passed all 32 tests. `py_compile` and `git diff --check` exited 0. The final scan checked 115 public evidence text files and reported no configured markers or private artifacts. An earlier scan flagged an official source-request contact in E019 and versioned Android package names as email-like. The heuristic was narrowed for package names, and the contact value was removed from E019 while retaining the statement that the portal lists a source-request contact. No contact was made.

**Independent review:** A separate GPT-6-luna (max) reviewer found that private artifact paths could expose values, TXT evidence was outside the scan, structured identifier fields needed narrower format scope, and short passwords could evade a minimum-length token pattern. Findings now use opaque IDs, TXT is included, unsupported structured formats are excluded, quoted fields are covered within supported documents and short passwords are flagged. The final review found no remaining material issue in the reviewed scanner changes. The reviewer did not edit files or run tests; no human validation was recorded.

**Limitations:** These checks are heuristic and do not prove that all sensitive data is absent. The scanner omits scripts and other directories outside its stated scope, does not parse every text format, and cannot identify arbitrary numeric or device identifiers without a recognized field label. The local source tree and device were not scanned.

**Status:** The current documented scope passes the configured checks. G010's VINTF automation, firmware inventory and ELF dependency analysis remain open; exact firmware and vendor ELF inputs are not present in this checkout.

**Next:** Continue G010 only where source and artifact inputs are available. Keep firmware and vendor graphics binaries as unknowns until authorized, public inputs exist.
