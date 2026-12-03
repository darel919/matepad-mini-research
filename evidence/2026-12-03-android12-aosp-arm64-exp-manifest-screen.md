# E096: Android 12 aosp_arm64-exp VINTF manifest screen

**Capture date:** 2026-12-03

**Research question:** What does the available official Android 12 `aosp_arm64-exp` system image declare against the MLR-W09 vendor compatibility matrix?

**Scope:** Downloaded Google’s official Android 12 app-testing archive, verified its published SHA-256, streamed system.img to private temporary storage, and read its ext4 VINTF XML files with debugfs in read-only mode. Parsed framework manifest declarations and compared them against the 11 HIDL entries in E005. No device query ran and no image binary was executed. This archive is aosp_arm64-exp, not the signed gsi_arm64-user compliance target.

**Tools:** curl 8.7.1, Python 3.14.4 standard library (`zipfile`, `xml.etree.ElementTree`), `shasum`, `file`, e2fsprogs `debugfs` 1.47.4, macOS 27.2.1. Collector: Codex agent (GPT-6-luna). No separate human review was recorded.

## Findings

**External:** Google's [Android 12 GSI release page](https://developer.android.com/topic/generic-system-image/releases) publishes `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` and SHA-256 `6554a6c462618c770648ff210500f50e48e735bdcbec57f809d95a40559f5580`. AOSP's [GSI guidance](https://source.android.com/docs/core/tests/vts/gsi) distinguishes `aosp_arm64` app-testing images from the signed `gsi_arm64-user` compliance target. The CI/source-target availability limits are recorded in [E058](2026-12-03-android12-gsi-ci-target-availability.md) and [E065](2026-12-03-android12-aosp-arm64-release-archive.md).

**Observed:** The downloaded archive is 776,920,909 bytes and its SHA-256 matches Google's published value. Its ZIP directory contains `system.img` (1,774,059,520 bytes) and `vbmeta.img` (4,096 bytes). The extracted private `system.img` is 1,774,059,520 bytes with SHA-256 `0d0e5645410978185e5a22e57b476d518ecbd4551fbf0a4c8db5710653dd7a1f`. `debugfs` read its ext4 filesystem metadata successfully.

**Observed:** Eight framework-manifest XML files were present across `/etc/vintf/manifest.xml`, `/etc/vintf/manifest/` fragments and `/system_ext/etc/vintf/manifest.xml`. The root manifest is framework version 4.0 with nine `<hal>` entries; included fragments contribute the allocator declaration; the `system_ext` manifest has no HAL entries.

**Observed:** Manual package/version/interface matching against the 11 HIDL entries in E005 found all eight mandatory tuples and none of the three optional tuples in this image's framework manifest. E100 corrected E005's optional flags after re-reading the XML attributes from a private read-only capture.

| E005 matrix entry | Optional | Image framework-manifest declaration | Result |
|---|---|---|---|
| `android.frameworks.displayservice` / `IDisplayService/default` 1.0 | No | 1.0 | Match |
| `android.frameworks.gpucommon` / `IGpuCommon/gpucommon` 1.0 | Yes | Absent | Optional; not declared |
| `android.frameworks.schedulerservice` / `ISchedulingPolicyService/default` 1.0 | No | 1.0 | Match |
| `android.frameworks.sensorservice` / `ISensorManager/default` 1.0 | No | 1.0 | Match |
| `android.hardware.configstore` / `ISurfaceFlingerConfigs/default` 1.0 | Yes | Absent | Optional; not declared |
| `android.hidl.allocator` / `IAllocator/ashmem` 1.0 | No | 1.0 in a system manifest fragment | Match |
| `android.hidl.manager` / `IServiceManager/default` 1.0 | No | 1.2 | Match; Android 12 libvintf semantics are documented in E063 |
| `android.hidl.memory` / `IMapper/ashmem` 1.0 | No | 1.0 | Match |
| `android.hidl.token` / `ITokenManager/default` 1.0 | No | 1.0 | Match |
| `android.system.wifi.keystore` / `IKeystore/default` 1.0 | No | 1.0 | Match |
| `vendor.huawei.hardware.ai` / `IAiEngineService/default` 1.0 | Yes | Absent | Optional; not declared |

**Observed:** The host has no `checkvintf` executable in `PATH`, and no standalone host binary was found in the checked local source tree. `checkvintf`, VTS and CTS were not run.

**Inference:** This app-testing image's framework manifest declares every mandatory tuple in the E005 device matrix; it omits three optional tuples. This agrees with the formal `COMPATIBLE` result in E100, but does not establish VINTF compatibility for the signed Android 12 GSI compliance product or runtime interface operation.

**Unknown:** The exact `gsi_arm64-user` manifest and its public artifact availability, plus runtime HAL or graphics operation on MLR-W09.

**Not tested at this capture:** Formal `checkvintf`, GSI boot, VTS/CTS, service startup, graphics workloads or device changes. E100 later records the formal check against this app-testing image.

## Reproduction

The archive URL and published checksum are in E065. The official ZIP was downloaded to a new private temporary file, checked with `shasum -a 256`, and read with Python `zipfile`. The image was streamed without `extractall`:

```sh
python3 - "$ARCHIVE" "$SYSTEM_IMAGE" <<'PY'
import sys, zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    with archive.open('system.img') as source, open(sys.argv[2], 'xb') as target:
        while block := source.read(1024 * 1024):
            target.write(block)
PY
```

debugfs -R 'stats' <system-image> returned ext4 metadata. The XML files were read individually with debugfs -R 'cat <path>' <system-image> and parsed in memory with ElementTree. No raw XML or image bytes were saved in Git. E005 supplied the matrix-entry set and optional flags as corrected in E100; E063 supplied the HIDL version-range interpretation for the manager 1.2 declaration.

**Privacy:** The image archive and extracted filesystem remain outside the repository. No device data, serial, MAC, user path or raw bugreport is included.
