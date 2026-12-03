# E074: Vulkan loader library name and process-map access

**Capture date:** 2026-12-03

**Research question:** Does the Android 12 GSI product include its Vulkan loader, does the loader derive a basename matching the MLR-W09 vendor library, and can ordinary shell confirm that the library is mapped into Zygote?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial and process IDs were not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. Offline inspection covered the pinned `gsi_arm64` product inheritance, its `base_system.mk` package list, and the Android 12 Vulkan loader source. A host-side collector required exactly one ready device and checked model, device ID, SDK and firmware marker. It queried only the Zygote process map files and retained only whether the exact `vulkan.hvgr_v200.so` basename appeared. It did not read process memory or execute a vendor library.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, Git 2.54.0, curl 8.7.1, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The pinned Android 12 GSI [`gsi_arm64.mk`](https://android.googlesource.com/device/generic/common/+/aaf7eee017a557e1af46651f7237cf0746724544/gsi_arm64.mk) inherits `generic_system.mk`; the pinned [`base_system.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/base_system.mk) reached through that product chain selects `libvulkan`. In the same pinned GSI branch, [`driver.cpp`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/vulkan/libvulkan/driver.cpp) checks `ro.hardware.vulkan` and then `ro.board.platform`, constructs `vulkan.<value>.so`, and passes the built-in driver name to `android_load_sphal_library`. Android 12 [`linker.cpp`](https://android.googlesource.com/platform/system/core/+/35285bfbf02f01d87aa56f3fbf96d95454caf040/libvndksupport/linker.cpp) shows that this loader helper tries the exported `sphal` namespace, then `default`, and uses `android_dlopen_ext` when a namespace is available. [`api.cpp`](https://android.googlesource.com/platform/frameworks/native/+/db54eb4ef04bff58617216e29f29b1325db31a28/vulkan/libvulkan/api.cpp) notes that `vkEnumerateInstanceVersion` is used in Zygote for Vulkan driver preloading.

**Observed:** E057 traces `gsi_arm64` through `generic_system.mk` to `base_system.mk`, where `libvulkan` is listed in `PRODUCT_PACKAGES`. E070 recorded `ro.hardware.vulkan=hvgr_v200`; E072 listed `vulkan.hvgr_v200.so` as a regular file in both vendor hardware-library directories. The guarded collector found Zygote64 and Zygote process IDs, but ordinary-shell reads of both `/proc/<pid>/maps` files returned permission denied. No map lines or process IDs were retained.

**Inference:** The inspected Android 12 GSI product selects the system `libvulkan` loader and its source-level loading path reaches the `sphal` namespace. The loader's primary property produces the same basename as the listed vendor Vulkan files. This supports a plausible loader-to-vendor filename match, but does not prove that either file was mapped, that the runtime namespace resolves it on this tablet, or that the vendor driver is compatible with the GSI framework. The process-map denial leaves runtime path resolution unknown.

**Unknown:** Whether Zygote or another process loaded either listed file; which path the loader resolved; whether the implementation is hardware-accelerated; GSI behavior.

**Not tested:** Elevated access, alternate proc paths, library contents, Vulkan enumeration, graphics workloads, GSI boot or device changes.

## Reproduction

The source files were retrieved in memory from the pinned Android 12 GSI branch with Gitiles and `curl -fsSL`; no source file was saved. Product inheritance is traced in E057; the package-list check read `target/product/base_system.mk` at the pinned `platform/build` commit above. The guarded device collector ran `adb -s <private-serial> shell pidof zygote64`, `adb -s <private-serial> shell pidof zygote`, and `adb -s <private-serial> shell cat /proc/<private-pid>/maps`. It discarded all map output except lines whose basename exactly matched `vulkan.hvgr_v200.so`.

An initial Gitiles request used an incorrect presumed `libs/vulkan/loader` path and returned HTTP 404; the repository listing identified the correct `vulkan/libvulkan` directory. The first map collector attempt encountered a host-side Python type mismatch while classifying the permission error. A corrected retry completed the same filtered query and reported permission denied for both map files. No privilege escalation or alternate proc path was attempted.
