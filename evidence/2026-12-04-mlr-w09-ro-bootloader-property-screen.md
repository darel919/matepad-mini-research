# E159: MLR-W09 read-only bootloader-property screen

**Capture date:** 2026-12-04

**Goal:** G008, check whether Android's `ro.bootloader` property exposes a selected bootloader-related marker for the exact MLR-W09 firmware build.

**Research question:** Does the guarded MLR-W09 `4.3.0.118(C301E3R1P2)` report any selected bootloader-related marker through `ro.bootloader`?

**Authorization and scope:** The owner had authorized ordinary read-only ADB probing. The query required exactly one ready device, then matched `ro.product.model=MLR-W09`, `ro.product.device=HWMLR`, `ro.build.display.id=MLR-W09 4.3.0.118(C301E3R1P2)`, and `ro.build.version.incremental=104.3.0.118C301` before reading `ro.bootloader`. Only the property's empty/nonempty state and selected bootloader-related marker matches were retained. The raw value and ADB serial were not retained. No property was changed, no special mode was entered, and no network request was made.

**Tools:** Android Debug Bridge 1.0.41, Python 3.14.4 standard library, macOS 27.2.1. Collector: Codex agent (GPT-6). No human validation was recorded.

## Findings

**Observed:** The target guard matched exactly one ready MLR-W09/HWMLR device on the expected firmware build. `adb shell getprop ro.bootloader` exited 0 and returned a nonempty value. A case-insensitive screen found none of these bootloader-related markers: `u-boot`, `uboot`, `fastboot`, `uefi`, `edk2`, and `lk2nd` as substrings; `abl` and `lk` as whole tokens. The raw property value was not retained.

**Inference:** This property read did not identify the bootloader family or connect the tablet to the source archive's `external/u-boot/` subtree. The absence of the selected literals is not evidence that the tablet does not use U-Boot.

**Unknown:** The bootloader identity and version, whether the device uses U-Boot, and whether any bootloader accepts the candidate kernel remain unknown.

**Limitations:** The result is limited to one Android property and the listed markers; `fastboot` is an interface/protocol label, not a bootloader family. The property may be vendor-specific or opaque, and Android can report a value without establishing the underlying boot chain or source revision. No other boot properties were enumerated.

**Independent review:** A separate GPT-6-Luna (max) reviewer noted that Fastboot is an interface/protocol label, not a bootloader family. The wording was corrected to describe selected bootloader-related markers, and a follow-up confirmed no remaining actionable issue. No human validation was recorded.

**Not tested:** Fastboot behavior, bootloader commands, special boot modes, unlocking, firmware packaging, bootability, or any device-state change.

## Reproduction

Confirm `adb devices` reports exactly one ready target. Read each guard property and proceed only if all four values match the values listed above. Then run:

```sh
adb -s <guarded-target> shell getprop ro.bootloader
```

The collector captured the value only in memory, applied the case-insensitive substring/whole-token screen above, and recorded only `nonempty`, the matching-marker set, and command status. It did not print or save the raw value or serial.

**Sources:** [E159](2026-12-04-mlr-w09-ro-bootloader-property-screen.md), [E002](2026-12-02-mlr-w09-4.3.0.118/E002-ota-slot-metadata.md), [E086](2026-12-03-mlr-w09-4.3.0.118/E086-slot-property-cmdline-screen.md), and [E158](2026-12-04-uboot-build-reference-screen.md).

**Next:** Keep bootloader identity and U-Boot use unknown until a provenance-bearing firmware, bootloader, or packaging artifact can be checked.
