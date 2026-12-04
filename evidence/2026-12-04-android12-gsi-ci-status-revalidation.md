# E138: Android 12 GSI CI status revalidation

**Capture date:** 2026-12-04

**Goal:** G010, recheck whether the official Android 12 GSI CI index now lists the signed `gsi_arm64-user` compliance target or the separate `gsi_arm64-userdebug` variant.

**Research question:** Has the public `aosp-android12-gsi` branch status changed since E058's 2026-12-03 capture?

**Scope:** Two read-only GETs to the public branch `last-build-id` and `status.json` endpoints. No artifact route was requested because the status did not add the target. No device query or account access occurred.

**Tools:** curl 8.7.1; Python 3.14.4 standard library; browser-backed web open (version not exposed); macOS 27.2.1.

## Findings

**Observed:** The browser open tool could not access either CI metadata URL. Both requests through curl exited 0 with HTTP 200 and zero stderr bytes. The `last-build-id` body was 28 bytes and parsed to build `17038929`; `status.json` was 2,057 bytes and parsed as an object containing eight targets. Their names are `aosp_arm64-userdebug`, `aosp_cf_arm64_phone-userdebug`, `aosp_cf_x86_64_only_phone-userdebug`, `aosp_cf_x86_64_phone-userdebug`, `aosp_x86_64-userdebug`, `gsi_car_arm64-userdebug`, `gsi_car_x86_64-userdebug`, and `vndk`. Neither `gsi_arm64-user` nor `gsi_arm64-userdebug` is present. This matches E058's last-build ID and target set.

The read-only requests were:

```sh
curl -fsSL --max-time 30 -w '\nHTTP_STATUS:%{http_code}' https://ci.android.com/builds/branch/aosp-android12-gsi/last-build-id
curl -fsSL --max-time 30 -w '\nHTTP_STATUS:%{http_code}' https://ci.android.com/builds/branches/aosp-android12-gsi/status.json
```

Sanitized parsed result:

```text
last_build_id=17038929
target_count=8
gsi_arm64-user_present=false
gsi_arm64-userdebug_present=false
```

**Inference:** The public branch status still does not list the signed compliance target or the userdebug variant. The unchanged status provides no new official artifact lead.

**Unknown:** Whether the signed image or assembled framework manifest is available from another public route or an older build. E065's app-testing archive remains a separate target.

**Not tested:** Artifact download, target-files inspection, manifest assembly, GSI build, or device operation. E058's previously documented artifact routes were not repeated.

**Sources:** [AOSP Android 12 GSI CI last-build ID](https://ci.android.com/builds/branch/aosp-android12-gsi/last-build-id), [CI status JSON](https://ci.android.com/builds/branches/aosp-android12-gsi/status.json), [E058](2026-12-03-android12-gsi-ci-target-availability.md), and [E065](2026-12-03-android12-aosp-arm64-release-archive.md).

**Status:** The signed target and final compliance manifest remain unresolved. This dated recheck found no change in the public index.

**Independent review:** A separate GPT-6-luna (max) reviewer independently requested both metadata URLs and confirmed HTTP 200, unchanged build ID `17038929`, and the same eight targets with neither queried GSI target present. It found no privacy or claim-boundary issue. No human validation has been recorded.

**Next:** Keep the signed target and manifest unknown. Recheck artifact routes only if a public CI status change or new official build ID provides a new candidate.
