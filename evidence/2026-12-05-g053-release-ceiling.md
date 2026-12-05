# E185: Gate-first Android release ceiling table

**Evidence date:** 2026-12-05  
**Goal:** G053, compare the MLR-W09 vendor interface and retained kernel with Android 12 through Android 17 QPR2 source requirements.  
**Decision supported:** Set the release ceiling or leave it undetermined.  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), target FCM 4, VNDK 31, Linux 5.10.43.  
**Starting repository commit:** `aec7308981da057f2ea7ad15ebf5585434711dbe`.

## Decision

**Status: COMPLETE_SCOPED.**

**Observed:** Android 14 is the highest checked release whose system-matrix source contains FCM 4. Android 12 has a recorded kernel-inclusive `INCOMPATIBLE` result for the Android 12 app-testing image input. Android 13 and 14 source declares a T/5.10 profile with a 5.10.107 minimum when selected.

**Inference:** The actual MLR-W09 Android ceiling is **undetermined**. No complete product matrices, selected kernel-FCM result, or generated checker input is available to decide whether Android 13 or 14 meets the other ceiling criteria.

**Unknown:** The exact Android 13 or 14 generated MLR-W09 compatibility matrix and the selected kernel profile.

**Not tested:** Product build, Android 13–17 checker run, VTS, native boot, or runtime compatibility.

## Method and limits

This review extends E177 and reuses E123, E164, E165, E179, and E180. It does not repeat their builds, parsers, kernel-config captures, or Android 12 linker checks. On 2026-12-05, Git 2.54.0 queried public branch heads for `platform/manifest`, `platform/build`, `platform/system/libvintf`, `kernel/configs`, `platform/system/linkerconfig`, and `platform/prebuilts/vndk/v31`. The `platform/hardware/interfaces` heads were rechecked during the G053 source review and matched E177. The source pins for Android 13 and 14 VNDK snapshot requests, linker routes, and VNDK-SP names were checked at their release branches; Gitiles files were fetched as text, base64-decoded in memory, and hashed where recorded below. Curl 8.7.1 and Python 3.14.4 were used for the source and kernel-profile screens. The web search/open tool did not expose a version.

The Gitiles page view was not available through the web reader for the pinned source files. Gitiles `?format=TEXT` reads succeeded for the selected files. The Android GSI release page also returned an internal error on direct open; the initial search result showed Android 17 QPR1 as stable and QPR2 as Beta, and a follow-up search found QPR3 Beta. No GSI image or binary was accessed.

An initial branch query used the wrong `platform/kernel/configs` URL and returned `fatal: repository not found`. The query was corrected to `https://android.googlesource.com/kernel/configs`, which returned the branch heads listed below. No device or firmware input was accessed.

The branch-head queries were:

```sh
git ls-remote --heads https://android.googlesource.com/platform/manifest refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/platform/build refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/platform/system/libvintf refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/kernel/configs refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/platform/hardware/interfaces refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/platform/system/linkerconfig refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
git ls-remote --heads https://android.googlesource.com/platform/prebuilts/vndk/v31 refs/heads/android12-release refs/heads/android13-release refs/heads/android14-release refs/heads/android15-release refs/heads/android16-release refs/heads/android17-qpr2-release
```

The three selected kernel conditional files were fetched from their pinned Gitiles commits, decoded in memory, and hashed with these commands:

```sh
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/9c10571c33cbe2b7c2d07ccd7c95ffe60beac266/s/android-5.10/android-base-conditional.xml?format=TEXT' | base64 --decode | python3 -c 'import sys,hashlib; b=sys.stdin.buffer.read(); print("sha256", hashlib.sha256(b).hexdigest()); [print(line.decode("utf-8", "replace")) for line in b.splitlines() if b"kernel_config" in line or b"minlts" in line]'
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/d5ae8157dad45978607876c426640dd85a32f41e/t/android-5.10/android-base-conditional.xml?format=TEXT' | base64 --decode | python3 -c 'import sys,hashlib; b=sys.stdin.buffer.read(); print("sha256", hashlib.sha256(b).hexdigest()); [print(line.decode("utf-8", "replace")) for line in b.splitlines() if b"kernel_config" in line or b"minlts" in line]'
curl -fsSL 'https://android.googlesource.com/kernel/configs/+/9b952fc1e77d5409018e914470d91160e073e8b2/t/android-5.10/android-base-conditional.xml?format=TEXT' | base64 --decode | python3 -c 'import sys,hashlib; b=sys.stdin.buffer.read(); print("sha256", hashlib.sha256(b).hexdigest()); [print(line.decode("utf-8", "replace")) for line in b.splitlines() if b"kernel_config" in line or b"minlts" in line]'
```

