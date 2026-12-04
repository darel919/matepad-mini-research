# E164: Reproducible Android 12 VINTF validation

**Capture date:** 2026-12-04  
**Goal ID:** G017  
**Target:** Huawei MatePad Mini MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental `104.3.0.118C301`.

## Research question

Can a second researcher reproduce E100's metadata-only result from a private, hash-bound inventory, while distinguishing missing inputs, optional HALs, required-instance failures, version mismatches, and malformed XML?

## Inputs and provenance

The private bundle contains the official Android 12 `aosp_arm64-exp` system-image VINTF files, the guarded MLR-W09 vendor and ODM VINTF capture, the Android 12 CI `checkvintf` binary, and separate live and candidate kernel configs. It contains 25 XML files: 12 under `system`, one under `system_ext`, 11 under `vendor`, and one under `odm`. `product` was recorded as `not_present` after a guarded read found no product VINTF directory and no permission denial; the runner maps an empty directory for this known absence.

The private JSON manifest records each file's partition-relative path, byte count, SHA-256, capture status, source artifact, the checker and config hashes, the device property inputs, and the fallback-path results. Its SHA-256 is `a83ad8afcf9132aa858027c8496b72b3eb55f1132345c75643e966db593cb2ed`. The checker is Android 12 CI build 17038929 for `aosp_arm64-userdebug`, SHA-256 `5b82d6e538c42dbc02775bbe2e4ec91121536d55dc7c972c6f6a9c6b3b1d744a`. The binary's exact source revision remains unknown. The container image is pinned by ID `sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e`, platform `linux/amd64`.

The GSI input is tied to the E065/E096 official archive and `system.img` digest `0d0e5645410978185e5a22e57b476d518ecbd4551fbf0a4c8db5710653dd7a1f`. The device partition records are tied to E163's one-ready-device, four-property guard and its per-file capture manifest. The separate live config digest is `39551114e954208c8eb9743b30aa933073667b36258de6206f59d4492fa15125`; the candidate config digest is `c7a4aeb73f0883f713aea75ee8503b72b363328ec89a35b6976b1d5065c3c144`. The private manifest and all raw XML/config inputs remain outside Git.

## Composition and status handling

**External:** Android 12 GSI `VintfObject.cpp` at commit `2e4ae1d2b76dc696733d57b556e616d658682145` composes the device manifest from vendor and ODM bases/fragments, with legacy fallback paths; the framework manifest uses system, product, and system_ext bases/fragments. A nonempty `ro.boot.product.vendor.sku` selects a vendor SKU manifest. For ODM, `ro.boot.product.hardware.sku` selects a SKU manifest before the base manifest and legacy locations. The source is pinned in [`VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/VintfObject.cpp) and [`check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp), accessed 2026-12-04.

**Observed:** The guarded properties were first API level `31`, hardware SKU `MLR-W09`, and an empty vendor SKU. The base vendor manifest was selected. The SKU-specific ODM manifest `/odm/etc/vintf/manifest_MLR-W09.xml` was absent, so the base `/odm/etc/vintf/manifest.xml` was selected. The checked legacy vendor paths (`/vendor/manifest.xml`, `/vendor/compatibility_matrix.xml`) and ODM paths (`/odm/etc/manifest_MLR-W09.xml`, `/odm/etc/manifest.xml`) were `not_present`. The device's `/product/etc/vintf/manifest.xml` was also `not_present`. No checked path returned `permission_denied`; no permission-denied result was converted to absence.

The standalone checker's earlier `--dump-file-list` inventory is recorded in E099. It includes system, system_ext, product, vendor and ODM VINTF directories plus legacy paths. The pinned Android 12 source composition and the captured SKU properties explain which current and fallback paths apply to this input set. No SKU-specific vendor file was selected because the vendor SKU value was empty.

## Runner and optionality correction

[`scripts/vintf_validation/runner.py`](../scripts/vintf_validation/runner.py) verifies the private manifest, every listed input hash and byte count, exact partition file inventories, the checker, both config files, and the container image ID before invoking the checker. It rejects symlinks and traversal paths. It runs with network disabled, a read-only root, read-only bundle mount, dropped capabilities, no-new-privileges, an unprivileged UID, and a temporary filesystem only. Its JSON output contains result, exit code, verified XML count and stable stdout digest; timestamped checker stderr is not used as a reproducibility digest.

The guarded shared parser now reads HAL `optional` from the `<hal>` attribute and includes it in the normalized comparator tuple. It defaults to `false` when absent and preserves the source value without case normalization. This corrects E005's earlier overcount of mandatory declarations. Focused tests passed: collector parser 9/9, tuple comparator 11/11, and runner/fixture unit tests 8/8.

