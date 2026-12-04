# E163: Kernel-inclusive Android 12 VINTF assessment

**Capture date:** 2026-12-04

**Goal:** G016, add Android 12 kernel version and configuration requirements to E100's metadata-only check.

**Research question:** Does the Android 12 `aosp_arm64-exp` app-testing image pass the pinned Android 12 kernel requirements against the guarded MLR-W09 kernel and the reproducible candidate kernel?

**Device/build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2).

**Scope:** Read-only ADB queries after the E094 four-property guard; offline extraction of VINTF XML from the E065 app-testing system image; and offline `checkvintf` runs in a restricted linux/amd64 container. No device state changed, and no binary from the image or device was run.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; Python 3.14.4; curl 8.7.1; Docker 29.10.1 client/server; Debian bookworm-slim linux/amd64 image ID `sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e`; e2fsprogs `debugfs` 1.47.0; Android 12 CI `checkvintf` build 17038929, SHA-256 `5b82d6e538c42dbc02775bbe2e4ec91121536d55dc7c972c6f6a9c6b3b1d744a`. The checker's exact source revision is unknown. Primary researcher: Codex GPT-6-luna (max). No independent review or human validation is recorded.

## Inputs

**Observed:** The guarded ADB check found one ready target. `ro.product.model`, `ro.product.device`, `ro.build.display.id` and `ro.build.version.incremental` matched E094. Read-only `uname -r` returned `5.10.43`. The device manifest declares target level 4 and has no `<kernel>` element with a kernel FCM level.

**Observed:** A fresh read of `/proc/config.gz` returned 51,341 compressed bytes. Python's gzip reader decompressed it in memory to 236,315 bytes and 8,529 lines. The decompressed SHA-256 is `39551114e954208c8eb9743b30aa933073667b36258de6206f59d4492fa15125`, matching E004. A mode-0600 copy remains in private temporary storage; no raw config was added to Git.

**Observed:** The candidate `.config` SHA-256 is `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144`. Its `include/config/kernel.release` and `include/generated/utsrelease.h` both report `5.10.43`. Its `Image.lz4` SHA-256 matches E117: `8a6c11abce7610e2f177b810d012f9a06d326f193ad36ed06c3e89de8c0b9f69`. The live and candidate configs are separate inputs. A full Kconfig-symbol comparison, with `# CONFIG_X is not set` normalized to `n`, reports 138 presence/value differences: 41 candidate-only, 84 live-only and 13 with different values. This compares the live config with E117's resolved candidate `.config`, not E004's source defconfig comparison.

**Observed:** The app-testing system image is the E065 `aosp_arm64-exp` artifact. Its `system.img` SHA-256 is `0d0e5645410978185e5a22e57b476d518ecbd4551fbf0a4c8db5710653dd7a1f`, matching E096/E161. Read-only `debugfs rdump` extracted 13 valid system and system_ext VINTF XML files. A fresh guarded capture read 11 vendor XML files and one ODM XML file. `find /product/etc/vintf` returned a missing-path result, with no permission denial; an empty product directory was mapped for the checker as in E100. The private capture manifest records each device file's path, byte length and digest, plus each partition query status.

## Android 12 kernel-check semantics

**External:** The pinned GSI libvintf source revision is `2e4ae1d2b76dc696733d57b556e616d658682145`. [`check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp) defines `--kernel <version:path/to/config>` and says kernel requirements are skipped when the option is omitted. The first field accepts `x.y.z`, a full kernel release string, or a file containing one. The config path must contain plain text, so `/proc/config.gz` needs decompression first.

**External:** [`KernelInfo.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/KernelInfo.cpp) compares the Linux version's major/minor pair and requires its minor revision to meet the matrix minimum. Kernel FCM level is a separate value. [`RuntimeInfo.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/RuntimeInfo.cpp) can infer that level from a recognized GKI release suffix; [`HalManifest.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/HalManifest.cpp) uses a manifest kernel level when supplied, and only infers it from the manifest target level for devices at level 5 or later. This device has target level 4, no kernel-level element, and a plain `5.10.43` release, so its kernel FCM level remains unspecified.

