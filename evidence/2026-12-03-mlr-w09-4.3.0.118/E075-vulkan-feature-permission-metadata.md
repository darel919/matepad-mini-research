# E075: Vulkan feature permission metadata

**Capture date:** 2026-12-03

**Research question:** Which Vulkan feature values are declared by the stock system and vendor permission XML files, and do they align with E073's PackageManager feature list?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. The collector required exactly one ready device and checked model, device ID, SDK and firmware marker. It listed permission-directory filenames filtered for `vulkan`, then read six allowlisted XML files and retained only selected `<feature>` names and their `version` attributes. No raw XML or unrelated directory entries were retained.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** Pinned Android 12 GSI [`SystemConfig.java`](https://android.googlesource.com/platform/frameworks/base/+/0094beef9e19dfb673a94a6b94a125efb225214d/core/java/com/android/server/SystemConfig.java) reads both system and vendor `etc/permissions` directories, permits vendor feature declarations, and merges duplicate feature versions by keeping the maximum value.

**Observed:** The vendor permission directory contains:

| Vendor XML feature | Declared version | Decoded value |
|---|---:|---|
| `android.hardware.vulkan.compute` | 0 | feature present |
| `android.hardware.vulkan.level` | 1 | hardware level 1 |
| `android.hardware.vulkan.version` | 4198400 | Vulkan 1.1.0 |
| `android.software.vulkan.deqp.level` | 132449025 | 2021-03-01 |

The system permission directory declares `android.hardware.vulkan.level` version 0 and `android.hardware.vulkan.version` version 4194307, which decodes to Vulkan 1.0.3. E073's PackageManager output reports hardware level 1 and version 4198400, matching the vendor XML values. E073 records the AOSP version/date encodings. The bounded source-text search of the extracted Huawei tree found no matching Vulkan feature tokens.

**Inference:** The pinned AOSP merge rule explains the two XML version values resolving to the higher 1.1.0 feature shown by PackageManager. Under that same AOSP behavior, an Android 12 GSI that reads the retained vendor permission directory would also see its Vulkan feature declarations. This is source-based behavior, not an observed GSI boot result or proof of a working Vulkan driver.

**Unknown:** Whether the stock HarmonyOS build uses the same feature merge implementation; whether a booted GSI retains and reports these declarations; whether the declarations reflect independently tested capability.

**Not tested:** GSI behavior, Vulkan enumeration, dEQP/CTS/VTS execution, graphics workloads, or device changes.

## Reproduction

The guarded collector ran `adb -s <private-serial> shell ls -1` on `/vendor/etc/permissions`, `/system/etc/permissions` and `/product/etc/permissions`, retaining only filenames containing `vulkan`. It then ran `adb -s <private-serial> shell cat <allowlisted-path>` for the six XML paths shown in the table and system baseline description. Python's standard-library XML parser retained only the four approved feature names and optional `version` attributes; the files themselves were not saved. The pinned `SystemConfig.java` source was retrieved via Gitiles `?format=TEXT` and inspected in memory.

An initial Gitiles request used the incorrect presumed `services/core/java/com/android/server/SystemConfig.java` path and returned HTTP 404; directory metadata identified the correct `core/java/com/android/server/SystemConfig.java` path. The `/product/etc/permissions` listing exited 1; no alternate path or elevated query was attempted. The extracted-tree screen used `rg` with XML, build, source and text file extensions for `android.hardware.vulkan.*`, `android.software.vulkan.*` and `FEATURE_VULKAN_*`; it returned no matches in that bounded text set.