## Results

The private bundle validator accepted all 25 XML files. The runner reproduced E100 and E163:

| Invocation | Checker result | Exit |
|---|---|---:|
| Metadata-only | `COMPATIBLE` | 0 |
| Live kernel config | `INCOMPATIBLE` | 65 |
| Candidate kernel config | `INCOMPATIBLE` | 65 |

The live and candidate kernel results remain the E163 kernel-FCM failure; this runner does not promote the candidate config into an installed-firmware result. The checker stdout digest was stable between independent runs. Timestamped stderr differed, so stderr hashes are intentionally not treated as stable evidence.

Four synthetic cases ran against the same CI checker binary and container profile:

| Fixture | Result | Exit |
|---|---|---:|
| Optional framework HAL absent from device manifest | `COMPATIBLE` | 0 |
| Required AIDL instance missing | `INCOMPATIBLE` | 65 |
| Required AIDL version mismatch | `INCOMPATIBLE` | 65 |
| Malformed device manifest | Checker parse error | 70 |

The fixture documents include a valid framework/device compatibility baseline and matching sepolicy version so each case isolates the intended VINTF condition. The malformed case now requires the specific checker-error result and exit 70; a container-launch failure does not satisfy it.

**Independent reproduction:** A second GPT-6-luna agent independently validated the private manifest and reran the three real-input cases and four fixtures. It matched the 25-file count, checker/image/config digests, all result codes and the stable stdout summaries. It made no repository edits. No human validation was recorded.

## E121 digest binding

A fresh exact-target guarded read of `/system/etc/vintf/manifest.xml` returned 3,004 bytes and SHA-256 `7649f44f4d86cf8362ffec88f3e143f0b6c5827ff8641e6db91fbc97ce5016aa`, equal to E121's retained private candidate. E121 now binds that content to the fresh read. E094 itself still lacks a raw XML digest, so its historical record was not retroactively changed.

## Reproduction

With the private manifest available, run these from the repository root:

```sh
python3 scripts/vintf_validation/runner.py validate <private-manifest.json>
python3 scripts/vintf_validation/runner.py run <private-manifest.json> --case metadata
python3 scripts/vintf_validation/runner.py run <private-manifest.json> --case live
python3 scripts/vintf_validation/runner.py run <private-manifest.json> --case candidate
python3 scripts/vintf_validation/fixtures.py <private-manifest.json>
```

**Operational note:** A later redundant fixture rerun first hit host storage limits while copying the checker. The harness was changed to reuse one hard link to the verified private checker; three fixtures then passed, but Docker stopped responding before the malformed case reran. Docker Desktop reported that it was already running, and a subsequent engine query did not return. This does not replace the earlier successful full fixture run or the independent full reproduction above. No data or Docker volumes were removed.

## Limits and goal status

The checker artifact's exact source revision remains unknown. The Android 12 GSI source pin identifies composition and option semantics but does not prove that the standalone CI binary was built from that exact commit. The `COMPATIBLE` result covers VINTF metadata for the assembled app-testing system/system_ext inputs, captured vendor/ODM inputs, empty product input, and the supplied properties. The kernel-inclusive result is separate. The assessment does not test VTS/CTS, AVB, boot, service startup, hardware operation, or runtime compatibility.

**Primary researcher:** Codex GPT-6-luna. **Independent researcher:** second GPT-6-luna agent. **Human validation:** not recorded.  
**G017 status:** Complete for the reproducible, hash-bound offline VINTF assessment and four checker fixtures; exact CI source identity and runtime behavior remain unknown.

**Sources:** [E005](../evidence/2026-12-02-mlr-w09-4.3.0.118/E005-vintf-matrix.md), [E065](2026-12-03-android12-aosp-arm64-release-archive.md), [E094](../evidence/2026-12-03-mlr-w09-4.3.0.118/E094-readonly-collector-capture.md), [E099](2026-12-03-android12-checkvintf-ci-artifact.md), [E100](2026-12-03-android12-checkvintf-offline-result.md), [E114](2026-12-03-vintf-inventory-comparator.md), [E121](2026-12-04-vintf-system-manifest-tuple-comparison.md), [E163](2026-12-04-g016-kernel-inclusive-vintf.md), and pinned Android 12 GSI [`VintfObject.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/VintfObject.cpp), [`check_vintf.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp) and [`HostFileSystem.cpp`](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/HostFileSystem.cpp), accessed 2026-12-04.
