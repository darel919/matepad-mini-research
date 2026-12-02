# E041: Huawei package image-reference screen

**Capture date:** 2026-12-03

**Research question:** Do the extracted tree's `vendor` or `external` build files identify which ARM64 kernel image is consumed by an MLR-W09 boot-image packaging step?

**Scope:** Read-only filename/content search of selected build-metadata file types in `vendor` and text files in `external`. Searched image target names only; no source scripts or binaries were executed. No files or device state changed.

**Tools:** macOS 27.2.1, Python 3.14.4, ripgrep 15.2.0. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The selected `vendor` build-metadata search returned zero matching files for `Image.lz4`, `Image.gz`, `zImage`, `KBUILD_IMAGE` or `bootimage`. The all-file `vendor` search for `Image.lz4`/`KBUILD_IMAGE` and the all-text `external` search for those same specific tokens also returned zero files. All three `rg` searches returned exit status 1, which indicates no matches. Filenames were not retained.

**Inference:** These searches found no explicit vendor/external build-metadata link from the candidate ARM64 image targets to a firmware boot-image packaging step. This does not show that no such logic exists in omitted file types, generated build infrastructure, binaries or sources outside the extracted package.

**Unknown:** Which artifact Huawei's firmware build uses, where boot-image assembly occurs, and whether the extracted tree corresponds to firmware `.118`.

**Not tested:** Package builds, boot-image assembly, image parsing, booting or device changes.

## Reproduction

From the extracted package root, a Python standard-library wrapper ran `rg -l` with these normalized searches:

```sh
rg -l --glob 'Makefile' --glob '*.mk' --glob '*.sh' --glob '*.py' \
  --glob '*.bzl' --glob '*.bp' --glob '*.json' --glob '*.xml' \
  'Image\.lz4|Image\.gz|zImage|KBUILD_IMAGE|bootimage' vendor
rg -l 'Image\.lz4|KBUILD_IMAGE' vendor
rg -l 'Image\.lz4|KBUILD_IMAGE' external
```

Sanitized output:

```text
vendor_build_metadata_files=0
vendor_build_metadata_search_exit=1
vendor_unique_target_refs_files=0
vendor_unique_target_refs_search_exit=1
external_unique_target_refs_files=0
external_unique_target_refs_search_exit=1
```
