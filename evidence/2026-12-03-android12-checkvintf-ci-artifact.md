# E099: Android 12 CI checkvintf artifact

**Capture date:** 2026-12-03

**Goal:** G004, formal Android 12 VINTF analysis.

**Research question:** Does public Android 12 CI expose a host `checkvintf` artifact even though the GSI status snapshot does not list the signed compliance target?

**Scope:** Read the public `aosp-android12-gsi` status JSON, check public artifact routes, inspect the matching Android 12 source definitions, download the standalone checker to private temporary storage and inspect it without host execution. Basic CLI introspection ran in an isolated Linux/amd64 container; the full compatibility invocation and device metadata are in E100. The two large `otatools.zip` archives were not downloaded.

**Tools:** curl 8.7.1, Python 3.14.4 standard library, Docker 29.10.1 (client/server), macOS 27.2.1 arm64, and debian:bookworm-slim image ID sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e (linux/amd64). Primary researcher: Codex agent (GPT-6-luna, max). A second GPT-6-luna (max) agent independently checked the CI artifact routes but did not download or inspect the artifacts. No human review was recorded.

## Findings

**External:** Android 12.0.0_r34 [`platform/system/libvintf/Android.bp`](https://android.googlesource.com/platform/system/libvintf/+/refs/tags/android-12.0.0_r34/Android.bp) defines `checkvintf` as a `cc_binary_host` module built from `check_vintf.cpp` and `HostFileSystem.cpp`. The pinned Android 12 GSI [`platform/system/libvintf/Android.bp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/Android.bp) and [`platform/build/core/Makefile`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/core/Makefile) confirm the same host module is included in the `otatools.zip` package. Android 12 Cuttlefish [`fetch_cvd.cc`](https://android.googlesource.com/device/google/cuttlefish/+/ab8e6ed6153ea66d5840dde1da29628fc1515972/host/commands/fetcher/fetch_cvd.cc) accepts an `otatools_build` and fetches `otatools.zip` through Android Build API.

**Observed:** The public [`aosp-android12-gsi` status JSON](https://ci.android.com/builds/branches/aosp-android12-gsi/status.json) identifies `aosp_arm64-userdebug` with `last_known_good_build` `17038929`. Unauthenticated HEAD requests on 2026-12-03 returned HTTP 200 for both artifact URLs:

| Target | Artifact | Content type | Content length |
|---|---|---|---:|
| `aosp_arm64-userdebug` | [`checkvintf`](https://ci.android.com/builds/submitted/17038929/aosp_arm64-userdebug/latest/checkvintf) | `application/octet-stream` | 19,198,792 bytes |
| `aosp_arm64-userdebug` | [`otatools.zip`](https://ci.android.com/builds/submitted/17038929/aosp_arm64-userdebug/latest/otatools.zip) | `application/zip` | 381,032,383 bytes |
| `aosp_cf_arm64_phone-userdebug` | [`otatools.zip`](https://ci.android.com/builds/submitted/17038929/aosp_cf_arm64_phone-userdebug/latest/otatools.zip) | `application/zip` | 381,032,368 bytes |

The second GPT-6-luna (max) agent independently confirmed HTTP 200 for the two `otatools.zip` routes. The Cuttlefish route was also rechecked locally. The archive contents were not inspected.

**Observed:** A direct GET to the standalone artifact route returned a 4,249-byte HTML Artifact Viewer page, not the binary. Its short-lived signed GCS artifact URL was parsed in memory and passed to curl through configuration on stdin; the URL was not logged or saved. The downloaded artifact is 19,198,792 bytes, SHA-256 `5b82d6e538c42dbc02775bbe2e4ec91121536d55dc7c972c6f6a9c6b3b1d744a`. `file` identifies an x86-64 GNU/Linux ELF PIE with interpreter `/lib64/ld-linux-x86-64.so.2`. Static ELF dependency parsing found `libdl.so.2`, `libpthread.so.0`, `libm.so.6`, `librt.so.1`, `libgcc_s.so.1` and `libc.so.6`. The Mac host and Docker server are arm64; direct host execution was not attempted.

**Observed:** In the isolated container, `--help` printed usage and returned 64; `--dump-file-list` returned 0 and listed `/system/etc/vintf/`, `/vendor/etc/vintf/`, `/odm/etc/vintf/`, `/product/etc/vintf/`, `/system_ext/etc/vintf/`, `/odm/etc/`, and legacy manifest/matrix paths under `/system` and `/vendor`. E100 records the full compatibility invocation and its result.

**Inference:** Public CI exposes a standalone `checkvintf` artifact and source rules place the host tool in `otatools.zip`. The standalone artifact is usable under linux/amd64 container emulation on this arm64 Mac. The available artifacts are associated with `aosp_arm64-userdebug` and `aosp_cf_arm64_phone-userdebug`, not the signed `gsi_arm64-user` compliance image.

**Unknown:** The binary's exact source revision and whether a signed compliance-GSI artifact exists through a different public route. CI's checked status snapshot does not list the signed target.

**Not tested in E099:** The two `otatools.zip` downloads, VTS/CTS, GSI boot, or device changes. E100 records a safe offline `checkvintf` run.

## Reproduction

The target record was selected from the public JSON with:

```sh
curl -fsSL https://ci.android.com/builds/branches/aosp-android12-gsi/status.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps([t for t in d.get("targets",[]) if t.get("name")=="aosp_arm64-userdebug"],sort_keys=True))'
```

It returned one target entry with ID `aosp-android12-gsi.aosp_arm64-userdebug` and last-known-good build `17038929`.

The artifact metadata was checked without downloading any file:

```sh
curl -sSI --max-time 20 https://ci.android.com/builds/submitted/17038929/aosp_arm64-userdebug/latest/checkvintf
curl -sSI --max-time 20 https://ci.android.com/builds/submitted/17038929/aosp_arm64-userdebug/latest/otatools.zip
curl -sSI --max-time 20 https://ci.android.com/builds/submitted/17038929/aosp_cf_arm64_phone-userdebug/latest/otatools.zip
```

All three responses were HTTP/2 200. The content types and sizes are listed above. The exact Android 12 Gitiles sources were fetched with `curl` using `?format=TEXT` and decoded from base64 in memory. An earlier Python `urllib` request failed certificate verification; no trust bypass was attempted, and curl retrieved the source successfully.

The viewer page was read from private temporary storage. The signed GCS URL was not retained. The downloaded binary and its inspection logs remain outside Git. No vendor or AOSP binary was run on the Mac host.

**Next:** Keep the signed `gsi_arm64-user` artifact and its final manifest unknown unless a public route is found. Do not treat the app-testing result in E100 as a compliance-GSI result.

**Privacy and safety:** Requests used public Android endpoints and sent no credentials. No Huawei contact, device state change, VTS/CTS run or repository copy of a binary or raw XML occurred.
