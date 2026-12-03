# E070: Live HVGR graphics selector and source match

**Capture date:** 2026-12-03

**Research question:** Do the MLR-W09's read-only graphics properties and live kernel config match the Huawei tree's candidate GPU driver selection?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. The collector required exactly one ready ADB device and checked model, device ID, SDK and firmware marker before collecting an allowlisted property set. It read `/proc/config.gz` with ordinary `exec-out`, decompressed it in memory and retained only selected GPU config lines. The extracted Huawei source tree was searched as text. No raw config was saved, and no package script or binary was executed.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guarded device query returned `ro.hardware.vulkan=hvgr_v200`, `ro.opengles.version=196610`, `ro.hardware=Kirin9010B`, `ro.soc.manufacturer=Hisilicon`, `ro.soc.model=Kirin`, and `ro.board.platform=Kirin9010B`. `ro.hardware.egl`, `ro.hardware.gralloc`, `ro.vendor.opengles.version` and `ro.vendor.gpu.driver.version` were empty.

The ordinary `/proc/config.gz` read exited 0 and transferred 51,341 bytes. Its selected lines were `CONFIG_HISI_GPU=y`, `CONFIG_HVGR_V2XX=y` and `CONFIG_HVGR_PLATFORM_NAME="p0000301"`; `CONFIG_HVGR_V3XX`, `CONFIG_HVGR_V350` and `CONFIG_HVGR_V5XX` were unset. The candidate `merge_charlotte_defconfig` has the same values. In `kernel/drivers/gpu/hisi/kmd/Kbuild`, the v2xx config branch enables `HVGR_V200`, and the Kbuild maps that selector to `CHIP_VER_DIR=hvgr_v200`. The exact `hvgr_v200` text occurs in that Kbuild and its `datan/Kbuild`.

**Inference:** The runtime Vulkan property, active kernel config and candidate source all use the HVGR v2xx naming. This supports a platform-family source match. E071 later records SurfaceFlinger's renderer string. The exact firmware source and physical GPU IP remain unknown.

**Unknown:** Physical GPU IP and Vulkan feature level; whether the stock userspace graphics stack works with an alternative system; exact source-to-firmware correspondence.

**Not tested:** Vulkan API enumeration, graphics workloads, app compatibility, GSI boot or device changes.

## Reproduction

The collector ran `adb devices` and stopped unless exactly one device was ready. It then used `adb -s <private-serial> shell getprop <property>` for the four target guards and the properties listed above, followed by `adb -s <private-serial> exec-out cat /proc/config.gz`. The serial placeholder was kept in memory only. Python's `gzip` module parsed the config in memory.

From the extracted Huawei source tree root, the text checks were:

```sh
rg -n --hidden --no-ignore --glob '!**/.git/**' 'hvgr_v200' .
rg -n -i '(^|_)GPU|HVGR|HISI_GPU' kernel/arch/arm64/configs/merge_charlotte_defconfig
sed -n '20,95p' kernel/drivers/gpu/hisi/kmd/Kbuild
```

No source build was run.
