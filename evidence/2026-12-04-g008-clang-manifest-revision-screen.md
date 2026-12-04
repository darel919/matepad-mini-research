# E136: G008 Clang manifest revision screen

**Capture date:** 2026-12-04

**Goal:** G008, determine whether the prebuilt-repository revision in E117's pinned Clang manifest identifies E107's original compiler archive.

**Research question:** Does the immutable AOSP prebuilt revision named by `manifest_7485623.xml` contain a matching `clang-r416183b1` tree or other metadata that verifies E107's recorded archive digest?

**Scope:** Read-only Gitiles manifest and tree metadata, plus two public `git ls-remote` ref queries. No compiler archive or binary was downloaded or executed. No device query or Huawei contact occurred.

**Method:** Retrieved E117's pinned `manifest_7485623.xml` in Gitiles `TEXT` format and parsed the `platform/prebuilts/clang/host/linux-x86` and `toolchain/llvm-project` revisions. Queried the named prebuilt revision's public branch ref and root/tree JSON, then compared its `clang-r416183` tree metadata with E117's pinned `clang-r416183b1` tree. Retrieved the `manifest_7211189.xml` listed under the named revision and parsed the same project revisions. Also queried advertised branch and tag refs containing `416183`. Bodies were parsed in memory; no archive was saved.

**Tools:** Git 2.54.0; curl 8.7.1; Python 3.14.4 standard library; macOS 27.2.1.

## Findings

**Observed:** The E117-pinned `manifest_7485623.xml` identifies prebuilt-repository commit `17820b0a70527ef1cd46fe7fb12451b3816a0246` and LLVM-project commit `c935d99d7cf2016289302412d708641d52d2f7ee`. `git ls-remote` returned the same `17820b0a70527ef1cd46fe7fb12451b3816a0246` for the official `refs/heads/llvm-r416183` ref.

At that commit, the public repository root lists `clang-r416183` and not `clang-r416183b1`. The direct JSON request for `clang-r416183b1/` returned HTTP 404. The `clang-r416183/` subtree has Git tree ID `cebd4ce4ee2334c11072506e9211a3f4a62ed624` and contains `manifest_7211189.xml`. E117's separate `clang-r416183b1/` subtree at commit `42276f8be3ab82a9a71957ca4943872498bdcdee` has tree ID `17266c320961f151d880715c07ef963aa2e0b572` and contains `manifest_7485623.xml`.

`manifest_7211189.xml` pins the same LLVM-project commit `c935d99d7cf2016289302412d708641d52d2f7ee`, but names prebuilt-repository revision `5f96a59f8ef81c0b885b998e186b770b99688ba7`. Thus the LLVM source commit occurs in manifests for different named compiler builds and prebuilt revisions.

The advertised head/tag query returned one matching ref, `refs/heads/llvm-r416183`; it did not return an `r416183b1`-named branch or tag.

The first Python `urllib` requests returned `URLError` without captured underlying details. A Gitiles manifest request without `?format=TEXT` returned HTTP 200 with a 49,716-byte page representation; treating it as XML failed with a mismatched-tag `ParseError`. Retrying with `?format=TEXT` returned base64-encoded XML that parsed successfully. The final curl metadata requests exited 0 with zero stderr bytes; the Gitiles tree JSON requests returned HTTP 200 except for the `clang-r416183b1/` path at commit `17820b0a70527ef1cd46fe7fb12451b3816a0246`, which returned HTTP 404.

**Inference:** The E117 manifest identifies an official source-control revision association, but that association does not verify archive-byte identity. The differing subtree IDs and build-manifest labels do not identify E107's original archive.

**Unknown:** Whether any public AOSP archive has SHA-256 `55dde796530c54aa94206f3f0e27b98446d685b1cade87da481e12aa49f2d067`; the firmware `.118` source mapping and Huawei packaging input also remain unknown.

**Not tested:** Archive retrieval, binary inspection or execution, firmware installation, kernel packaging, or any device operation.

**Reproduction:** The key read-only ref query was:

```sh
git ls-remote https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 refs/heads/llvm-r416183
git ls-remote --heads --tags https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 '*416183*'
```

The metadata URLs were:

- E117-pinned [manifest](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/42276f8be3ab82a9a71957ca4943872498bdcdee/clang-r416183b1/manifest_7485623.xml?format=TEXT) and [tree JSON](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/42276f8be3ab82a9a71957ca4943872498bdcdee/clang-r416183b1/?format=JSON).
- Named prebuilt revision [root JSON](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/17820b0a70527ef1cd46fe7fb12451b3816a0246/?format=JSON), [`clang-r416183` tree JSON](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/17820b0a70527ef1cd46fe7fb12451b3816a0246/clang-r416183/?format=JSON), and [`manifest_7211189.xml`](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/17820b0a70527ef1cd46fe7fb12451b3816a0246/clang-r416183/manifest_7211189.xml?format=TEXT).

The XML was decoded and parsed in memory; Gitiles JSON was parsed in memory. Sanitized output is the revision and tree-ID summary above. No response body, archive, private path, or device data was retained.

**Sources:** [E107](2026-12-03-kernel-build-result.md), [E117](2026-12-04-g008-clean-rebuild.md), and [E135](2026-12-04-g008-aosp-clang-history-access-screen.md).

**Status:** At this capture, the public manifest revision did not verify E107's original compiler archive hash. E149 later recovers a local archive with the exact E107 digest and confirms the extracted-tree match. The manifest remains useful AOSP provenance but does not close G008's firmware and packaging gaps.

**Independent review:** A separate GPT-6-luna (max) reviewer independently fetched both manifests and the Gitiles JSON, confirmed the revision and tree-ID comparisons, and found no privacy issue or overclaim. It noted the journal entry was missing at review time and that the scope said one ref query although two were documented. Entry 136 was appended and the scope now says two queries. No human validation has been recorded.

**Next:** E149 resolves the local archive identity and compiler-tree equivalence. Keep the exact firmware mapping and packaging input unknown; continue only with a verifiable exact-model source-to-firmware record, and keep the candidate off the tablet.
