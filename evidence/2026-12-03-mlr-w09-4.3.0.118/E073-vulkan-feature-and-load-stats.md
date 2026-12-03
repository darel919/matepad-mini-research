# E073: Vulkan feature declaration and system driver load stats

**Capture date:** 2026-12-03

**Research question:** What Vulkan capability does Android report for the stock MLR-W09, and do its global GPU stats report successful Vulkan driver loads?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. The collector required exactly one ready device and checked model, device ID, SDK and firmware marker. It queried `pm list features` and `dumpsys gpu --global`, retaining only Vulkan feature entries and global GPU counters. It did not read app-level GPU stats or execute the vendor Vulkan library.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, Git 2.54.0, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The pinned Android 12 GSI [`GraphicsEnvironment.java`](https://android.googlesource.com/platform/frameworks/base/+/0094beef9e19dfb673a94a6b94a125efb225214d/core/java/android/os/GraphicsEnvironment.java) passes the `PackageManager` Vulkan feature version into GPU stats. It maps the `VULKAN_1_1` feature to `0x00401000`. The matching [`PackageManager.java`](https://android.googlesource.com/platform/frameworks/base/+/0094beef9e19dfb673a94a6b94a125efb225214d/core/java/android/content/pm/PackageManager.java) documents both the Vulkan version encoding and the dEQP feature's date encoding; it says Vulkan 1.1 may be supported through software emulation. In pinned Android 12 GSI [`GpuStats.cpp`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/services/gpuservice/gpustats/GpuStats.cpp), Vulkan load events increment `vkLoadingCount`, and failed loads increment `vkLoadingFailureCount`. [`GpuStatsInfo.cpp`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/libs/graphicsenv/GpuStatsInfo.cpp) prints these fields and `vulkanVersion`.

**Observed:** Guarded `pm list features` returned:

```text
feature:android.hardware.vulkan.compute
feature:android.hardware.vulkan.level=1
feature:android.hardware.vulkan.version=4198400
feature:android.software.vulkan.deqp.level=132449025
```

`4198400` is `0x00401000`, which decodes to Vulkan 1.1.0 using the AOSP encoding. `132449025` is `0x07E50301`, which decodes to the dEQP feature date 2021-03-01. Guarded `dumpsys gpu --global` exited 0, returned 409 bytes and no stderr. Its global stats reported `driverPackageName=system`, `driverVersionCode=0`, `vkLoadingCount=5`, `vkLoadingFailureCount=0`, `vulkanVersion=4198400`, `cpuVulkanVersion=0` and `glesVersion=196610`. The raw service output and app-level stats were not saved.

**Inference:** Android advertises Vulkan hardware version 1.1.0, hardware level 1 and the compute feature. Its dEQP feature declares the suite level current on 2021-03-01; this is a platform declaration, not an independently reproduced test result. The global GPU service has recorded five Vulkan driver-load events and zero failures for the `system` driver version entry. The declarations and telemetry do not identify whether Vulkan is hardware-accelerated or emulated, establish GSI compatibility, or identify which library path supplied each load.

**Unknown:** The time window represented by the counters; whether each load used either listed vendor Vulkan library; the implementation behind the Vulkan feature declaration; actual device behavior under a GSI.

**Not tested:** Vulkan API enumeration, dEQP/CTS/VTS execution, graphics workloads, GSI boot or device changes.

## Reproduction

The guarded device commands were `adb -s <private-serial> shell pm list features` and `adb -s <private-serial> shell dumpsys gpu --global`. The collector kept only the four Vulkan feature lines and selected global stats fields.

The source branch heads were pinned with:

```sh
git ls-remote https://android.googlesource.com/platform/frameworks/base refs/heads/android12-gsi
git ls-remote https://android.googlesource.com/platform/frameworks/native refs/heads/android12-gsi
```

Their returned commits are used in the source links above. Gitiles file content was retrieved with `curl -fsSL` and inspected in memory. Python's `urllib` first failed certificate validation; the later `curl` requests used default TLS verification. No TLS checks were disabled and no source file was saved.
