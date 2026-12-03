# E077: Android 12 Wi-Fi dump source screen

**Capture date:** 2026-12-03

**Research question:** Does pinned Android 12 AOSP source explain the Wi-Fi dump labels recorded in E035, particularly the driver/version and software-build fields?

**Scope:** Read-only inspection of pinned Android 12 GSI Wi-Fi service sources and exact-label searches in three AOSP repositories. No device query was repeated; E046 explicitly says not to repeat `dumpsys wifi` before inspecting an independent source. No source code was executed.

**Tools:** Git 2.54.0, curl 8.7.1, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** In pinned Android 12 GSI [`WifiServiceImpl.java`](https://android.googlesource.com/platform/packages/modules/Wifi/+/4dcf1f402db1600a63442703b1562cedcea0d9dc/service/java/com/android/server/wifi/WifiServiceImpl.java), the normal dump path delegates to `ActiveModeWarden` and other Wi-Fi services. [`WifiDiagnostics.java`](https://android.googlesource.com/platform/packages/modules/Wifi/+/4dcf1f402db1600a63442703b1562cedcea0d9dc/service/java/com/android/server/wifi/WifiDiagnostics.java) prints a `Chipset information` section heading and `FW Version is` / `Driver Version is` fields. It populates those values from `WifiNative.getFirmwareVersion()` and `WifiNative.getDriverVersion()`.

**Observed:** Exact Gitiles searches for `Chipsetinformation`, `currentSWbuild` and `previousSWbuild` returned zero source hits in pinned `platform/frameworks/opt/net/wifi`, `platform/packages/modules/Wifi` and `platform/frameworks/base` Android 12 GSI sources. The generic token `DriverVersion` returned 25 hits in `packages/modules/Wifi` and 10 in `frameworks/base`; these include unrelated diagnostic, health-monitor and GPU sources. The inspected `WifiDiagnostics.dump` implementation labels the standard driver value as `Driver Version is`, not the Huawei build-field names from E035. E048 also found no literal Huawei chipset/software-build field names in the extracted source tree.

**Inference:** AOSP explains standard Android Wi-Fi driver/firmware version output, but does not explain the `currentSWbuild` or `previousSWbuild` fields observed in the stock dump. The exact provider for those Huawei-labelled fields remains unknown. Generic AOSP `DriverVersion` matches do not identify the tablet's active WLAN driver.

**Unknown:** Whether HarmonyOS adds a Wi-Fi dump extension, the provider and semantics of the two software-build fields, the active WLAN driver, and the chipset.

**Not tested:** Repeating `dumpsys wifi`, new device paths, network state, association, traffic, source execution or device changes.

## Reproduction

The Android 12 GSI branch heads were pinned with `git ls-remote` on 2026-12-03:

| Repository | Commit |
|---|---|
| `platform/frameworks/opt/net/wifi` | `02ef85b9fa9fbc6a5ee0c6ef3cd4bc9a6379851c` |
| `platform/packages/modules/Wifi` | `4dcf1f402db1600a63442703b1562cedcea0d9dc` |
| `platform/frameworks/base` | `0094beef9e19dfb673a94a6b94a125efb225214d` |

Gitiles exact-label searches covered the three field strings above in each repository. The source files were retrieved using `?format=TEXT` and inspected in memory. No source copy was saved and no device command was run.
