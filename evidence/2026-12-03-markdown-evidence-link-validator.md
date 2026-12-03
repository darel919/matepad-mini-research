# E109: Markdown evidence-link validator

**Capture date:** 2026-12-03

**Goal:** G010, improve local evidence and documentation cross-reference checks.

**Research question:** Can the repository detect broken inline local Markdown links without downloading documents or adding dependencies?

**Scope:** Scanned Markdown files at the repository root and under `docs/`, `evidence/` and `journal/`. The validator checks inline Markdown links and images. It does not check reference-style links, raw HTML links, fragment targets or external URLs.

**Implementation:** [`scripts/validate_evidence_links.py`](../scripts/validate_evidence_links.py) uses Python's standard library. It ignores fenced code blocks, including fences in blockquotes and list items, indented code blocks and inline code spans, including multiline spans. It recognizes inline destinations that span lines or contain balanced or escaped punctuation, checks relative paths for repository containment and exact path case, and reports source line numbers. This targeted scanner is not a complete CommonMark parser.

**Tests:** Eleven synthetic-fixture tests cover relative, external and fragment links; broken paths and line numbers; case mismatches, absolute paths and repository escapes; fenced code in blockquotes and list items; indented and inline code; angle-bracket paths with spaces; balanced and escaped parentheses; multiline destinations; escaped URI and drive-path classification; paragraph continuations and root-level Markdown coverage.

**Observed:** On Python 3.14.4, all eleven focused tests passed. The full `scripts` suite passed all 23 tests. `py_compile` and `git diff --check` exited 0. Running `python3 scripts/validate_evidence_links.py --root .` checked 107 Markdown files and found no broken inline local links. The scan did not inspect the private kernel build workspace or any device data.

**Independent review:** A separate GPT-6-luna (max) reviewer identified parser gaps in the first draft, then reviewed subsequent fixes. The implementation and fixtures were updated to cover code blocks, multiline destinations, balanced and escaped parentheses, root-level Markdown, indented paragraph continuations, escaped URI classification and list-item fences. The final review found no remaining material issue in the reviewed fixes. The reviewer did not edit files or run tests; no human validation was recorded.

**Limitations:** Reference-style links, raw HTML links, anchor existence, external URL availability, full CommonMark conformance and Markdown inside directories outside the listed scope are not checked. A clean scan does not establish that every rendered link in the repository is valid.

**Status:** The current repository's inline local Markdown links pass the validator's supported checks. G010's VINTF, firmware inventory, ELF dependency and provenance/privacy automation remain separate work items.

**Next:** Prioritize the remaining G010 items by input availability and evidence value. Do not read or modify the tablet to supply missing firmware or binary inputs.
