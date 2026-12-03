# E071: SurfaceFlinger GPU renderer string

**Capture date:** 2026-12-03

**Research question:** What renderer and OpenGL ES version does the running MLR-W09 report, and does its driver release prefix appear in the candidate Huawei kernel source?

**Device/build:** MLR-W09 / HWMLR, Android API 31, firmware display ID matched the known `4.3.0.118` marker. The ADB serial was not retained.

**Authorization and scope:** The owner authorized read-only ADB probes. The collector required exactly one ready ADB device and rechecked the model, device ID, SDK and firmware marker. It captured `dumpsys SurfaceFlinger` in memory, kept only the `GLES:` line and discarded the rest. No raw surface list or dump was saved.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** `dumpsys SurfaceFlinger` exited 0 and returned 161,864 bytes with no stderr. The in-memory filter found one graphics line: `GLES: HUAWEI, Maleoon 910, OpenGL ES 3.2 B265.<suffix omitted>`. The hash-like driver suffix was not retained here. The candidate source sets `HVGR_RELEASE_NAME ?= "B265"` in `kernel/drivers/gpu/hisi/kmd/Kbuild`.

The same Kbuild describes `HVGR_RELEASE_NAME` as the driver version string returned to userspace through an ioctl. This strengthens the B265 source/runtime correlation but does not identify the physical GPU IP or prove that this tree matches firmware `.118`.

The live `CONFIG_HVGR_PLATFORM_NAME="p0000301"` also matches the candidate defconfig. A tree search found the selector in that defconfig and the main and platform Kbuild files. The platform Kbuild uses it to select SMC/FFA source files; the searched source text does not map the selector to the `Maleoon 910` renderer label.

An exact text search for `ro.hardware.vulkan`, `higpu.v200` and `hvgr_v200` under the extracted tree's `external` and `vendor` directories returned no matches. This screen does not cover binary contents or differently named userspace driver files.

**Inference:** SurfaceFlinger reports a Huawei Maleoon 910 renderer label and OpenGL ES 3.2. Its visible `B265` release prefix matches the candidate kernel source default. Along with E070's live `HVGR_V2XX` config and `hvgr_v200` property, this strengthens the platform-family source match. The `p0000301` selector does not provide a model mapping in the searched source, and the renderer label does not identify the physical GPU IP. E073 later records Android's declared Vulkan version and global load counters.

**Unknown:** Physical GPU IP, actual Vulkan behavior under another system, and whether the candidate kernel tree matches firmware `.118` exactly.

**Not tested:** Vulkan enumeration, graphics workloads, application compatibility, GSI boot or device changes.

## Reproduction

The collector guarded `adb shell dumpsys SurfaceFlinger` with the target checks recorded in E070. Python captured stdout in memory and printed only lines matching `^\s*GLES\s*:`. It did not save the raw dump.

From the extracted Huawei source tree root:

```sh
rg -n --hidden --no-ignore --glob '!**/.git/**' 'ro.hardware.vulkan|higpu.v200|hvgr_v200' external vendor
rg -n 'HVGR_RELEASE_NAME' kernel/drivers/gpu/hisi/kmd/Kbuild
rg -n --hidden --no-ignore --glob '!**/.git/**' -i 'p0000301|maleoon[ _-]?910|CONFIG_HVGR_PLATFORM_NAME' .
sed -n '1,25p' kernel/drivers/gpu/hisi/kmd/platform/Kbuild
```

The first search returned exit status 1 with no output or stderr. The second found the `B265` default in the Kbuild file.