**External:** The default `KernelConfigParser` used by `checkvintf` is strict and does not turn `# CONFIG_X is not set` comments into stored `n` values. A missing config is accepted only for a matrix tristate requirement of `n`; a required `y` with no stored value fails. Kernel matrix conditions select which requirement fragments apply. See [`check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp), [`KernelConfigParser.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/KernelConfigParser.cpp), and [`KernelConfigTypedValue.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/KernelConfigTypedValue.cpp), accessed 2026-12-04.

## Framework kernel requirements

**Observed:** The app-testing image's framework matrices contain 13 kernel entries at level 3, 34 at level 4, 25 at level 5 and 26 at level 6. Version `5.10.43` appears in the level-6 matrix only. It has nine entries: one 254-setting base set and eight conditional fragments. For both inputs, the ARM64, `CONFIG_ACPI=n` and `CONFIG_EXT4_FS=y` fragments apply. Five other fragments do not match their conditions and are skipped. The active sets contain 269 assertions; all types are supported.

| Input | Matched settings | Missing required settings | Value mismatches | Skipped conditional fragments | Unsupported types |
|---|---:|---:|---:|---:|---:|
| Live `/proc/config.gz` | 260 | 9 | 0 | 5 | 0 |
| Candidate `.config` | 259 | 10 | 0 | 5 | 0 |

**Observed:** Both configs lack the enabled values required for `CONFIG_ANDROID_BINDERFS`, `CONFIG_BPF_JIT`, `CONFIG_TRACE_GPU_MEM`, `CONFIG_VETH`, `CONFIG_ARM64_SW_TTBR0_PAN`, `CONFIG_SHADOW_CALL_STACK`, `CONFIG_BPF_JIT_ALWAYS_ON`, `CONFIG_KFENCE` and `CONFIG_EXT4_FS_POSIX_ACL`. The candidate also lacks the required `CONFIG_STACKPROTECTOR_STRONG=y`; the live config has it. These are matrix feature and security settings, not runtime vulnerability findings.

**Observed:** The metadata-only invocation without `--kernel` exited 0 and printed `COMPATIBLE`, reproducing E100's scope. Adding `--kernel 5.10.43:/kernel/live.config` exited 65 and printed `INCOMPATIBLE`. The checker logged kernel level as unspecified and reported that kernel version `5.10.43` requires an explicit kernel FCM level. The candidate invocation with its own `.config` returned the same result. Neither formal invocation reached configuration matching.

**Observed:** A separate diagnostic added a private, synthetic vendor manifest fragment declaring kernel target level 6. This is not captured device metadata. With that declaration, the live and candidate runs both exited 65 and reported `Missing config CONFIG_ANDROID_BINDERFS`. The source-based setting counts above account for the other applicable entries; this diagnostic does not convert either actual input set into a compatible result.

**Conclusion:** The original E100 result remains a valid metadata-only `COMPATIBLE` result. The kernel-inclusive Android 12 check is `INCOMPATIBLE` for the captured live inputs because kernel FCM level is unspecified. The candidate check is also `INCOMPATIBLE` at that metadata gate. Even when level 6 is supplied only as a diagnostic assumption, the live config misses nine required enabled settings and the candidate misses ten. Neither the installed kernel nor E117's candidate config satisfies this Android 12 level-6 requirement set.

## Reproduction

The ADB wrapper required exactly one ready device and matched all four E094 identity properties before running these read-only queries:

~~~sh
adb shell uname -r
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.display.id
adb shell getprop ro.build.version.incremental
adb exec-out cat /proc/config.gz
adb shell find /vendor/etc/vintf -type f -name '*.xml' -print
adb shell find /odm/etc/vintf -type f -name '*.xml' -print
adb shell find /product/etc/vintf -type f -name '*.xml' -print
adb exec-out cat <allowlisted-vendor-or-odm-xml-path>
~~~

The host decompressed `/proc/config.gz` in memory, hashed the plain text, and saved a private mode-0600 copy. It saved each allowlisted VINTF file privately with a byte length and SHA-256. The device serial and raw ADB output were not retained.

The `checkvintf` runs used the E099 binary and E100 container restrictions. The input mounts map to the private app-testing `system` and `system_ext` trees, captured `vendor` and `odm` trees, and an empty `product` tree:

~~~sh
docker run --rm --platform linux/amd64 \
  --network none --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --user 65534:65534 \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --mount type=bind,src="$CHECKVINTF",dst=/checkvintf,readonly \
  --mount type=bind,src="$CASE",dst=/case,readonly \
  --mount type=bind,src="$KERNEL_INPUTS",dst=/kernel,readonly \
  --mount type=bind,src="$EMPTY_PRODUCT",dst=/empty-product,readonly \
  debian:bookworm-slim /checkvintf --check-compat \
  --dirmap /system:/case/system \
  --dirmap /system_ext:/case/system_ext \
  --dirmap /vendor:/case/vendor \
  --dirmap /odm:/case/odm \
  --dirmap /product:/empty-product \
  --property ro.product.first_api_level=31 \
  --property ro.boot.product.hardware.sku=MLR-W09 \
  --kernel 5.10.43:/kernel/live.config
~~~

Replace `live.config` with `candidate.config` for the candidate run. Remove `--kernel` for the metadata-only run. Full logs and all raw VINTF/config inputs remain outside Git.

**Exit summary:** metadata-only 0 / `COMPATIBLE`; live kernel-inclusive 65 / `INCOMPATIBLE`; candidate kernel-inclusive 65 / `INCOMPATIBLE`; synthetic level-6 live and candidate diagnostics 65 / `INCOMPATIBLE`.

**Limitations:** The standalone CI checker's exact source revision is unknown. The signed `gsi_arm64-user` compliance image is not available in the checked snapshot. The device does not provide a kernel FCM declaration, and neither config passes the level-6 diagnostic. This assessment does not test VTS/CTS, boot, service startup, hardware operation, or runtime behavior.

**Sources:** [E004](../evidence/2026-12-02-mlr-w09-4.3.0.118/E004-live-kernel-config.md), [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), [E065](../evidence/2026-12-03-android12-aosp-arm64-release-archive.md), [E096](../evidence/2026-12-03-android12-aosp-arm64-exp-manifest-screen.md), [E099](../evidence/2026-12-03-android12-checkvintf-ci-artifact.md), [E100](../evidence/2026-12-03-android12-checkvintf-offline-result.md), and [E117](2026-12-04-g008-clean-rebuild.md).

**Privacy:** The serial, full config, raw XML, private paths and raw checker logs are not in Git. No firmware or device binary was executed.
