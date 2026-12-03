# E062: Git metadata in the extracted Huawei source tree

**Capture date:** 2026-12-03

**Research question:** Does the owner-supplied extracted Huawei source tree retain Git metadata that identifies its exact source revision?

**Scope:** Read-only filename search for entries named `.git` beneath the extracted source root. No repository data was executed or modified, and no source contents were read.

**Tools:** macOS `find`, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** A Python subprocess invoked macOS `find` with the extracted source root as its search path and `-name .git -prune -print`. It exited 0; the retained result was `git_metadata_entries=0`.

**Inference:** The extracted tree contains no embedded Git directory from which to recover a commit ID. This does not rule out version metadata in other files, and it does not establish that the supplied tree lacks the same source content as a particular Huawei release.

**Unknown:** Exact source commit, branch, portal package identity and whether this tree matches the running MLR-W09 firmware.

**Not tested:** Other version-control metadata names, source content, original archive checksum or provenance outside the extracted tree.

**Next:** Keep the exact source revision unknown; continue using documented source-to-device comparisons without assigning an unverified commit.
