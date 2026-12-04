# E161: G021 compiled libnativewindow provider comparison

**Goal ID:** G021  
**Capture date:** 2026-12-04  
**Repository baseline:** `f96502bfb23d92d3b0b250d5590961a1bd3aa64a`  
**Target context:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental `104.3.0.118C301`.

## Research question

Does the compiled Android 12 `libnativewindow.so` in the official `aosp_arm64-exp` image define the two version labels required by stock GLES, and does it export symbols matching the GLES imports assigned to those labels?

## Inputs and provenance

E065 identifies Google's Android 12 app-testing archive `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` and its published SHA-256. The archive URL is `https://dl.google.com/developers/android/sc/images/gsi/aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip`. The full download was 776,920,909 bytes and matched the published SHA-256 `6554a6c462618c770648ff210500f50e48e735bdcbec57f809d95a40559f5580`.

The ZIP directory contained the two entries recorded in E065: `system.img` and `vbmeta.img`. Python streamed `system.img` to a private mode-0600 temporary file, checked its recorded 1,774,059,520-byte size, and read it to EOF, which verified the ZIP CRC. The image SHA-256 was `0d0e5645410978185e5a22e57b476d518ecbd4551fbf0a4c8db5710653dd7a1f`.

The image's `/system/lib64/libnativewindow.so` file was copied to private temporary storage with e2fsprogs `debugfs -R dump`; `debugfs` ran without its read-write option. The extracted provider was 27,664 bytes with SHA-256 `14d28e33af5cf064439814f9e0dc7e8126635f6947032bf429d51dee852c8666`.

The stock GLES file was captured again through the previously owner-authorized read-only ADB flow. The exact four MLR-W09/HWMLR/build guards matched E094. The 6,875,640-byte capture matched E122 SHA-256 `2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e`.

## Method and commands

The collector downloaded the E065 archive with `curl -fsSL --retry 2 --connect-timeout 30 --max-time 600 <archive-url> -o <private-file>`, verified the published length and digest, and checked the ZIP entry names and sizes before extracting `system.img`. It did not execute or mount the image. It used `debugfs -R 'dump /system/lib64/libnativewindow.so <private-output>' <system.img>` to read the provider.

After `adb devices -l` and the four exact target-property guards, it streamed only `/vendor/lib64/egl/libGLES_v200.so` using `adb -s <private-serial> exec-out cat <allowlisted-path>`. GNU readelf inspected the consumer and provider dynamic symbol tables. The existing ELF version-record parser read the GLES version-needs records and provider version definitions. A one-off in-memory comparison associated imports by base name and version label; it retained no symbol names.

**Tool versions:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141; GNU readelf 2.47.20260726; e2fsprogs debugfs 1.47.4 (6-Mar-2025); curl 8.7.1; Python 3.14.4; macOS 27.2.1.

**Commands and status:** The archive download, ZIP check and `system.img` extraction exited 0; the archive digest matched E065 and the image CRC check completed. `debugfs -R dump` exited 0; its 28-byte stderr was the version banner. The four property guards and GLES stream exited 0, with the stream producing zero stderr bytes. Four GNU readelf dynamic-symbol invocations exited 0 with zero stderr bytes.

## Observed

- The published Android 12 release archive and the two-entry inventory match E065. The image identifies the `aosp_arm64-exp` app-testing build recorded there. E065 documents this build as separate from the signed `gsi_arm64-user` compliance target.
- The existing version-record parser found two GLES requirements from `libnativewindow.so`: `LIBNATIVEWINDOW` and `LIBNATIVEWINDOW_PLATFORM`. The compiled provider defines each label once. Both required hashes match their provider definitions, and the SysV hashes for both requirements and both definitions validate.
- GNU readelf associated three undefined GLES imports with `LIBNATIVEWINDOW` and one with `LIBNATIVEWINDOW_PLATFORM`. The actual provider exports a same-base-name, same-version candidate for all four imports. Each candidate is a single `FUNC GLOBAL DEFAULT` definition with a default version marker. No weak-only or duplicate candidate was found.
- The import from E160 with no base-name match in the 15 inspected stub and stock-vendor export sets has one matching default-version export in this compiled provider.
- E124's selected v31 `libnativewindow.so` LLNDK stub has no version definitions. Its pinned Android 12 source map defines both labels. The compiled app-testing provider contains both definitions and exports all four matching symbols.

## Inference

The compiled `libnativewindow.so` from the official Android 12 app-testing image satisfies both stock GLES nativewindow version-label/hash requirements in this static comparison. It also contains exact base-name and version-label candidates for the four imports associated with those requirements, including E160's previously unmatched import.

This resolves the provider-artifact gap for the inspected `aosp_arm64-exp` image. It does not establish which provider a running GSI would load or whether the Android linker admits and resolves these symbols in the relevant namespace.

## Unknown and not tested

The relationship between the app-testing image and the signed compliance image, the exact framework source revision used for this build, linker namespace eligibility, runtime loading, GLES initialization and graphics acceleration remain unknown. No GSI was linked or booted, and no vendor binary was executed.

## Limitations and corrections

The release image is Google's app-testing artifact. E065 identifies the signed `gsi_arm64-user` compliance target as a separate image. Results apply to the extracted provider in this exact archive. MLR-W09 runtime compatibility remains unknown.

An initial `debugfs ls -p /` summary parser did not identify the top-level `system` entry. Direct `debugfs stat` checks located `/system/lib64/libnativewindow.so`, and `debugfs -R dump` extracted that file successfully. The failed directory-name summary did not supply evidence about the library's presence.

**Evidence maturity:** L4 for the bounded static provider comparison in this exact app-testing image.  
**Independent review:** A separate GPT-6-Luna reviewer independently verified the archive size and SHA-256, two-entry ZIP inventory, image digest and CRC, extracted provider identity, version-label/hash checks, and 3/3 plus 1/1 per-label import/export counts. No actionable corrections were found. No human validation recorded.  
**Privacy assessment:** The report omits the ADB serial, raw GLES import names, full tool output and private temporary paths.  
**Goal status:** Complete for the compiled provider assessment of this official app-testing image. Namespace and runtime behavior remain untested.  
**Next:** Continue with G020 to formalize symbol-to-version association and classify every scoped GLES import.

## Sources

- [E065: official Android 12 AOSP ARM64 GSI release archive](2026-12-03-android12-aosp-arm64-release-archive.md)
- [E123: pinned VNDK 31 provider inventory](2026-12-04-stock-gles-vndk-name-mapping.md)
- [E124: stock GLES version-needs labels and nativewindow source map](2026-12-04-stock-gles-version-label-screen.md)
- [E132: reusable ELF version-record parser and GLES aggregate results](2026-12-04-stock-gles-version-record-hash-screen.md)
- [E160: G019 unmatched-import classification](2026-12-04-g019-gles-unmatched-import.md)
- [Android 12 GSI release page](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-04.
