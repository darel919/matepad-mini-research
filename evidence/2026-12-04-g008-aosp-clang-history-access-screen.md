# E135: G008 AOSP Clang history access screen

**Capture date:** 2026-12-04

**Goal:** G008, check whether the official AOSP prebuilt history exposes an earlier `clang-r416183b1` snapshot that can be compared with E107's recorded archive digest.

**Research question:** Does the public Gitiles history for the Android 12 release branch's `clang-r416183b1` directory enumerate revisions that could identify E107's archive input?

**Scope:** Read only the public Git ref and Gitiles history metadata for `platform/prebuilts/clang/host/linux-x86`. No toolchain archive or binary was downloaded or executed. No device query or Huawei contact occurred.

**Method:** Queried the public `android12-release` Git ref with `git ls-remote`, tried a browser-backed open of the Gitiles path-history URL, and requested its JSON history through both the literal `+log` route and percent-encoded `%2Blog` path form. The history response body was not retained.

**Tools:** Git 2.54.0; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1.

## Findings

**Observed:** `git ls-remote https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 refs/heads/android12-release` exited 0 and returned commit `3f17560d9bd078537f29294c2bcf80b591821a09`, the same moving-branch commit recorded in E117. Both Gitiles history URL forms returned HTTP 401 with 56-byte response bodies. The final status-reporting curl wrappers exited 0 with zero stderr bytes. An initial `curl -fsSL` attempt ended with exit 56; forcing HTTP/1.1 allowed the server's 401 response to be observed, and the same access status persisted on the encoded-path request.

The browser-backed open tool also reported the encoded path as inaccessible and returned no page content.

**Inference:** The Android 12 release branch currently points to the snapshot E117 already checked. These public history requests did not enumerate earlier path revisions, so this screen produced no new candidate archive to compare with E107's SHA-256.

**Unknown at E135 capture:** The public source history did not identify E107's archive locator or bytes, and the firmware/source mapping remained unknown. E149 later recovers a local archive matching E107's digest; its public history is still unknown.

**Limitations:** This result applies only to the checked Git ref and two path-history URL forms. It does not show whether older objects or other public mirrors exist. It does not prove that E107's recorded digest is unavailable.

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed both exact Gitiles history URLs, the HTTP 401 responses, and the checked branch ref. It found the conclusion limited to those endpoints and confirmed the roadmap distinguishes E117's branch-tip archive from its pinned build archive. No edits were needed. No human validation was recorded.

## Reproduction

The ref query was:

```sh
git ls-remote https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 refs/heads/android12-release
```

It exited 0 and returned commit `3f17560d9bd078537f29294c2bcf80b591821a09` for `refs/heads/android12-release`.

The history requests were:

```sh
curl --http1.1 -sS -w '\nHTTP %{http_code}\n' 'https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+log/refs/heads/android12-release/clang-r416183b1/?format=JSON&n=20'
curl --http1.1 -sS -w '\nHTTP %{http_code}\n' 'https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/%2Blog/refs/heads/android12-release/clang-r416183b1/?format=JSON&n=20'
```

Each exited 0 with HTTP 401, a 56-byte response body, and zero stderr bytes. A prior `curl -fsSL` request exited 56 before a retry observed the same HTTP 401. The response body was not retained.

**Sources:** [AOSP Android 12 release-branch directory at the observed commit](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/3f17560d9bd078537f29294c2bcf80b591821a09/clang-r416183b1/), [E107](2026-12-03-kernel-build-result.md), and [E117](2026-12-04-g008-clean-rebuild.md).

**Next:** E149 later recovers E107's exact archive locally, while the checked public history still yields no earlier archive candidate. Keep the firmware mapping unknown and the candidate off the tablet.
