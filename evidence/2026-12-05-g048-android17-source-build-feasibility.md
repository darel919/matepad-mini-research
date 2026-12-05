# E167: Android 17 QPR2 source and build feasibility

**Evidence date:** 2026-12-05  
**Goal:** G048, assess a reproducible Android 17 QPR2 source build without making claims about device bootability.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), Android 12 API 31, VNDK 31.  
**Starting repository commit:** `00350c2518c853f84e87b8f8ec565cc82129dd95`

**Existing evidence:** E166 pins the selected QPR2 manifest head.  
**Artifact hash:** `default.xml` SHA-256 `8b0658adb6eb4d90336edf5b955356936706e668cad3829dacf56778ce8a2fcb`.  
**Tool versions:** Git 2.54.0 for the public ref query; curl and Python versions were not recorded for the manifest-hash command.

## Question and method

Does the official QPR2 source manifest identify a reproducible ARM64 framework build path? The review used public Gitiles metadata and AOSP documentation. No source sync, build, device query, or installation was performed. A manifest snapshot was fetched as text and hashed; no build binaries were downloaded.

The command used to hash the pinned manifest was:

```sh
curl -fsSL 'https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821/default.xml?format=TEXT' \
  | base64 -D \
  | python3 -c 'import sys,hashlib,xml.etree.ElementTree as ET; b=sys.stdin.buffer.read(); r=ET.fromstring(b); print("bytes",len(b)); print("sha256",hashlib.sha256(b).hexdigest()); print("projects",len(r.findall("project"))); print("default",r.find("default").attrib)'
```

Observed output: 111,632 bytes; SHA-256 `8b0658adb6eb4d90336edf5b955356936706e668cad3829dacf56778ce8a2fcb`; 1,089 projects; default revision `android17-qpr2-release`, remote `aosp`. The manifest has no per-project revision pins.

## Findings

- **Observed:** The official `android17-qpr2-release` manifest head is `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821` (2026-12-01). The pinned `default.xml` hash and project count are recorded above. Since its projects inherit the moving branch name, the branch commit plus manifest hash identify the manifest snapshot, but a completed sync still needs per-project revisions recorded.
- **Observed:** Tag `android-17.0.0_r2` is a general Android 17 release tag, not a QPR2-named tag; it peels to `8946a827cad2f74782fc4aa96ce9196e56a40d15`. The tag manifest project list matches the branch project list but differs in revision labels. `android-latest-release` resolved to `4d72de2fe043005a7b716283d562c4211bd9f02c`. Use the explicit QPR2 branch commit for this target.
- **Observed:** At QPR2 `platform/build` commit `db2af4273fbe327f4d082f92e42193fbbedc3d1b`, `target/product/AndroidProducts.mk` includes `generic_system_arm64.mk`, and `target/product/aosp_arm64.mk` inherits `gsi_release.mk`. An ARM64 GSI-capable source product exists; this does not establish a stable signed release artifact.
- **Observed:** The manifest includes APEX/module source projects and Android test/developer signing keys. A local source build would not be Google's signed image.
- **Observed:** The QPR2 manifest contains `prebuilts/vndk/v31`; `hardware/interfaces` includes compatibility matrices through 202704. This establishes source availability, not device compatibility.
- **Build blocker:** due to the host environment, unable to run the documented full source build.
- **Not tested:** `repo sync`, Soong build, artifact hashing after build, or independent rebuild.
- **Unknown:** Whether a stable, publicly accessible, signed `gsi_arm64-user` QPR2 artifact exists outside the official release page checked here.

## Reproducibility and limitations

The source baseline is identified, but a full sync, `repo manifest -r`, Soong build, artifact hash, and independent rebuild were not done. The AOSP release branch is a moving ref; freeze all project revisions from the actual sync before calling a future build reproducible. No generic product has been shown to boot on MLR-W09. Android 17 framework/VINTF, kernel, VNDK and graphics compatibility are covered separately by G049–G052.

**Goal status:** Source path identified; due to the host environment, unable to run the documented full source build. This is not a successful build.

**Technical impact:** The source baseline and candidate ARM64 product are identified. No local output, exact synced project revisions, signing identity or bootability is established.

**Contributor:** Claude Haiku 5.5 research sub-agent, with parent verification of the manifest hash.  
**Independent review:** Claude Haiku 5.5 xhigh reviewed the initial draft and corrected ARM64 GSI product framing, tag wording and host-spec exclusion. GPT-6 Luna xhigh follow-up found no remaining issues in the nine original review items and flagged the build-host requirements section; that section and its source citation were removed. **Human validation:** Not recorded.  
**Evidence maturity:** Public metadata and a locally recomputed manifest hash; no sync/build reproduction.  
**Privacy and license:** No device access or proprietary artifacts. Public source metadata and documentation only.

**Next actionable task:** When a build environment becomes available, sync the pinned QPR2 manifest, record all resolved project revisions with `repo manifest -r`, then build and hash the selected framework outputs.

## Sources

- [Pinned Android 17 QPR2 manifest](https://android.googlesource.com/platform/manifest/+/ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821), accessed 2026-12-05.
- [QPR2 `platform/build` at `db2af4273fbe327f4d082f92e42193fbbedc3d1b`](https://android.googlesource.com/platform/build/+/db2af4273fbe327f4d082f92e42193fbbedc3d1b/), accessed 2026-12-05.
- [AOSP build numbers](https://source.android.com/docs/setup/reference/build-numbers), accessed 2026-12-05.
- [Generic System Image releases](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-05.
- [Android 17 QPR2 is live in AOSP](https://developer.android.com/blog/posts/android-17-qpr-2-is-live-in-aosp), published 2026-12-03, accessed 2026-12-05.
