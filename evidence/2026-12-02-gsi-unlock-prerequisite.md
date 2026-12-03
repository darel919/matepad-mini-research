# E010: GSI unlock prerequisite and manufacturer guidance

**Capture date:** 2026-12-02

**Research question:** Does current official guidance establish a usable, authorized GSI boot path for the MLR-W09?

**Scope:** Read existing E001 security metadata and read public manufacturer/AOSP documentation. No device query or state change was performed for this entry.

**Collector:** Codex agent (GPT-6-luna). No separate human review was recorded.

## Observed evidence

E001 records the stock tablet's AVB state as green and locked, with verity enforcing. This is a current-state observation, not proof that a supported unlock path exists.

Huawei's [Italy support page](https://consumer.huawei.com/it/support/content/it-it15886300/) is titled “HUAWEI non fornisce metodi di sblocco del Bootloader” (“Huawei does not provide bootloader unlocking methods”). Its text also advises against methods not authorized by Huawei. This is a general, Italy-localized support statement, not MLR-W09-specific guidance. The page was retrieved on 2026-12-02 with `curl`; it was not reproduced through the web page reader.

The [AOSP GSI guidance](https://source.android.com/docs/core/tests/vts/gsi) says a device must be Treble-compatible, have a method for unlocking, and be in an unlocked state to flash a GSI. Its generic process includes erasing the current system partition and wiping user data. AOSP says there is no single flashing procedure that applies to all device designs and directs users to the manufacturer for device-specific instructions. Page last updated 2026-07-13; accessed 2026-12-02.

E001 records Android 12 / SDK 31, `arm64-v8a`, Treble enabled and VNDK 31. E005 records VINTF 4.0 requirements, and E006 reports that the running kernel lists ext4, F2FS and EROFS. The AOSP page says current GSIs use ext4 and its Android 12 compliance-test table selects `gsi_$arch`; with the observed arm64 architecture, this maps to an Android 12 `gsi_arm64` test profile.

E005 lists eight mandatory and three optional HIDL entries. The optional `vendor.huawei.hardware.ai` 1.0 `IAiEngineService/default` entry is distinct from the vendor manifest's `IAiEngineService/hiaiserver` declaration. E100 records that the available app-testing image passes the formal offline VINTF check; this does not establish compatibility of the signed compliance GSI or runtime service behavior.

## Assessment

**Inference:** The stock locked state does not meet the AOSP GSI flashing prerequisite. The reviewed Huawei support page provides no unlock method, and no model-specific software-only boot path or validated recovery route is documented in this repository. The available evidence therefore leaves boot authorization blocked for this unit.

**Conditional inference:** Android 12 `gsi_arm64` is a reasonable profile for future offline compatibility analysis based on the reported SDK and ABI. This does not establish that the test image will boot, satisfy this vendor matrix, or be safe to install on the tablet.

**Unknown:** Whether Huawei offers a region- or service-specific authorized process for this exact model/build, and whether any reversible recovery path exists. The general Huawei page does not resolve those questions.

**Not tested:** Fastboot behavior, entering a special boot mode, bootloader unlock, GSI flashing, system erasure, data wipe, or recovery. No such operation was attempted.

## Commands and access notes

The Huawei support page excerpt was obtained with this read-only HTTP request and text filter:

```sh
curl -L -sS --max-time 20 'https://consumer.huawei.com/it/support/content/it-it15886300/' | rg -o -i '.{0,100}(metodi di sblocco|bootloader|non fornisce).{0,180}' | sed -n '1,12p'
```

The command returned the page title and text stating Huawei does not provide bootloader unlock methods and discouraging unauthorized methods. No cookies, credentials or personal data were sent.

The AOSP page was read on 2026-12-02. Its `open` request returned the current page text, including GSI requirements and the general erase/wipe steps. No AOSP instructions were run.