The web search/open tool did not expose a version. Its eight initial source queries were:

```text
site:source.android.com/docs/setup/reference/build-numbers Android API level 31 33 34 35 36 37.2 build numbers
site:developer.android.com/topic/generic-system-image/releases Android 17 QPR2 Beta QPR1 stable GSI releases
site:source.android.com/releases Android 12 13 14 15 16 stable release official
site:android.googlesource.com/platform/manifest android14-release android13-release android12-release refs
site:source.android.com/docs/setup/about/licenses AOSP license Apache 2.0
site:source.android.com/docs/whatsnew/android-17-release ION unsupported vendor code
site:source.android.com/docs/core/architecture/vndk vndk deprecation Android 15 VNDK 31
site:source.android.com/docs/core/architecture/vintf/fcm target FCM supported Android releases
```

Two follow-up queries on 2026-12-05 revalidated the GSI channel labels and Android 17 QPR2 API level:

```text
site:developer.android.com/topic/generic-system-image/releases Android 17 QPR3 Beta QPR2 stable GSI December 2026
site:source.android.com/docs/setup/reference/build-numbers Android 17 QPR2 API 37.2
```

## Release table

| Release | API level | FCM 4 in system source | Kernel source relevant to Linux 5.10.43 | VNDK 31 and graphics route | ION and DMA-BUF | Result for this scope |
|---|---:|---|---|---|---|---|
| Android 12 | 31 | Present | FCM 6 declares S/5.10 with `minlts=5.10.43`. E163/E164's kernel-inclusive check on the separate `aosp_arm64-exp` app-testing input is `INCOMPATIBLE` because the captured kernel FCM is unspecified and required config values are absent. This is not a signed compliance-image or runtime result. | VNDK 31 is the observed vendor baseline. E165 maps the captured Android 12 linker rules for the stock GLES dependency names. Provider presence and runtime loading remain incomplete. | E122 records a `libion.so` dependency, which does not prove ION API use. Runtime allocator choice is unknown. | FCM source is present. Kernel-inclusive result is incompatible for the tested input. This does not establish device boot or failure. |
| Android 13 | 33 | Present | FCM 7 declares T/5.10 with `minlts=5.10.107`. The retained 5.10.43 kernel is below that source profile's minimum. The complete generated product matrix and kernel-FCM selection are unknown. | Source contains VNDK 31 declarations and linker routes. No device-product APEX, compiled provider set, or runtime resolution was checked. | ION API use and generated DMA-BUF heap behavior are unknown. | FCM source is present. Kernel result is conditional on generated matrix inputs. |
| Android 14 | 34 | Present | FCM 7 declares T/5.10 with `minlts=5.10.107`. The retained 5.10.43 kernel is below that source profile's minimum. The complete generated product matrix and kernel-FCM selection are unknown. | Source contains VNDK 31 declarations and linker routes. No device-product APEX, compiled provider set, or runtime resolution was checked. | ION API use and generated DMA-BUF heap behavior are unknown. | Highest FCM 4 source candidate. Kernel and provider requirements remain unresolved. |
| Android 15 | 35 | Absent | Android 15 source does not contain FCM 4 in the checked system-matrix set. A custom product or system_ext FCM 4 input would be the unsupported Stretch track. | VNDK is deprecated starting with Android 15. AOSP documents retained VNDK APEX support for existing vendor images, but this review did not establish the MLR-W09 provider output. | AOSP's Android 17 release notes say vendor code attempting ION use should fail. E122 does not establish whether the stock driver calls ION APIs. | No FCM 4 system source. Not a ceiling candidate under the supported track. |
| Android 16 | 36 | Absent | Android 16 source does not contain FCM 4 in the checked system-matrix set. The MLR-W09 generated matrix and kernel result are unknown. | VNDK 31 provider output and linker resolution remain unverified. | ION API use and generated DMA-BUF heap behavior are unknown. | No FCM 4 system source. Not a ceiling candidate under the supported track. |
| Android 17 QPR2 | 37.2 | Absent | E179 finds FCM 7's T/5.10 profile with `minlts=5.10.107` and config requirements. The 5.10.43 kernel and retained configs do not establish a pass. E184 shows that the generic product emits no product FCM 4 without device-specific input. | E182 finds a generic product dependency on `com.android.vndk.v31`; E174/E175 record source-level linker and provider candidates. No MLR-W09 product output or compiled provider ABI result exists. | Android 17 notes state ION is no longer supported across Android versions. E122 records only a link dependency. The retained defconfig has ION enabled and generic DMA-BUF heaps disabled, but the archive is not tied to firmware `.118`. | No FCM 4 system source. Formal VINTF, kernel, provider, and runtime results remain unavailable. |

