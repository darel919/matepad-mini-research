# E024: Audio policy inventory screen

**Capture date:** 2026-12-03

**Research question:** Can the ordinary Android audio-policy dump identify the tablet's available or active audio device routes?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties before calling `dumpsys media.audio_policy`. It printed only allowlisted token-presence results and section counts. No raw audio-policy output, client details or user data was saved. No audio route was changed and no device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard found one ADB row in state `device`; the expected identity properties matched. `adb shell dumpsys media.audio_policy` exited 0 with no stderr and returned 86,611 bytes. The in-memory filter found tokens for built-in speaker, earpiece, built-in microphone, wired headset/headphone, USB audio and Bluetooth audio. A second filter found no section with the exact headings `Available output devices` or `Available input devices`.

**Inference:** Token presence somewhere in the dump does not establish that a route is available, connected or active. The bounded heading scan did not locate the route lists, so this probe does not identify the active audio path, codec or amplifier.

**Unknown:** Which listed tokens represent supported policy, current hardware, connected peripherals or generic policy definitions; active route, codec, amplifier and microphone/speaker function.

**Not tested:** Playback, recording, route changes, volume changes, codec operation or device state changes.

## Reproduction notes

Before the query, `adb devices` and these read-only identity checks were run. The serial was selected in memory and omitted from output:

```sh
adb devices
adb -s <serial> shell getprop ro.product.model
adb -s <serial> shell getprop ro.product.device
adb -s <serial> shell getprop ro.build.display.id
adb -s <serial> shell dumpsys media.audio_policy
```

The Python standard-library filter searched the complete output only for the six allowlisted token groups above, then scanned headings for the two exact available-device labels. It discarded the output after parsing. The ADB command exited 0; the host collector's exit status was not captured separately.
