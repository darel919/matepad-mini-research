# E166: Android 17 QPR2 release target

**Evidence date:** 2026-12-05  
**Goal ID:** G047  
**Target device:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2).  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

## Research question

Which stable Android release is currently listed, and what is the latest public AOSP release branch for source research?

## Method and provenance

Reviewed official Android Developers and AOSP release pages on 2026-12-05. Queried the official AOSP manifest refs with read-only Git:

```sh
git ls-remote --heads https://android.googlesource.com/platform/manifest refs/heads/android17-qpr1-release refs/heads/android17-qpr2-release refs/heads/android-latest-release
```

The command exited 0 and returned:

```text
4d72de2fe043005a7b716283d562c4211bd9f02c	refs/heads/android-latest-release
ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821	refs/heads/android17-qpr2-release
```

Git reported version 2.54.0. The public-page retrieval tool did not report a version. No device was queried, no source tree was synced, and no build or install was attempted.

The tag lookup also exited 0:

```sh
git ls-remote --tags --refs https://android.googlesource.com/platform/manifest 'refs/tags/android-17*' 'refs/tags/*qpr2*'
```

The `android-17.0.0_r1` tag object was `7a9e46ba6ed424f922a3457f4964e67e0b966201`, peeling to commit `5bc9a7ce1cd78dd53613bbfd0ebf506e1e4adb0f`. The `android-17.0.0_r2` tag object was `d40c0472bd677a097185b4a934b80b604fbd0055`. A second read-only query distinguished the r2 annotated tag object from the commit it names:

```sh
git ls-remote https://android.googlesource.com/platform/manifest 'refs/tags/android-17.0.0_r2' 'refs/tags/android-17.0.0_r2^{}'
```

It exited 0 and returned tag object `d40c0472bd677a097185b4a934b80b604fbd0055` and peeled commit `8946a827cad2f74782fc4aa96ce9196e56a40d15`. The AOSP build table lists r2 at build `CP4A.261205.010` under Android 17. Neither tag is named as the QPR2 source baseline.

## Findings

- **External:** Android Developers announced Android 17 QPR2 in AOSP on 2026-12-03 and identified SDK 37.2.
- **External:** The AOSP version table lists Android 17 QPR2 as API level 37.2, CTS 17.2, and 26Q4. It lists the Android 17 major release as API level 37.
- **External:** Google's Android 17 QPR2 page lists over-the-air updates for supported Pixel devices.
- **External:** The official GSI page lists Android 17 QPR1 as stable and QPR2 as Beta. Android Developers identifies QPR1 as SDK 37.1 and QPR2 as SDK 37.2. The page also lists Android 17 QPR3 Beta 5 dated 2026-12-01. It does not list a stable QPR2 GSI or signed `gsi_arm64-user` entry. GSI use is subject to the terms for each download.
- **Observed:** The official AOSP manifest's `android17-qpr2-release` ref resolved to `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821` during the recorded query.
- **Observed:** The separate `android-latest-release` ref resolved to `4d72de2fe043005a7b716283d562c4211bd9f02c` during that query.
- **Observed:** Tags `android-17.0.0_r1` and `android-17.0.0_r2` resolve to the annotated objects and peeled commits recorded above. The bounded `*qpr2*` tag lookup returned no Android 17 QPR2-named tag.
- **External:** The AOSP build table associates `android-17.0.0_r2` with build `CP4A.261205.010`, labels it Android 17, and does not state that it is the Android 17 QPR2 source baseline.
- **External:** AOSP site updates identify `android17-qpr2-release` as the latest AOSP release branch behind `android-latest-release`.
- **External:** Android 18 Beta 1 has a release date of 2026-12-03 and is described as an active development release. The AOSP latest-release manifest still points to Android 17 QPR2.
- **Inference:** The latest stable Android 17 GSI channel listed is QPR1 (SDK 37.1). QPR2 (SDK 37.2) is the latest AOSP release branch and remains the Wave 1 source-feasibility target; the public GSI page labels its QPR2 images Beta. The `android17-qpr1-release` manifest branch was not found, so this record does not pin a QPR1 source manifest. Android 18 Beta 1 is the separate forward experimental target.
- **Unknown:** This query did not sync the manifest or inventory every repository revision. The exact Android 18 AOSP source baseline remains unknown.
- **Not tested:** Build output, full VINTF compatibility, kernel compatibility, VNDK compatibility, graphics runtime, device boot, installation, or hardware behavior.

## Migration risks and impact

Android 17 release notes say vendor code using ION "should fail" and must be removed. E122 records a stock GLES `libion.so` dependency; whether Huawei vendor code calls ION is unknown. AOSP's GKI support schedule does not classify the tablet's non-GKI Huawei kernel. Goals G049–G052 assess framework VINTF, kernel requirements, VNDK 31, and graphics dependencies against QPR2 source.

The release target registry is [docs/android-release-targets.md](../docs/android-release-targets.md). The Android 12 device baseline remains the vendor reference, not the deployment target.

**Evidence maturity:** Official release documentation and a timestamped public manifest-ref query. No GSI image was downloaded for this evidence. No device or build validation.

**Independent reviewer:** Claude Haiku 5.5 xhigh reviewed the initial draft and corrected release-status, ION and tag coverage wording; edits applied. No re-review after edits.  
**Human validation:** Not recorded.  
**Privacy and license:** No device identifiers beyond the public model and firmware baseline were added. No proprietary artifacts were copied.

**G047 status:** Complete for stable-channel status and latest AOSP branch identification. The stable QPR1 source baseline remains unpinned; the QPR2 branch is pinned. Recheck when Android release status changes.

**Next actionable task:** Recheck official Android release pages, GSI channel status and AOSP manifest refs at the next major integration cycle.

## Sources

- [Android 17 QPR2 AOSP announcement, with SDK 37.2 and QPR1 SDK 37.1](https://developer.android.com/blog/posts/android-17-qpr-2-is-live-in-aosp), published 2026-12-03, accessed 2026-12-05.
- [Android platform versions, API levels, and CTS versions](https://source.android.com/docs/setup/reference/build-numbers), accessed 2026-12-05.
- [Get Android 17 QPR2](https://developer.android.com/about/versions/17/qpr2/get), accessed 2026-12-05.
- [Generic System Image releases](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-05.
- [AOSP site updates](https://source.android.com/docs/whatsnew/site-updates), accessed 2026-12-05.
- [Android 17 release notes](https://source.android.com/docs/whatsnew/android-17-release), accessed 2026-12-05.
- [Android 18 Beta 1 release notes](https://developer.android.com/about/versions/18/release-notes), accessed 2026-12-05.
- [The first beta of Android 18](https://developer.android.com/blog/posts/the-first-beta-of-android-18), published 2026-12-04, accessed 2026-12-05.
- [Pinned Android 17 QPR2 AOSP manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
