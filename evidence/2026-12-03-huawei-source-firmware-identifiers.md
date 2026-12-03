# E045: Extracted Huawei source firmware-identifier search

**Capture date:** 2026-12-03

**Research question:** Does the owner-supplied extracted Huawei source tree contain the MLR-W09 firmware sub-build identifiers `4.3.0.118` or `C301E3R1P2`?

**Scope:** Read-only text search across the extracted tree with hidden and ignored text files included. `.git` directories were excluded. No file contents were retained, and no source script, binary or build step was executed.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Neither exact identifier occurred in any searched text file. Both searches returned ripgrep exit status 1, which means no matches; stderr was empty. The previous [E003 inventory](2026-12-02-huawei-source-tree.md) records that the package README identifies phone software version `2026-03-18`, while [E019](2026-12-02-huawei-mlr-w09-source-listing.md) records Huawei's MLR-W09 / HarmonyOS 4.3.0 portal row.

**Inference:** The extracted tree does not provide a textual link to firmware `4.3.0.118(C301E3R1P2)` in the searched content. The model and major OS line make it a relevant platform-family source candidate, but its exact portal-package identity and source revision for the running firmware remain unknown.

**Unknown:** Whether the tree came from E019's portal row; which source revision it contains; whether it matches the device's September 2026 kernel build.

**Not tested:** Binary or archive metadata, source execution, compilation, packaging or device changes.

## Reproduction

Run from the extracted source-tree root:

```sh
rg -l --hidden --no-ignore \
  --glob '!**/.git/**' \
  -i '4\.3\.0\.118|C301E3R1P2' .
```

The command returned exit status 1 with no output or stderr. Ripgrep skips binary files by default; this is a search of textual files, not a binary-content or archive search.
