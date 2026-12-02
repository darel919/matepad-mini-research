# E034: Audio XML token screen

**Capture date:** 2026-12-03

**Research question:** Do small text XML files under `/vendor/etc/audio` name codec or amplifier candidates from the Huawei source tree?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, ordinary read-only ADB. The collector required exactly one ready target and checked the expected model, device and build properties. It read only `.xml` files under 256 KiB from `/vendor/etc/audio` into memory and searched allowlisted source-derived terms. No paths, file contents, client data or raw output were printed or saved. Two `.omc` files were not read. No device state changed.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard passed. Three XML files were each read under the 256 KiB limit; no read failed. The filter found zero occurrences of the candidate tokens `ak4376`, `hwevext`, `hwcxext`, `smartpa`, `asp codec`/`codecless`, or the generic `codec` term. The two `.omc` files in the bounded directory inventory were not read.

**Inference:** These three XML files do not identify the candidate codec/amplifier families searched. This does not establish that the files lack audio hardware configuration or that no such parts exist; the tokens could be absent, represented differently, or held in another file. E024 still does not resolve an active audio route.

**Unknown:** Physical codec/amplifier parts, active audio route, the purpose of the `.omc` files, and whether playback or recording works.

**Not tested:** `.omc` contents, other files, audio operation, route changes or device changes.

## Reproduction notes

After `adb devices` and read-only model, device and build checks, the collector ran:

```sh
adb -s <serial> shell find /vendor/etc/audio -maxdepth 2 -type f
adb -s <serial> shell wc -c <xml-file>
adb -s <serial> exec-out cat <xml-file>
```

The serial and XML paths were selected in memory. The Python standard-library filter read only XML files within the size cap, counted the allowlisted tokens, and discarded their contents. No `.omc` file was opened. The completed host collector's exit status was not captured separately.
