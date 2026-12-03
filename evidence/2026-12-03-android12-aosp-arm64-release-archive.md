# E065: Official Android 12 AOSP ARM64 GSI release archive

**Capture date:** 2026-12-03

**Research question:** Does the official Android 12 GSI release page provide the signed `gsi_arm64-user` compliance image, or a separate app-testing build?

**Scope:** Read-only retrieval of the official Android Developers release page, a HEAD request to its Android 12 ARM64 archive, and an HTTP Range request for the ZIP central-directory tail. The full archive and image were not downloaded. No device query ran.

**Tools:** curl 8.7.1, Python 3.14.4 standard library HTML/ZIP parsers, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** The [Android 12 GSI release page](https://developer.android.com/topic/generic-system-image/releases) lists an ARM64 archive named `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` and publishes SHA-256 `6554a6c462618c770648ff210500f50e48e735bdcbec57f809d95a40559f5580`. AOSP's [GSI guidance](https://source.android.com/docs/core/tests/vts/gsi) identifies signed `gsi_arm64-user` as the Android 12 compliance target and retains `aosp_arm64` for app developers.

**Observed:** The archive link on the official page returned HTTP 200 to HEAD with `Content-Length: 776920909`, `Content-Type: application/zip`, and `Last-Modified: Mon, 11 Jul 2022 20:10:03 GMT`. A bounded request for bytes `776855352-776920908` returned HTTP 206 and exactly 65,557 bytes. Parsing the ZIP end record and central directory found two entries: `system.img` (deflate; 776,918,320 compressed bytes, 1,774,059,520 uncompressed bytes) and `vbmeta.img` (deflate; 2,271 compressed bytes, 4,096 uncompressed bytes). There is no separate VINTF manifest or target-files archive in the ZIP directory.

**Inference:** The published Android 12 `aosp_arm64-exp` app-testing image is distinct from the signed `gsi_arm64-user` compliance target. It does not resolve whether the signed compliance target is available through another route. Its archive has no small manifest sidecar; obtaining its built system manifest would require downloading and inspecting `system.img`, and that result would still not establish the `gsi_arm64` compliance manifest.

**Unknown:** Availability of a signed Android 12 `gsi_arm64-user` archive through another public route or older CI build; VINTF contents of this `aosp_arm64-exp` system image; whether that image's manifest matches the `gsi_arm64` compliance product.

**Not tested:** Full archive download, image extraction, manifest parsing, `checkvintf`, VTS/CTS or device changes.

## Reproduction

The release page was fetched with `curl -fsSL` and parsed in memory to identify the published Android 12 ARM64 link and adjacent checksum. The linked archive URL is:

```text
https://dl.google.com/developers/android/sc/images/gsi/aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip
```

The following metadata checks were run; the range transfer was limited to 100,000 bytes:

```sh
curl -fsSI --max-time 30 <archive-url>
curl -fsS -D - -o /dev/null --range 776855352-776920908 --max-filesize 100000 <archive-url>
```

The ZIP end record and central-directory fields were parsed from the 65,557-byte response using Python's `struct` module. No archive bytes were saved to disk.
