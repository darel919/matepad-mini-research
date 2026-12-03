# E058: Android 12 GSI CI target availability

**Capture date:** 2026-12-03

**Research question:** Does the public AOSP CI status for the Android 12 GSI branch list the signed `gsi_arm64-user` compliance target whose artifacts could provide the assembled inputs missing from E057?

**Scope:** Read-only HTTP GET requests to the public Android CI branch `last-build-id` and `status.json` endpoints. No build artifact was downloaded, no licensed release page was used, and no device query ran.

**Tools:** curl 8.7.1, Python 3.14.4, browser-backed page review, macOS 27.2.1. The two branch metadata requests returned HTTP 200 and exit status 0; the later grid request failed with `URLError` before an HTTP response.

## Findings

**External:** AOSP's [GSI guidance](https://source.android.com/docs/core/tests/vts/gsi), accessed 2026-12-03, identifies signed `gsi_$arch-user` as the compliance build target for Android 12 launches. It also lists `gsi_arm64-userdebug` as a separate build target and uses it in a source-build example. The [Android CI dashboard guide](https://source.android.com/docs/setup/contribute/dashboard) describes build/artifact views and explains that a gray, slashed target is unavailable because it is not scheduled or enabled.

**Observed:** `https://ci.android.com/builds/branch/aosp-android12-gsi/last-build-id` returned `{"last_build_id":"17038929"}`. The matching [`status.json`](https://ci.android.com/builds/branches/aosp-android12-gsi/status.json) returned eight target entries: `aosp_arm64-userdebug`, `aosp_cf_arm64_phone-userdebug`, `aosp_cf_x86_64_only_phone-userdebug`, `aosp_cf_x86_64_phone-userdebug`, `aosp_x86_64-userdebug`, `gsi_car_arm64-userdebug`, `gsi_car_x86_64-userdebug` and `vndk`. Each entry reports `17038929` as its last known good build. The response contains neither `gsi_arm64-user` nor `gsi_arm64-userdebug`.

**Inference:** This status snapshot does not list the signed `gsi_arm64-user` compliance target or an associated last-known-good build. The status response alone does not establish whether a prebuilt exists through another route or older build, and it does not establish that the target cannot be built from source.

**Unknown:** Whether a signed `gsi_arm64-user` image or a complete assembled framework manifest is available through another public artifact route or an older CI build. E065 found a separate official `aosp_arm64-exp` app-testing archive; it is not the signed compliance target.

**Not tested:** Artifact download, full AOSP build, manifest assembly, `checkvintf`, VTS/CTS or device changes.

## Reproduction

The following public metadata requests returned HTTP 200 and exit status 0 on 2026-12-03:

```sh
curl -fsSL https://ci.android.com/builds/branch/aosp-android12-gsi/last-build-id
curl -fsSL https://ci.android.com/builds/branches/aosp-android12-gsi/status.json
```

The first response was the JSON shown above. The second response contained the eight target entries listed under Findings. Neither `gsi_arm64-user` nor `gsi_arm64-userdebug` was present. The public status endpoint does not provide a complete prebuilt-artifact catalog.

Earlier read-only route probes produced these results:

| Request path | Method | Result |
|---|---|---|
| `/builds/17038929/targets/aosp_arm64-userdebug/attempt` | GET | HTTP 401 |
| `/builds/17038929/targets/aosp_arm64-userdebug` | GET | HTTP 404 |
| `/builds/17038929/targets/aosp_arm64-userdebug/list.json` | GET | HTTP 404 |
| `/builds/submitted/17038929/aosp_arm64-userdebug/latest/list.json` | GET | HTTP 200, 3,577-byte HTML viewer page |
| `/builds/submitted/17038929/aosp_arm64-userdebug/latest/system.img` | HEAD | HTTP 404 |
| `/builds/submitted/17038929/aosp_arm64-userdebug/latest/target_files.zip` | HEAD | HTTP 404 |
| `/builds/submitted/17038929/aosp_arm64-userdebug/latest/manifest.xml` | HEAD | HTTP 404 |
| `/builds/submitted/17038929/aosp_arm64-userdebug/latest/system.img.zip` | HEAD | HTTP 404 |

These guessed paths do not establish artifact absence and contribute no target-availability finding. No path restriction was bypassed.

**Route follow-up (2026-12-03):** The GSI guide's CI link opened the public [`aosp-android12-gsi` branch grid](https://ci.android.com/builds/branches/aosp-android12-gsi/grid), but the available page reader exposed no target data. A direct Python `urllib` GET to that clean URL failed with `URLError` before an HTTP status was returned; the cause is unknown. This adds no artifact-availability finding.

**Search follow-up (2026-12-03):** Browser-backed searches restricted to `ci.android.com` for `gsi_arm64-user` and `aosp-android12-gsi` returned no indexed results. The exact queries were `site:ci.android.com/builds/ "gsi_arm64-user" "aosp-android12-gsi"`, `site:ci.android.com/builds/submitted/ "gsi_arm64-user"` and `site:ci.android.com/builds/branch/aosp-android12-gsi "gsi_arm64-user"`. Search-index coverage is unknown; these results add no artifact-availability finding.

**Android Developers release-page follow-up (2026-12-03):** The official Android 12 release page publishes `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` with a SHA-256 checksum. Its ZIP directory contains only `system.img` and `vbmeta.img`; see [E065](2026-12-03-android12-aosp-arm64-release-archive.md). This app-testing archive is not `gsi_arm64-user`, and the built manifest was not inspected.

**Exact compliance-target route follow-up (2026-12-03):** HEAD requests to `https://ci.android.com/builds/submitted/17038929/gsi_arm64-user/latest/{list.json,system.img,target_files.zip,manifest.xml}` each returned HTTP 404 with `text/html` and exit status 0. These requests cover only the named routes for the branch's recorded build ID; they do not establish availability through a different path or older build.

**CI revalidation (2026-12-03):** Fresh GET requests returned the same `last_build_id=17038929` and eight target entries, none named `gsi_arm64-user` or `gsi_arm64-userdebug`. The first local parser assumed the status JSON root was a list and reported zero entries; inspecting the schema showed an object with a `targets` list, and the corrected parser returned the eight entries. No absence conclusion was drawn from the initial parser result.

**Branch-grid HTTP follow-up (2026-12-03):** `curl` fetched the public grid URL with HTTP 200 (`text/html`, 4,036 bytes), title `Branch Grid`. The HTML contains the page shell but no `gsi_arm64-user`, `gsi_arm64-userdebug`, `17038929` or `status.json` text. Its static client script references separate build-list APIs; those APIs were not called. This page response does not expose historical build or artifact data.

**Anonymous build-list API follow-up (2026-12-03):** Static inspection of the served client script shows a POST to `/api/buildids/list` with a serialized request whose branch is field 1. Its URL resolver leaves relative paths same-origin on `ci.android.com`; it switches to a backend prefix only for corporate hosts. One credential-free request to `https://ci.android.com/api/buildids/list`, containing only the `aosp-android12-gsi` branch, returned HTTP 404 (`text/html`, 255 bytes; curl exit 0). The request sent no cookie, authorization header or API key. This confirms the observed response for the client path but does not establish global route or artifact absence; no retry or alternate route was attempted.

**Next at original capture:** Keep the signed compliance target's availability and the final GSI framework manifest unknown; the published app-testing archive does not resolve either question.

**Artifact-tool follow-up (2026-12-03):** E099 found that `aosp_arm64-userdebug` build `17038929` has public `checkvintf` and `otatools.zip` artifact routes. A separate `aosp_cf_arm64_phone-userdebug` target on the same branch/build also has a public `otatools.zip` route. The standalone checker was downloaded and inspected; the two ZIP archives were not downloaded. E100 records an offline `checkvintf` result of `COMPATIBLE` for the official `aosp_arm64-exp` app-testing image with captured MLR-W09 vendor/ODM metadata. This does not establish availability of the signed `gsi_arm64-user` image or its assembled manifest. See [E099](2026-12-03-android12-checkvintf-ci-artifact.md) and [E100](2026-12-03-android12-checkvintf-offline-result.md).
