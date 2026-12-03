# E081: Local GSI artifact filename screen

**Capture date:** 2026-12-03

**Research question:** Do the research checkout or the user's Downloads directory contain a locally available Android GSI image or target-files archive under a recognizable filename?

**Scope:** Filename-only recursive scan of the research checkout and Downloads directory. Hidden and ignored files were included; `.git` contents were excluded. The scan matched `system.img`, `target_files*.zip`, `gsi_arm64*.img`, `gsi_arm64*.zip`, `gsi*.img` and `gsi*.zip`. No candidate file was opened, and absolute paths were not retained.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The scan returned zero candidate filenames across the two roots. The command pipeline exited 0; the individual `rg` exit status was not captured. No path or filename was retained because there were no matches.

**Inference:** These local roots contain no file with one of the screened names. This does not establish that a GSI artifact is unavailable elsewhere or under another filename. E058 and E065 remain the bounded public-source checks; the signed compliance image and assembled GSI manifest remain unknown.

**Unknown:** Whether the signed `gsi_arm64-user` image or another useful GSI artifact exists outside the scanned roots or under a different filename.

**Not tested:** File contents, archive integrity, image manifests, `checkvintf`, builds, downloads or device changes.

## Reproduction

Set `RESEARCH_ROOT` and `DOWNLOADS_ROOT` to the two local scan roots, then run:

```sh
rg --files --hidden --no-ignore \
  -g '!**/.git/**' \
  -g '**/system.img' \
  -g '**/target_files*.zip' \
  -g '**/gsi_arm64*.img' \
  -g '**/gsi_arm64*.zip' \
  -g '**/gsi*.img' \
  -g '**/gsi*.zip' \
  "$RESEARCH_ROOT" "$DOWNLOADS_ROOT" |
python3 -c 'import os,sys; xs=[os.path.basename(x.rstrip("\n")) for x in sys.stdin]; print(f"candidate_count={len(xs)}"); [print(x) for x in xs[:30]]; print(f"omitted={max(0,len(xs)-30)}")'
```

Sanitized output: `candidate_count=0`, `omitted=0`. The captured pipeline exit status was 0.

**Next:** Treat local artifact availability as unresolved outside these roots and filename patterns. Revisit manifest inspection only when a relevant artifact or complete build input is available.
