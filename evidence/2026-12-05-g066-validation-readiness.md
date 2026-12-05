# E187: Gate-first validation and repository consolidation readiness

**Evidence date:** 2026-12-05  
**Goal:** G066, determine whether current repository references and tests support an owner-applied consolidation proposal.  
**Decision supported:** README evidence-index move proposal, roadmap compaction proposal, and G065 cycle package.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2).  
**Starting repository commit:** `aec7308981da057f2ea7ad15ebf5585434711dbe`.

## Result

**Status: COMPLETE_SCOPED.** The repository validators and existing unit tests pass. The README evidence list has 155 entries ending at E165; the proposed reconciled index will contain 177 records through E187. The roadmap has paragraph-sized status and evidence cells that are addressed by a text patch proposal. No README or roadmap file was changed for this goal.

## Validator results

**Tool:** Python 3.14.4.

| Command | Exit | Output |
|---|---:|---|
| `python3 scripts/validate_evidence_links.py` | 0 | `checked 186 Markdown files; no broken inline local links` |
| `python3 scripts/validate_evidence_references.py` | 0 | `checked 186 Markdown files; all 178 visible evidence ID references resolve to 183 records` |
| `python3 scripts/audit_public_evidence.py` | 0 | `checked 194 public evidence text files; no configured privacy markers or private artifacts found` |

## Test results

The focused command first ran from the repository root and failed because the tests import their sibling modules by top-level name. Running the same focused tests from `scripts/` succeeded.

| Command | Exit | Output |
|---|---:|---|
| `python3 -m unittest scripts.test_validate_evidence_links scripts.test_validate_evidence_references scripts.test_audit_public_evidence` from the repository root | 1 | 3 import errors: sibling validator modules were not on the import path. |
| `python3 -m unittest test_validate_evidence_links test_validate_evidence_references test_audit_public_evidence` from `scripts/` | 0 | 29 tests, OK. |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | 86 tests, OK. |
| `python3 -m unittest discover -s scripts/vintf_validation -p 'test_*.py'` | 0 | 8 tests, OK. |
| `python3 -m unittest discover -s scripts/linker_namespace -p 'test_*.py'` | 0 | 10 tests, OK. |

The three discovery runs cover 104 tests in the repository's three test directories. The focused 29-test run overlaps them and is not added to that count. The initial import-path failure is an invocation issue; no test failure remains.

## Repository reconciliation

**Observed:** The README lists 155 evidence entries, ending at E165. Evidence records E166 through E187 are not indexed there. The reconciled index proposal contains 177 evidence records, including the E001 baseline bundle; gaps remain unassigned rather than being filled with invented records.

**Observed:** The roadmap includes 17 goal evidence cells longer than 250 characters. Its phase table has four status cells longer than 250 characters. The owner proposal shortens these cells and points to relevant evidence-index anchors.

**Owner-applied proposal:** The unified diff adds a current status summary, moves the evidence list to a sorted index with one anchor per record, and replaces the long roadmap evidence/status cells with concise linked references. `git apply --check` exited 0 with no output. The proposal SHA-256 is `a48446724aad4e98be764b05939532e8e66d9aab4fe831432d90705c9baff4a3`.

**Observed:** The working branch and `origin/main` both remain at the starting commit. E185, E186, and E187 are local evidence records; the consolidation proposal is outside the repository. No commit, push, or device action occurred.

## Limits

The validators check Markdown links, visible evidence references, and configured privacy patterns. They do not establish source accuracy, licensing, device compatibility, or hardware behavior. The unit tests exercise repository tooling, not the tablet. No human validation was recorded.

**Contributor:** Parent Codex agent, GPT-6 Luna. **Independent review:** A second Codex agent (GPT-6 Luna) reproduced the validator totals and 104-test count, checked the proposed index and roadmap anchors, and confirmed the patch applies cleanly with `git apply --check`. **Human validation:** Not recorded.
