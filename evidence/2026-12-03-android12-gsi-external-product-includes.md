# E060: Android 12 GSI external product includes

**Capture date:** 2026-12-03

**Research question:** What are the eleven product-inheritance paths outside E057's three mapped source trees, and do the public inputs contain any of E005's missing framework HAL providers?

**Scope:** Reconstructed `inherit-product-if-exists` calls reachable from E057's pinned `gsi_arm64` product closure. Inspected the eight public font/hyphenation makefiles, project entries and `<include>` elements in the pinned Android 12 GSI default manifest. No build, artifact download, VINTF assembly, compatibility check or device query was run.

**Tools:** `git ls-remote`, curl 8.7.1, Python 3.14.4 standard-library XML parser, Gitiles `?format=TEXT`, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The eleven `inherit-product-if-exists` paths counted by E057 appear in pinned [`generic_system.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/generic_system.mk#22), [`handheld_system.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/handheld_system.mk#23) and [`media_system.mk`](https://android.googlesource.com/platform/build/+/2de240b4f5a795f8f9de14888826c5044d2b9e46/target/product/media_system.mk#80). They resolve to eight public external packages and three paths outside the pinned default.xml project entries:

| Group | Include paths |
|---|---|
| Google fonts | [`carrois-gothic-sc/fonts.mk`](https://android.googlesource.com/platform/external/google-fonts/carrois-gothic-sc/+/515e9d647b8e25bb06695d1e6be2e4487a15e501/fonts.mk); [`coming-soon/fonts.mk`](https://android.googlesource.com/platform/external/google-fonts/coming-soon/+/239eaeab9670e35e2e456e0dd67e5ff2b6e5f2d1/fonts.mk); [`cutive-mono/fonts.mk`](https://android.googlesource.com/platform/external/google-fonts/cutive-mono/+/1540c5a76b99d584aae400f5dcb21c3ffc5ce2d5/fonts.mk); [`dancing-script/fonts.mk`](https://android.googlesource.com/platform/external/google-fonts/dancing-script/+/e0815e71354fb431bb6e87dbe130266b11256fed/fonts.mk); [`source-sans-pro/fonts.mk`](https://android.googlesource.com/platform/external/google-fonts/source-sans-pro/+/3da1970c8acf22d62c7324a5bbf3f7014a6ec70f/fonts.mk) |
| Other text resources | [`noto-fonts/fonts.mk`](https://android.googlesource.com/platform/external/noto-fonts/+/8521a22dbfd8386754192eaf864c5f2aa7a1f6b5/fonts.mk); [`roboto-fonts/fonts.mk`](https://android.googlesource.com/platform/external/roboto-fonts/+/34b010015d4ff01a9f186a7bd6e743a23f41c40b/fonts.mk); [`hyphenation-patterns/patterns.mk`](https://android.googlesource.com/platform/external/hyphenation-patterns/+/0593feb876fda774c61854e2873b298739e63db0/patterns.mk) |
| Not in default.xml project entries | `frameworks/webview/chromium/chromium.mk`; `vendor/google/products/cfi-vendor.mk`; `vendor/google/security/adb/vendor_key.mk` |

**Observed:** The pinned [`platform/manifest` default.xml](https://android.googlesource.com/platform/manifest/+/b46e24512815440342d42807dfdae8ab8e9b57b6/default.xml) lists all eight font/hyphenation project paths on the `android12-gsi` branch. The inspected files contain package-list entries for font and hyphenation resources. Searches of their text found no `VINTF` marker or E005 tuple token.

**Observed:** The pinned `default.xml` was fetched from Gitiles as base64 text, decoded and parsed in memory. The XML parser found zero `<include>` elements. Thus the three unlisted paths are not supplied by a manifest fragment imported through this root file.

**Observed:** The pinned default.xml project entries have no path at `frameworks/webview` or `vendor/google`; they list `external/chromium-webview` instead. A read-only `git ls-remote` query for `platform/vendor/google` returned repository-not-found. These three optional paths therefore remain outside the public manifest evidence. No alternate access path was used.

**Inference:** The eight accessible optional inputs inspected here do not supply a searched E005 HAL tuple through their product makefiles. The three paths absent from the default manifest cannot be assessed for a separate local overlay. This narrows E057's unscanned input set, but does not establish the complete build input set or final framework manifest.

**Unknown:** Whether a separate vendor or local manifest supplies the `frameworks/webview` or `vendor/google` paths; whether those additions change the selected GSI package or manifest inputs; the final VINTF result.

**Not tested:** Full `repo sync`, product build, local-manifest overlays, image/artifact retrieval, manifest assembly, `checkvintf`, VTS/CTS or device changes.

## Reproduction

The Android 12 GSI default manifest was pinned on 2026-12-03 with `git ls-remote` at commit `b46e24512815440342d42807dfdae8ab8e9b57b6`. Its source was fetched with `curl -fsSL 'https://android.googlesource.com/platform/manifest/+/b46e24512815440342d42807dfdae8ab8e9b57b6/default.xml?format=TEXT'`; the request returned HTTP 200 and exit status 0. The base64 response decoded successfully, and Python's standard XML parser found zero `<include>` elements. The source was inspected in memory and not saved. The eight external project branch heads were pinned the same day:

| Project path | Commit |
|---|---|
| `external/google-fonts/carrois-gothic-sc` | `515e9d647b8e25bb06695d1e6be2e4487a15e501` |
| `external/google-fonts/coming-soon` | `239eaeab9670e35e2e456e0dd67e5ff2b6e5f2d1` |
| `external/google-fonts/cutive-mono` | `1540c5a76b99d584aae400f5dcb21c3ffc5ce2d5` |
| `external/google-fonts/dancing-script` | `e0815e71354fb431bb6e87dbe130266b11256fed` |
| `external/google-fonts/source-sans-pro` | `3da1970c8acf22d62c7324a5bbf3f7014a6ec70f` |
| `external/hyphenation-patterns` | `0593feb876fda774c61854e2873b298739e63db0` |
| `external/noto-fonts` | `8521a22dbfd8386754192eaf864c5f2aa7a1f6b5` |
| `external/roboto-fonts` | `34b010015d4ff01a9f186a7bd6e743a23f41c40b` |

Gitiles `?format=TEXT` retrieval returned HTTP 200 for each of the eight included makefiles. All were decoded and searched in memory; no copies were saved. A separate repeat of the mapped closure received HTTP 429 while fetching `platform/build/target/product/cfi-common.mk`; that response contributes no source finding. E057 records the earlier mapped closure fetch of 24 makefiles with zero retrieval or decode errors.

**Search follow-up (2026-12-03):** AOSP-domain index searches for `frameworks/webview/chromium/chromium.mk` surfaced product makefiles that call the optional include, but no direct source for that file. The exact queries were `site:android.googlesource.com/platform/frameworks/webview/ "chromium.mk" "android12"`, `site:android.googlesource.com/platform/frameworks/webview/ "chromium/chromium.mk"` and `site:android.googlesource.com/platform/external/chromium-webview/ "chromium.mk"`. Search-index coverage is unknown; this contributes no conclusion about a local/vendor overlay.

**Repository-ref follow-up (2026-12-03):** `git ls-remote https://android.googlesource.com/platform/frameworks/webview 'refs/heads/android12*'` exited 0 with no matching branch refs. This is branch-ref metadata only; it does not establish whether the include exists at another commit, in a separate local manifest or in a vendor overlay.

**Next:** Keep the final framework manifest unknown until a complete assembled manifest or a source-built product is available.
