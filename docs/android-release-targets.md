# Android release targets

**Reviewed:** 2026-12-05

## Current targets

| Track | Release | SDK and API level | Status on 2026-12-05 | Source reference |
|---|---|---|---|---|
| Latest stable release | Android 17 QPR1 | SDK 37.1, API level 37 | Listed as stable on the official GSI release page; its AOSP manifest branch was not found in the checked ref query | No QPR1 manifest revision pinned |
| Latest AOSP source branch | Android 17 QPR2 | SDK 37.2, API level 37.2, CTS 17.2, 26Q4 | Latest AOSP release branch checked; QPR2 GSI channel is Beta; Wave 1 source-feasibility target | `android17-qpr2-release`, manifest commit `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821` |
| Android 17 preview | Android 17 QPR3 Beta 5 | Not recorded in the checked API table | Beta image dated 2026-12-01 | QPR3 GSI release notes; not the deployment target |
| Forward-compatibility research | Android 18 Beta 1 | API level 38 | First beta, in active development | Android 18 Beta release notes; public AOSP source revision not established |
| Vendor reference | HarmonyOS 4.3.0.118 on Android 12 | API level 31, VNDK 31 | Owner's MLR-W09 baseline | [`docs/device-baseline.md`](device-baseline.md) |

The checked official page lists Android 17 QPR1 as stable and QPR2 as Beta. QPR2 remains the Wave 1 source-feasibility target. Its GSI channel is Beta, so the project has not promoted QPR2 to the stable deployment target. The Android 12 system and Huawei vendor implementation remain the compatibility reference for MLR-W09.

Android Developers announced that Android 17 QPR2 reached AOSP on 2026-12-03 and identified SDK 37.2. The AOSP version table lists API level 37.2, CTS 17.2, and 26Q4. The same announcement identifies QPR1 as SDK 37.1. Android 18 Beta 1 has a 2026-12-03 release date and remains in active development.

The GSI release page lists Android 17 QPR1 as stable and Android 17 QPR2 as Beta, alongside Android 17 QPR3 Beta 5 dated 2026-12-01. QPR2 is the latest AOSP release branch checked, but it is not yet the stable GSI target. The page does not list a stable Android 17 QPR2 GSI or a signed `gsi_arm64-user` artifact. No `android17-qpr1-release` manifest branch was returned by the recorded ref query, so the QPR1 source baseline remains unpinned here.

## Pinned AOSP manifest

The public `android17-qpr2-release` manifest resolved to commit `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821` in the 2026-12-05 `git ls-remote` query. The separate `android-latest-release` ref resolved to `4d72de2fe043005a7b716283d562c4211bd9f02c`. AOSP documentation identifies `android17-qpr2-release` as the latest AOSP release branch.

The official build table lists tag `android-17.0.0_r2` at build `CP4A.261205.010`. The table labels the version Android 17 but does not identify that tag as the QPR2 source baseline. The annotated manifest tag object is `d40c0472bd677a097185b4a934b80b604fbd0055`; its peeled commit is `8946a827cad2f74782fc4aa96ce9196e56a40d15`. Use the QPR2 branch commit for this research target.

Use the explicit release branch for research. Record every repository revision from the manifest used for a build. The manifest commit alone does not identify a complete synced source tree.

Android 18 Beta documentation identifies a public beta program and emulator images. The current AOSP latest-release manifest still points to Android 17 QPR2. This review did not establish an Android 18 AOSP release branch or an immutable Android 18 source manifest revision.

## Migration risks

- Android 17 release notes state that vendor code using ION should fail and must be removed. E122 records a stock GLES `libion.so` dependency, but Huawei's actual ION API use remains unknown.
- AOSP's November 2026 GKI schedule update marks Linux 5.10 kernel retirement after April 2027. This schedule concerns GKI releases and does not establish that Huawei's non-GKI 5.10.43 kernel is incompatible.
- The Android 17 GSI license limits use to application compatibility testing. The earlier direct fetch without completing the page's agreement step is recorded as an access-condition deviation; E168 and E171 exclude all image-derived findings. This license does not cover the current OS feasibility work, so no further GSI artifact access or use is planned for this goal.
- Android 17 QPR2 build, VINTF, kernel, VNDK 31, and Maleoon graphics findings are summarized in [the roadmap](roadmap.md) and evidence E167–E177. E177 places the missing FCM 4 system matrix in the Android 12–17 source sequence. The VINTF assessment is source-level only; kernel support is not established; VNDK and graphics findings are partial.
- The Android 12 baseline does not establish boot authorization, recovery, Android 17 compatibility, or runtime behavior. The tablet remains locked, and no installation is authorized.

## Sources

- [Android 17 QPR2 is live in AOSP](https://developer.android.com/blog/posts/android-17-qpr-2-is-live-in-aosp), published 2026-12-03.
- [Android platform versions, API levels, and CTS versions](https://source.android.com/docs/setup/reference/build-numbers).
- [Get Android 17 QPR2](https://developer.android.com/about/versions/17/qpr2/get).
- [Generic System Image releases](https://developer.android.com/topic/generic-system-image/releases), including current Android 17 QPR2 and QPR3 preview labels.
- [AOSP site updates](https://source.android.com/docs/whatsnew/site-updates), including the `android-latest-release` branch mapping and November 2026 GKI schedule update.
- [Android 17 release notes](https://source.android.com/docs/whatsnew/android-17-release).
- [Android 18 Beta 1 release notes](https://developer.android.com/about/versions/18/release-notes), release date 2026-12-03.
- [The first beta of Android 18](https://developer.android.com/blog/posts/the-first-beta-of-android-18), published 2026-12-04.
- [Pinned Android 17 QPR2 AOSP manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821).

All external pages were accessed on 2026-12-05. Release status and branch heads can change. Recheck them at the start of each major integration cycle.
