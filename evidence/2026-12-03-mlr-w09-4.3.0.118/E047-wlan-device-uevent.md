# E047: WLAN device uevent screen

**Capture date:** 2026-12-03

**Research question:** Does an ordinary read-only sysfs `uevent` query expose driver or hardware-compatible metadata for the MLR-W09 WLAN interfaces?

**Device/build:** MLR-W09 / HWMLR, firmware `4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized ordinary read-only ADB. The guard required exactly one ready target and checked the expected model, device and firmware. The collector listed `/sys/class/net` and attempted to read only the `uevent` file behind each WLAN interface. It retained only the interface count, command statuses and stderr-presence flags. Interface names, paths, MAC addresses, network state and raw errors were not retained. No elevated access or device state change.

**Tools:** ADB 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, macOS 27.2.1. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The guard matched MLR-W09 / HWMLR / firmware 4.3.0.118. `/sys/class/net` listing exited 0 and the in-memory filter found two WLAN interfaces. Reading `/sys/class/net/<wlan-interface>/device/uevent` exited 1 for both; stderr was present, but its text was discarded. No allowlisted driver, modalias or hardware-compatibility field was returned.

**Inference:** This ordinary-shell query did not identify the WLAN driver or hardware. The failed reads do not distinguish permission denial from a missing or inaccessible path.

**Unknown:** Whether either device `uevent` file exists and is readable through the ordinary shell; active WLAN driver and chipset.

**Not tested:** Elevated access, alternate paths, network connectivity, scans, association, traffic or device changes.

## Reproduction notes

After the ADB target guard, the collector ran:

```sh
adb -s <target> shell ls -1 /sys/class/net
adb -s <target> shell cat /sys/class/net/<wlan-interface>/device/uevent
```

The host filtered interface names in memory and issued the second command for each matching WLAN interface. It printed only counts and exit/stderr-presence status. No access workaround was attempted after the non-zero results.
