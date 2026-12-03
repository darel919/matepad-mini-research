# E015: Huawei source-tree HAL search

**Capture date:** 2026-12-02

**Research question:** Does the owner-supplied Huawei source tree contain source declarations for the three optional E005 framework-matrix entries that E014 did not show with matching framework-manifest tags: `gpucommon`, `configstore`, and Huawei AI?

**Source tree:** [E003](../2026-12-02-huawei-source-tree.md) records the extracted tree and its `external`, `kernel` and `vendor` directories. This tree is enough for the search. The original archive would add package-level provenance details only.

**Scope:** Offline text search across C/C++/Java/HIDL/AIDL/XML/build and documentation files (`.c`, `.h`, `.hpp`, `.cc`, `.cpp`, `.cxx`, `.java`, `.hal`, `.aidl`, `.xml`, `.mk`, `.bp`, `.rc`, `.md`, `.txt`, `Makefile`, and `Kconfig*`). Hidden and ignored files were included; `.git` directories were excluded. No binaries or scripts from the tree were executed, and no source was copied into the research repository.

**Tools:** ripgrep 15.2.0, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6 series). No separate human review was recorded.

## Findings

Case-sensitive searches for the exact package and interface identifiers found no matching files:

| E005 requirement | Exact identifiers searched | Matching files |
|---|---|---:|
| Huawei AI 1.0 | `vendor.huawei.hardware.ai`, `IAiEngineService`, `IAIService_hidl`, `IModelManagerService_hidl` | 0 |
| GPU common 1.0 | `android.frameworks.gpucommon`, `IGpuCommon` | 0 |
| ConfigStore 1.0 | `android.hardware.configstore`, `ISurfaceFlingerConfigs` | 0 |

Each exact `rg -l` query returned exit 1 for no match. None produced stderr. A case-insensitive path-name scan found no candidate filenames for these HAL groups.

A broader case-insensitive scan found `hiaiserver` at `kernel/platform_source/ai/drivers/npu/nkd/power_manager/npu_pm_framework.c:535`. A nearby kernel comment refers to the server SSID, followed by a call to `npu_manager_svm_bind`. This file does not declare the Android package or `IAiEngineService` interface. The broader GPU-common search found no files. The generic `config.?store` search matched 21 files. I did not review those files one by one; the exact Android package/interface query found no matches.

**Inference:** The searched files contain no source-level declaration or implementation for these exact Android HAL interfaces. The NPU reference identifies kernel-side use of the `hiaiserver` name. It does not establish a Huawei AI framework HAL implementation or provide the optional E005 `IAiEngineService/default` tuple. E100 records a separate vendor-side `IAiEngineService/hiaiserver` declaration, which is not the same tuple.

**Unknown:** Whether matching declarations or implementations exist in omitted proprietary userspace sources, binaries, generated files, or a different source package. E003 also leaves the exact firmware/source revision correspondence unresolved.

**Not tested:** Building the tree, running a VINTF checker, testing HAL behavior, or changing device state.

## Reproduction

Run from the extracted source-tree root. The commands used `rg -l --hidden --no-ignore -g '!**/.git/**'`, each listed file glob, and these grouped `-e` patterns:

```sh
rg -l --hidden --no-ignore -g '!**/.git/**' -g '*.c' -g '*.h' -g '*.hpp' -g '*.cc' -g '*.cpp' -g '*.cxx' -g '*.java' -g '*.hal' -g '*.aidl' -g '*.xml' -g '*.mk' -g '*.bp' -g '*.rc' -g '*.md' -g '*.txt' -g 'Makefile' -g 'Kconfig*' -e 'vendor\.huawei\.hardware\.ai' -e 'IAiEngineService' -e 'IAIService_hidl' -e 'IModelManagerService_hidl' .

rg -l --hidden --no-ignore -g '!**/.git/**' -g '*.c' -g '*.h' -g '*.hpp' -g '*.cc' -g '*.cpp' -g '*.cxx' -g '*.java' -g '*.hal' -g '*.aidl' -g '*.xml' -g '*.mk' -g '*.bp' -g '*.rc' -g '*.md' -g '*.txt' -g 'Makefile' -g 'Kconfig*' -e 'android\.frameworks\.gpucommon' -e 'IGpuCommon' .

rg -l --hidden --no-ignore -g '!**/.git/**' -g '*.c' -g '*.h' -g '*.hpp' -g '*.cc' -g '*.cpp' -g '*.cxx' -g '*.java' -g '*.hal' -g '*.aidl' -g '*.xml' -g '*.mk' -g '*.bp' -g '*.rc' -g '*.md' -g '*.txt' -g 'Makefile' -g 'Kconfig*' -e 'android\.hardware\.configstore' -e 'ISurfaceFlingerConfigs' .

sed -n '526,540p' kernel/platform_source/ai/drivers/npu/nkd/power_manager/npu_pm_framework.c
```

The `rg` commands returned no matching paths (exit 1). The `sed` output showed the `hiaiserver` SSID comment and the `npu_manager_svm_bind` call. No raw output beyond this sanitized result was retained.