The AOSP FCM lifecycle says a device whose target FCM is outside a framework release's supported set cannot upgrade to that release. E184 shows that product or system_ext can provide a custom exact-level matrix, but the goalset classifies that route as unsupported Stretch work. This review does not count it as a Ceiling-track solution.

## Source pins

These are the public branch-head commits queried on 2026-12-05. They pin only the repositories inspected for this table. They do not identify a complete synced AOSP tree or an MLR-W09 product build.

| Repository | Android 12 | Android 13 | Android 14 | Android 15 | Android 16 | Android 17 QPR2 |
|---|---|---|---|---|---|---|
| `platform/manifest` | `8e7a52179c1704bc445f83efde08a6025acbf358` | `2f7ebf89a4eb2b3e889ed850f5c38b896156b13e` | `211536308cde6af6e2bde3869c6508e72fd3c3b8` | `255c6e39821c035f3213874f9bd980ce1b7056ad` | `0a0240e222ce92dbf782219f3fc473137b3dd59c` | `ca5ae5d0d9caa5c93c6af2c1770b698ebe58b821` |
| `platform/build` | `53d8aa9e906bf1ac5e7ca942a8965cbc48550960` | `9de99946edf0941d56dcb8f3bf6ed948669a3a44` | `b35e3ff0c85a9ccdd6654abd842db2441ca58d99` | `a4bbca172bef7b3d94ce7db5e1d67831a81dfb9e` | `874fa586c48ae230ebfcff0df1b9c1b004fa8f7c` | `db2af4273fbe327f4d082f92e42193fbbedc3d1b` |
| `platform/system/libvintf` | `9a9b0fd271ed8f1da7c3612691c0d62ad6b3f1b4` | `96bcbaf82bde249b6f5ea1dc654abfebdca9b86b` | `1393fde74244b587e7eae3be1e5af89492920ecb` | `0748000fca71d7ecea7184883fed4c23997f91b6` | `2ef218d3586bbef90c2f0c14bbda901c7d60460a` | `4bb656a28cd971ec7577415d5b473624f9443075` |
| `kernel/configs` | `9c10571c33cbe2b7c2d07ccd7c95ffe60beac266` | `d5ae8157dad45978607876c426640dd85a32f41e` | `9b952fc1e77d5409018e914470d91160e073e8b2` | `f3ac1b9ecf5224b8d24371888e308fffae6207d7` | `e90ea709c3c2ec34bcfd7dca2ebec0bae287c91f` | `0fa04baabcdbb9583a8441936679932a81b325de` |
| `platform/hardware/interfaces` | `4a8246e3757732cb787327c3f8ad5cbacf910d1e` | `fa455d80b5bf143ad2715dcc4cae284af72fe779` | `40e9f1537e308ed49e3b561ce333e3f2bb64f31e` | `488942f82bd1bc9ad1cb65a02c71421dc3a6a3d6` | `5688f7eb1e117ed26e642a695de300b7683acb87` | `ad6c3f901a7d9bcd7129c59c6b2bd59348c8e356` |
| `platform/system/linkerconfig` | `be8e3b6297d805c2d569c129cfdeccb4705ae7a7` | `abd9cfa8137d8a524302c5df3f03d502c33ed068` | `b055c117ade9061451a347ecd3164c24fe1f85d7` | `19cc6e074ab96661d1f3188cf79421a3b5eccd86` | `e6e748db0343684959fc49356f07e1793f96db85` | `9568790a80c6e3ff4d395bd34db66f0f1dd11327` |
| `platform/prebuilts/vndk/v31` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340`¹ | `07c7f59a41f856e4307de777c30656a42ce338b8` | `d5a4b45e0d87ffa811018d87f7bd658b3301f3e8` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` |

