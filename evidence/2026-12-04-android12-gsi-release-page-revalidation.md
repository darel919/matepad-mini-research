# E139: Android 12 GSI release-page revalidation

**Capture date:** 2026-12-04

**Goal:** G010, recheck the official Android 12 GSI release page for a newly listed signed compliance image.

**Research question:** Does the current Android Developers release page publish the Android 12 `gsi_arm64-user` compliance target, or does it still list only the app-testing archive?

**Scope:** Read-only browser opens and text searches of the official Android Developers GSI release page and AOSP GSI compliance guidance. No archive or image was downloaded. No device query occurred.

**Tools:** Browser-backed web open/find (version not exposed).

## Findings

**External:** AOSP's [GSI compliance guidance](https://source.android.com/docs/core/tests/vts/gsi), accessed 2026-12-04, identifies signed `gsi_$arch-user` as the compliance target for devices launching with Android 12. Its target table names `gsi_arm64-user` for ARM64 and keeps `aosp_$arch` for app developers.

**Observed:** The current [Android Developers GSI release page](https://developer.android.com/topic/generic-system-image/releases) was accessible through the browser tool. Its current top section includes Android 17 QPR3 data dated 2026-12-01. The page's Android 12 section still shows a release date of 2022-07-06 and build `SQ3A.220705.003.A1`; its ARM64 entry is `aosp_arm64-exp-SQ3A.220705.003.A1-8672226-6554a6c4.zip` with SHA-256 `6554a6c462618c770648ff210500f50e48e735bdcbec57f809d95a40559f5580`. The other rows are ARM64+GMS and x86_64 variants. A page-wide text search for `gsi_arm64-user` returned no match. The Android 12 ARM64 entry is the same app-testing archive recorded in E065, not the signed compliance target.

**Inference:** The current release page has not added a signed Android 12 ARM64 compliance archive. This page-only result does not establish availability through Android CI, an older build, or another public artifact route; E138 separately records the current CI status.

**Unknown:** Whether a signed `gsi_arm64-user` artifact or its assembled framework manifest is available outside this release page.

**Not tested:** Artifact download, ZIP inspection, target-files inspection, manifest assembly, build, or device operation.

**Sources:** [Android Developers GSI release page](https://developer.android.com/topic/generic-system-image/releases), [AOSP GSI compliance guidance](https://source.android.com/docs/core/tests/vts/gsi), [E058](2026-12-03-android12-gsi-ci-target-availability.md), [E065](2026-12-03-android12-aosp-arm64-release-archive.md), and [E138](2026-12-04-android12-gsi-ci-status-revalidation.md).

**Status:** The release page still exposes the app-testing archive, not a signed compliance image. The signed target and final compliance manifest remain unresolved.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed the Android 12 release entry and checksum, the no-match text search, and the AOSP guidance's signed-target distinction. It found no actionable issue and confirmed the page-only limits. No human validation has been recorded.

**Next:** Keep the developer archive separate from the compliance target. Revisit compliance artifacts only if an official CI status/build ID or release-page entry changes.
