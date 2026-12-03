# E048: Huawei tree Wi-Fi dump-field search

**Capture date:** 2026-12-03

**Research question:** Does the supplied extracted source tree contain implementations for the Wi-Fi dump labels `DriverVersion`, `Chipsetinformation`, `currentSWbuild` or `previousSWbuild` observed in E035?

**Scope:** Read-only, filename-only search across hidden and ignored text files in the extracted tree, excluding `.git` directories. Only matching paths and counts were retained; no source lines were copied. No source or binary was executed.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** Literal case-insensitive searches returned zero files for `Chipsetinformation`, `currentSWbuild` and `previousSWbuild`. `DriverVersion` matched 24 text files across assorted kernel drivers and bundled Samba printing sources, including Realtek `rtl8188eu` and `rtl8723bs` staging-driver paths. These are generic string matches; no match was established as the source of Android's E035 dump fields.

**Inference:** This extracted tree does not provide a direct implementation link for the chipset or software-build dump labels. The generic `DriverVersion` hits do not identify the active WLAN implementation.

**Unknown:** Which service or vendor component supplies the E035 fields; active Wi-Fi driver and chipset.

**Not tested:** Building or executing source, reading additional device paths, network operation or device changes.

## Reproduction

Run from the extracted source-tree root:

```sh
rg -l --hidden --no-ignore --glob '!**/.git/**' -i -F 'DriverVersion' .
rg -l --hidden --no-ignore --glob '!**/.git/**' -i -F 'Chipsetinformation' .
rg -l --hidden --no-ignore --glob '!**/.git/**' -i -F 'currentSWbuild' .
rg -l --hidden --no-ignore --glob '!**/.git/**' -i -F 'previousSWbuild' .
```

The first command returned 24 paths. The remaining commands returned exit status 1 with no paths. Matching source lines were not emitted.
