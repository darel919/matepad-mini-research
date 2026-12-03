# E100: Android 12 app-testing image VINTF compatibility

**Capture date:** 2026-12-03

**Goal:** G004, formal Android 12 VINTF analysis.

**Research question:** Does the available official Android 12 app-testing system image pass the formal VINTF compatibility check against the MLR-W09 vendor and ODM metadata?

**Scope:** Retrieve and inspect the public Android 12 CI checker, capture the accessible device VINTF XML files using guarded read-only ADB, combine the official Android 12 app-testing system image with the device vendor and ODM VINTF inputs, and run offline checkvintf in a constrained Linux/amd64 container. No tablet state was changed.

**Device and build:** MLR-W09 / HWMLR, HarmonyOS 4.3.0.118(C301E3R1P2), incremental 104.3.0.118C301.

**Tools:** Codex GPT-6-luna (max); second GPT-6-luna (max) independently confirmed the public artifact routes only. curl 8.7.1, Python 3.14.4, ADB 1.0.41, debugfs 1.47.4, Docker 29.10.1 client/server on macOS 27.2.1 arm64. Container image: debian:bookworm-slim, linux/amd64, image ID sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e. No human review was recorded.

## Inputs and provenance

**External:** The standalone checker route is the public Android CI artifact for aosp_arm64-userdebug build 17038929. E099 records its retrieval route, SHA-256, ELF type and static dependencies. AOSP's Android 12 release page publishes an aosp_arm64-exp app-testing archive; E065 records the published archive checksum and E096 records the extracted system.img checksum. This is not the signed gsi_arm64-user compliance image.

**Observed:** A guarded ADB capture matched the model, device, firmware and incremental build before reading files. It read 25 VINTF XML files across system, system_ext, vendor and ODM; all 25 parsed as XML, totaling 516,263 bytes. The private capture remains outside Git. The staged check used 13 XML files from the official image's system and system_ext partitions plus 12 device XML files from vendor and ODM.

**Observed:** The guarded query for /product/etc/vintf returned “No such file or directory”; no product VINTF XML was present in the device capture. The aosp_arm64-exp ZIP contains system.img and vbmeta.img only. For the offline run, /product was mapped to an empty read-only directory so the checker could treat that optional partition path as absent.

**Observed:** Device properties supplied to the checker were ro.product.first_api_level=31 and ro.boot.product.hardware.sku=MLR-W09. The guarded read of ro.boot.product.vendor.sku returned an empty value; the checker defaulted it to empty. Device serial and raw XML were not recorded in this report.

## Formal VINTF result

The staged framework manifest comprises system/etc/vintf/manifest.xml, its manifest fragments, and system_ext/etc/vintf/manifest.xml from the official app-testing image. The device side comprises the captured vendor and ODM manifests and fragments, including the device compatibility matrix. The AOSP system image contributes framework compatibility matrices 3, 4, 5 and 6 plus compatibility_matrix.device.xml.

| Device matrix entry | Optional | App image framework manifest | Result |
|---|---|---|---|
| android.frameworks.displayservice / IDisplayService/default 1.0 | No | 1.0 | Mandatory entry satisfied |
| android.frameworks.gpucommon / IGpuCommon/gpucommon 1.0 | Yes | Absent | Optional entry absent |
| android.frameworks.schedulerservice / ISchedulingPolicyService/default 1.0 | No | 1.0 | Mandatory entry satisfied |
| android.frameworks.sensorservice / ISensorManager/default 1.0 | No | 1.0 | Mandatory entry satisfied |
| android.hardware.configstore / ISurfaceFlingerConfigs/default 1.0 | Yes | Absent | Optional framework entry absent |
| android.hidl.allocator / IAllocator/ashmem 1.0 | No | 1.0 in a system manifest fragment | Mandatory entry satisfied |
| android.hidl.manager / IServiceManager/default 1.0 | No | 1.2 | Mandatory entry satisfied; see E063 |
| android.hidl.memory / IMapper/ashmem 1.0 | No | 1.0 | Mandatory entry satisfied |
| android.hidl.token / ITokenManager/default 1.0 | No | 1.0 | Mandatory entry satisfied |
| android.system.wifi.keystore / IKeystore/default 1.0 | No | 1.0 | Mandatory entry satisfied |
| vendor.huawei.hardware.ai / IAiEngineService/default 1.0 | Yes | Absent | Optional framework entry absent |

**Observed:** In the captured vendor manifest, ConfigStore is declared as android.hardware.configstore@1.2::ISurfaceFlingerConfigs/default. The system image's framework compatibility matrix contains ConfigStore requirements. The complete checker passed this framework-matrix/device-manifest comparison.

**Observed:** The captured vendor manifest declares vendor.huawei.hardware.ai@1.3::IAiEngineService/hiaiserver. This vendor service is distinct from the optional IAiEngineService/default entry in the device matrix. The checker logs the custom vendor AI HAL among HALs not declared in framework compatibility matrices through level 4; this is informational and the compatibility check passes.

**Observed:** The isolated invocation returned exit status 0 and printed COMPATIBLE. Its sanitized output also records that ro.boot.product.vendor.sku defaulted to an empty string and that the hardware SKU was MLR-W09.