E177 records the `hardware/interfaces` `Android.bp` hashes for all six releases and FCM 4 XML hashes for Android 12 through 14. Git 2.54.0 resolved or rechecked branch heads for each listed repository; all seven `git ls-remote` calls exited 0 and matched the table or the cited earlier pin. The selected Android 12 S/5.10 conditional file has SHA-256 `a6a4106e59d684062e78e7d94d6fad8ce87d812733dd9085d63e37585ff00e9a`. The selected Android 13 and Android 14 T/5.10 conditional files have the same SHA-256, `c8217c9fd86383f07c67af1386ca47247b816bc42cb4661c4c87c200d0121913`.

The Android 12 linker source uses the release-head commit above; E165's earlier Android 12 GSI linker model uses commit `f64a744a148895c0fbc824f717785e0d68d560b9`. The Android 12 `platform/prebuilts/vndk/v31` repository had no `android12-release` branch when checked; `¹` marks E123's repository `HEAD` pin from 2026-12-04. Its Android 12 VNDK 31 inventories are carried from E123.

The Android 13 and 14 route source files and list inputs were independently re-fetched. SHA-256 values are over decoded Gitiles text:

| Source file | Android 12 commit / SHA-256 | Android 13 commit / SHA-256 | Android 14 commit / SHA-256 |
|---|---|---|---|
| `platform/system/linkerconfig/contents/namespace/sphal.cc` | `be8e3b6297d805c2d569c129cfdeccb4705ae7a7` / `2c286bc0b58ae6978b5631839e998035a9f85728f5c913a8dccef87378a158e7` | `abd9cfa8137d8a524302c5df3f03d502c33ed068` / `a85632ee3106d7a13d28dc92a7d73eda417ca8f64e1f87cd54efa80a7d13e162` | `b055c117ade9061451a347ecd3164c24fe1f85d7` / `b01b1b688ff556d846b2923fc4356c3ea4ece374928595cc65deeca9dd1d265a` |
| `platform/system/linkerconfig/contents/namespace/vndk.cc` | `be8e3b6297d805c2d569c129cfdeccb4705ae7a7` / `e9129025612feed1718773ad324758372af7973560d84bdec45d9ef33fee6182` | `abd9cfa8137d8a524302c5df3f03d502c33ed068` / `cac42090d764551782c6a5390afb2a694ac8dc814c30d31106074e811b6c80fb` | `b055c117ade9061451a347ecd3164c24fe1f85d7` / `16491b56bf92d796140556cfd54dce20bcfee4ffa6d206175a7025e9c681f68f` |
| `platform/build/target/product/gsi_release.mk` | `53d8aa9e906bf1ac5e7ca942a8965cbc48550960` / `9f11e666959ac63ce6dcb2e7d4c62ea3ecb52a412b81c55f41a3894e7b55a02d` | `9de99946edf0941d56dcb8f3bf6ed948669a3a44` / `b9ccac9d6460250c01c14a3988c010e2cfe5a234d61deab2d74035b69e18d6de` | `b35e3ff0c85a9ccdd6654abd842db2441ca58d99` / `58dd8e7891d717c3148ff42c78dbaaab04f4bff6db8b3905dade4e1ab7e0d814` |
| `platform/prebuilts/vndk/v31/arm64/configs/vndksp.libraries.txt` | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` / `85f8267f90b67fa73561755f4cbb62d90e9fbe24b25c5bb8fb2bdbcf66fc8d1d` | `07c7f59a41f856e4307de777c30656a42ce338b8` / `85f8267f90b67fa73561755f4cbb62d90e9fbe24b25c5bb8fb2bdbcf66fc8d1d` | `d5a4b45e0d87ffa811018d87f7bd658b3301f3e8` / `85f8267f90b67fa73561755f4cbb62d90e9fbe24b25c5bb8fb2bdbcf66fc8d1d` |

The Android 12 `gsi_release.mk` asks for extra snapshots 28–30. VNDK 31 is the observed vendor baseline, and E123 pins the v31 prebuilt library inventory; the extra-snapshot list does not change that baseline. The Android 13 and 14 `gsi_release.mk` files request VNDK snapshot 31. Their `sphal.cc` files link VNDK-SP names through the `vndk` namespace; `vndk.cc` searches the matching versioned VNDK APEX path. All three pinned v31 library lists contain the seven stock GLES VNDK-SP names recorded in E123 and each list has 38 entries. These are source declarations and list membership, not product resolution or built provider outputs.

**External:** The official Android API table gives Android 12 API 31, Android 13 API 33, Android 14 API 34, Android 15 API 35, Android 16 API 36, and Android 17 QPR2 API 37.2. On 2026-12-05, the GSI release page lists Android 17 and QPR1 as stable, with QPR2 and QPR3 marked Beta; QPR3 is the latest listed beta. These are GSI channel labels. They do not establish source availability, a device target, or the release status of every Android product.

## Change since E184

E184 bounded the Android 17 QPR2 FCM 4 gate to the generic product path and left MLR-W09-specific matrices unknown. This record compares Android 12 through 17 QPR2 against the same FCM 4 boundary. Android 14 is the highest checked release with FCM 4 in the system source, but its kernel profile requires at least 5.10.107 when selected and the generated MLR-W09 matrix is unavailable. The device's actual ceiling therefore remains undetermined. The current GSI release page also lists QPR3 Beta; this channel update does not change the ceiling comparison, which stops at the goalset's Android 17 QPR2 scope.

## G047 to G052 status map

| Goal | Status for this cycle | Evidence and remaining input |
|---|---|---|
| G047 | COMPLETE_SCOPED, official release status | E166 and this record identify the checked releases. A stable Android 17 source-manifest pin remains unknown. |
| G048 | BLOCKED, source/build feasibility | E167/E172 identify source product paths. A complete device product build and generated artifacts are absent. `due to the host environment, unable to run a full Android 17 QPR2 product build.` |
| G049 | BLOCKED, formal QPR2 VINTF result | E177/E184 identify the source gate and custom matrix path. Complete permitted product matrices and attributable checker inputs are absent. |
| G050 | BLOCKED, formal kernel result | E179/E180 identify conditional source requirements. Generated product matrices and VTS output are absent. |
| G051 | COMPLETE_SCOPED, source-declared VNDK 31 route | E170/E174/E175/E182 identify generic source paths. Built provider outputs and runtime linker resolution remain unknown. |
| G052 | COMPLETE_SCOPED, source-only graphics paths | E171/E181/E183/E184 bound the source findings. A permitted product-built provider set and runtime result remain absent. |

## License and permitted use

AOSP says most of its source code uses Apache License 2.0, while individual files and projects may have other notices. Huawei archive marker inventories E008, E120, E152, and E156 do not establish complete file-level coverage. This review read public source and documentation for research. It copied no source file, vendor binary, firmware package, or image. Check each file's license and notices before reusing or redistributing it.

## Unknowns and exclusions

The full Android 12 through 17 system, system_ext, and product matrices for an MLR-W09 product are unknown. The kernel FCM selection and generated compatibility result for Android 13 and 14 are unknown. VNDK 31 provider binaries, stock graphics ABI compatibility, ION API use, DMA-BUF heap behavior, and runtime linker results are unknown. No AOSP product build, VTS, CTS, Android 13 through 17 checker run, boot, device query, GSI access, or installation was performed.

Android 18 remains on the Watch track and was not assessed as a ceiling candidate. G048 remains blocked on full product-build inputs. G049 through G052 remain open beyond their source-only scope.

**Goal status:** COMPLETE_SCOPED for the pinned Android 12 through 17 QPR2 source comparison. The actual ceiling is undetermined.  
**Evidence maturity:** Public source pins and official release documentation, combined with previously recorded sanitized MLR-W09 evidence. No new generated artifact or device evidence.  
**Contributors:** Delegated G053 source researcher (Codex agent, GPT-6 Luna) supplied source-review findings; parent Codex agent (GPT-6 Luna) completed and verified this record, including branch heads, API levels, ION guidance, the GSI release listing, and the source ceiling rule.  
**Independent review:** A separate Codex agent (GPT-6 Luna) reproduced the FCM 4 source boundary, kernel profile minima, API levels, ION limitation, and G054 core claims. After identifying missing Android 13–14 VNDK/linker pins, it re-fetched all 12 Android 12–14 selected files and matched their SHA-256 values; it confirmed the seven-name VNDK-SP list, the Android 13–14 snapshot 31 declarations, and corrected QPR3 channel wording. No unresolved disagreement remains. **Human validation:** Not recorded.

## Sources

- [Android FCM lifecycle](https://source.android.com/docs/core/architecture/vintf/fcm), accessed 2026-12-05.
- [Android platform versions, API levels, and CTS versions](https://source.android.com/docs/setup/reference/build-numbers), accessed 2026-12-05.
- [Generic System Image releases](https://developer.android.com/topic/generic-system-image/releases), accessed by search result on 2026-12-05; result lists Android 17 and QPR1 stable and QPR2 and QPR3 Beta. Direct page open returned an internal error.
- [Android 17 ION deprecation](https://source.android.com/docs/whatsnew/android-17-release), accessed 2026-12-05.
- [VNDK overview and deprecation](https://source.android.com/docs/core/architecture/vndk), accessed 2026-12-05.
- Android 12 release-pinned [`sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/be8e3b6297d805c2d569c129cfdeccb4705ae7a7/contents/namespace/sphal.cc), [`vndk.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/be8e3b6297d805c2d569c129cfdeccb4705ae7a7/contents/namespace/vndk.cc), and [`gsi_release.mk`](https://android.googlesource.com/platform/build/+/53d8aa9e906bf1ac5e7ca942a8965cbc48550960/target/product/gsi_release.mk); [Android 12 VNDK 31 prebuilt pin](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/1a059a5a203352d3e0c2fd3ccff5719cc37fc340/arm64/configs/vndksp.libraries.txt), from E123. Accessed 2026-12-05.
- Android 13 and 14 pinned [`sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/abd9cfa8137d8a524302c5df3f03d502c33ed068/contents/namespace/sphal.cc), [`vndk.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/abd9cfa8137d8a524302c5df3f03d502c33ed068/contents/namespace/vndk.cc), [`gsi_release.mk`](https://android.googlesource.com/platform/build/+/9de99946edf0941d56dcb8f3bf6ed948669a3a44/target/product/gsi_release.mk), and [VNDK 31 library list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/07c7f59a41f856e4307de777c30656a42ce338b8/arm64/configs/vndksp.libraries.txt), accessed 2026-12-05.
- Android 14 equivalents: [`sphal.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/b055c117ade9061451a347ecd3164c24fe1f85d7/contents/namespace/sphal.cc), [`vndk.cc`](https://android.googlesource.com/platform/system/linkerconfig/+/b055c117ade9061451a347ecd3164c24fe1f85d7/contents/namespace/vndk.cc), [`gsi_release.mk`](https://android.googlesource.com/platform/build/+/b35e3ff0c85a9ccdd6654abd842db2441ca58d99/target/product/gsi_release.mk), and [VNDK 31 library list](https://android.googlesource.com/platform/prebuilts/vndk/v31/+/d5a4b45e0d87ffa811018d87f7bd658b3301f3e8/arm64/configs/vndksp.libraries.txt), accessed 2026-12-05.
- [AOSP licensing FAQ](https://source.android.com/docs/setup/about/faqs), accessed 2026-12-05.
- E164, [hash-bound VINTF validation](2026-12-04-g017-reproducible-vintf-validation.md); E165, [stock GLES linker namespace model](2026-12-05-g022-linker-namespace-model.md); E166, [Android 17 QPR2 release target](2026-12-05-android17-release-target.md); E170, [VNDK 31 preservation](2026-12-05-g051-vndk31-preservation.md); E174, [QPR2 VNDK linker admission](2026-12-05-g051-qpr2-vndk31-linker-admission.md); E175, [QPR2 VNDK provider candidates](2026-12-05-g051-qpr2-vndk31-provider-candidates.md); E177, [FCM 4 source availability](2026-12-05-g049-cross-version-fcm4-source-survey.md); E179, [QPR2 kernel matrix and VTS path](2026-12-05-g050-qpr2-kernel-matrix-vts-path.md); E180, [QPR2 kernel interface inventory](2026-12-05-g050-android17-kernel-interface-inventory.md); E182, [QPR2 VNDK 31 system-image dependency](2026-12-05-g051-qpr2-vndk31-system-image-dependency.md); E184, [QPR2 product and system_ext FCM paths](2026-12-05-g049-qpr2-product-systemext-matrix-path.md).
