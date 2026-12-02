# E033: Audio kernel options

**Capture date:** 2026-12-03

**Research question:** Do selected Huawei Audio Kit and SoC audio options in the candidate defconfig match the active kernel config?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before reading `/proc/config.gz`. It parsed the active config in memory and printed only 15 allowlisted symbols. No full config or raw device output was saved. Offline inspection read selected Kconfig text and listed filenames only; no scripts, binaries or audio config contents were read.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed and `/proc/config.gz` was read successfully. All 15 selected values matched the candidate defconfig:

```text
CONFIG_HUAWEI_AUDIO=y
CONFIG_HUAWEI_DSM_AUDIO=y
CONFIG_HUAWEI_DEVICEBOX_AUDIO=y
CONFIG_HUAWEI_SMARTPAKIT_AUDIO=y
CONFIG_HUAWEI_ANA_HS_KIT_AUDIO=y
CONFIG_HUAWEI_AUDIO_VQM=y
CONFIG_HUAWEI_AUDIO_MISC=y
CONFIG_AUDIOKIT=y
CONFIG_SND_SOC_ASP_CODEC_CODECLESS=y
CONFIG_SND_SOC_I2C_AND_SPI=y
CONFIG_SND_SOC_PLATFORM=y
CONFIG_SND_SOC_DP_AUDIO=y
CONFIG_HIFI_DSP_ONE_TRACK=y
CONFIG_HIFI_SPATIAL_AUDIO_SUPPORT=y
CONFIG_HUAWEI_SMARTPA_HIGH_VOLTAGE_CONVERTER=y
```

The candidate's `platform_source/audio/sound/soc/codecs/Kconfig` describes `SND_SOC_ASP_CODEC_CODECLESS` as codec-less support for the Smartstar ASP codec. A filename-only scan of `/vendor/etc/audio` returned five files; none matched the checked codec, sound, speaker, SmartPA, amplifier, DSP or HiFi filename terms. No file contents were read.

**Inference:** The active config matches the candidate's Huawei Audio Kit, SmartPA/analog-headset and SoC audio software options. The `CODECLESS` prompt describes a software path, not the tablet's physical codec inventory. E024's generic audio tokens and this filename scan do not identify the active route, codec or amplifier.

**Unknown:** Physical codec/amplifier parts, audio-policy route selected at runtime, and whether playback/recording works.

**Not tested:** Audio playback, recording, route changes, Kconfig resolution, builds or device changes.

## Reproduction notes

The guarded device commands were:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> exec-out cat /proc/config.gz
adb -s <serial> shell find /vendor/etc/audio -maxdepth 2 -type f
```

The config stream was decompressed and compared in memory against the 15 listed symbols in `kernel/arch/arm64/configs/merge_charlotte_defconfig`. The filename filter checked known audio/codec terms only. No raw config or file contents were retained. The completed host collector's exit status was not captured separately.