**Conclusion:** The Android 12 aosp_arm64-exp app-testing system image passes Android 12 checkvintf against the captured MLR-W09 vendor and ODM VINTF metadata. Eight mandatory device-matrix entries are satisfied. Three device-matrix entries are optional and absent from the app image framework manifest. The earlier E005/E096 statement that all 11 entries were required was caused by parsing the optional XML attribute as a child element; E005 and E096 have been corrected.

## Missing optional interface assessment

| Optional device-matrix tuple absent from app image | Available dependency evidence | Assessment |
|---|---|---|
| `android.frameworks.gpucommon` / `IGpuCommon/gpucommon` 1.0 | E056 found no literal `IGpuCommon` source match in 11 pinned Android 12 repositories; the inspected native `GpuService` is a different Binder service. | No dependency is established by the screened source. Generated/prebuilt declarations and runtime dependency remain unknown. |
| `android.hardware.configstore` / `ISurfaceFlingerConfigs/default` 1.0 | The vendor manifest declares ConfigStore 1.2 for this instance. E056's inspected Android 12 default implementation is vendor-side and its module definition supplies no framework VINTF fragment. | The optional framework tuple is absent. The compatibility check passes; runtime dependency and service behavior were not tested. |
| `vendor.huawei.hardware.ai` / `IAiEngineService/default` 1.0 | The vendor manifest declares `IAiEngineService/hiaiserver` 1.3, a different instance. E015/E056 found no literal source declaration for the optional `default` tuple in the searched Huawei source text. | The optional `default` tuple is absent. The distinct vendor service does not establish a dependency on this framework tuple; runtime dependency remains unknown. |

These are declaration and bounded source-search findings, not a classification of feature criticality. The three tuples are optional in the captured device matrix, so their absence does not fail this VINTF check. No boot, service-startup or feature-use experiment was performed.

**Limitations:** The app-testing image is not the signed gsi_arm64-user compliance artifact. The checkvintf binary's exact source revision is unknown. No kernel argument was provided, so kernel configuration compatibility was skipped. This result checks VINTF metadata only; it does not establish GSI boot, VTS/CTS compliance, service startup, hardware operation, or ROM functionality. The public CI status snapshot checked in E058 does not list gsi_arm64-user, and its final assembled manifest remains unavailable through the checked routes.

## Reproduction

The public artifact metadata and standalone checker details are in E099. The system image archive URL and published checksum are in E065. The direct CI artifact GET returned an Artifact Viewer HTML page. Its short-lived signed GCS URL was parsed in memory and passed to curl through configuration on stdin; it was not retained. The tool and all staged inputs were stored outside the repository.

The 25 device XML reads used guarded read-only ADB after verifying exactly one ready target and checking model, device, firmware and incremental build. The additional read-only queries were:

~~~sh
adb -s <guarded-target> shell getprop ro.boot.product.vendor.sku
adb -s <guarded-target> exec-out find /product/etc/vintf -type f -name '*.xml' -print
~~~

The first returned an empty value. The second printed a missing-path diagnostic and no XML file paths. The serial placeholder was not stored.

The checker was run only inside a container with no network, a read-only root filesystem, read-only mounts for the executable and inputs, dropped Linux capabilities, no-new-privileges, an unprivileged UID, and a private temporary filesystem. The following invocation uses placeholders for private files:

~~~sh
docker run --rm --platform linux/amd64 \
  --network none --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --user 65534:65534 \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --mount type=bind,src="$CHECKVINTF",dst=/checkvintf,readonly \
  --mount type=bind,src="$CANDIDATE_ROOT",dst=/case,readonly \
  --mount type=bind,src="$EMPTY_PRODUCT",dst=/empty-product,readonly \
  debian:bookworm-slim /checkvintf --check-compat \
  --dirmap /system:/case/system \
  --dirmap /system_ext:/case/system_ext \
  --dirmap /vendor:/case/vendor \
  --dirmap /odm:/case/odm \
  --dirmap /product:/empty-product \
  --property ro.product.first_api_level=31 \
  --property ro.boot.product.hardware.sku=MLR-W09
~~~

**Sanitized output:** exit status 0; the log ended with “COMPATIBLE”. The captured full log is private and was not added to Git.

**Invocation note:** This checker build parsed its dirmap before adding the rootdir option, so --rootdir returned usage with exit 64. A root-prefix mapping also failed to resolve absolute paths. Pinned Android 12 check_vintf.cpp and HostFileSystem.cpp explain the order and path-prefix behavior; explicit mappings for each partition succeeded.

## Sources

- [Android 12 GSI CI status JSON](https://ci.android.com/builds/branches/aosp-android12-gsi/status.json), accessed 2026-12-03.
- [Standalone Android CI checkvintf artifact](https://ci.android.com/builds/submitted/17038929/aosp_arm64-userdebug/latest/checkvintf), accessed 2026-12-03.
- [Android 12 GSI check_vintf.cpp](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/check_vintf.cpp), [HostFileSystem.cpp](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/HostFileSystem.cpp), [HalManifest.cpp](https://android.googlesource.com/platform/system/libvintf/+/2e4ae1d2b76dc696733d57b556e616d658682145/HalManifest.cpp), accessed 2026-12-03.
- [Android 12 GSI release page](https://developer.android.com/topic/generic-system-image/releases), accessed 2026-12-03. Archive and image checksums are in E065 and E096.

**Privacy:** No serial, raw XML, signed artifact URL, private path, user data or checker log is included. No device state change, Huawei contact, VTS/CTS run or GSI boot test occurred.
