# E083: Power-supply endpoint inventory

**Capture date:** 2026-12-03

**Research question:** Which power-supply class names are visible to ordinary ADB shell, and do matching owner-supplied source names identify the device's charger or fuel-gauge hardware?

**Device/build:** MLR-W09 / HWMLR, `MLR-W09 4.3.0.118(C301E3R1P2)`.

**Authorization and scope:** Owner-authorized, read-only ADB. The host confirmed exactly one ready target and checked the model, device and build properties before querying `/sys/class/power_supply`. It retained only child names, allowlisted `uevent` fields and classified access outcomes. The serial, raw `uevent` data and raw paths were not saved. Offline source searches inspected exact endpoint names; no source program or binary was run.

**Tools:** Android Debug Bridge 1.0.41 / platform-tools 37.0.1-15733141, Python 3.14.4, ripgrep 15.2.0, macOS 27.2.1 (ADB reported Darwin 27.2.0). Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The target guard passed. `/sys/class/power_supply` was listable and contained seven entries: `Battery`, `Mains`, `USB`, `Wireless`, `battery_gauge`, `charger_detection` and `hisi_bk_battery`. Reads of each entry's `uevent` file returned `Permission denied`; no power-supply properties were obtained. Driver-link checks did not yield a classified driver name for any entry. See the sanitized output below.

**Observed:** In the owner-supplied source tree, `battery_core.c` registers `battery_gauge` with `POWER_SUPPLY_TYPE_UNKNOWN`; `bci_battery.c` registers `hisi_bk_battery` with `POWER_SUPPLY_TYPE_UPS`. `huawei_charger.c` uses `charger_detection` as a power-supply property target. Exact fixed-string searches found `hisi_bk_battery` in one kernel file, `battery_gauge` in 19 and `charger_detection` in 13. These are source-tree observations, not proof that the code matches this firmware.

**Inference:** The listing exposes standard and Huawei-named power-supply endpoints, and the source tree contains matching power-management code. The denied properties and unclassified driver links prevent identification of the running drivers, fuel-gauge IC, charger IC or charging behavior.

**Unknown:** Whether the extracted source matches firmware `.118`, which source drivers are bound at runtime, the exact battery/charger components and whether wired or wireless charging works under another OS.

**Not tested:** Battery telemetry, charger operation, charge rates, suspend/resume, thermal behavior, alternate access methods or any device state change.

**Collection note:** An initial source search included common words such as `Battery` and produced broad, noisy results. It was narrowed to exact power-supply endpoint names. No raw query output was retained.

## Sanitized output

```text
ready_target_count=1
identity_guard=passed
power_supply_listing=ok count=7
supply=Battery
uevent=unavailable category=permission_denied
supply=Mains
uevent=unavailable category=permission_denied
supply=USB
uevent=unavailable category=permission_denied
supply=Wireless
uevent=unavailable category=permission_denied
supply=battery_gauge
uevent=unavailable category=permission_denied
supply=charger_detection
uevent=unavailable category=permission_denied
supply=hisi_bk_battery
uevent=unavailable category=permission_denied
driver_link=unavailable_or_unclassified for all seven entries
```

## Reproduction

Set `ADB_SERIAL` in the local shell from the sole ready target, then run only after checking that target's model, device and firmware. Do not record the serial:

```sh
adb devices -l
adb -s "$ADB_SERIAL" shell getprop ro.product.model
adb -s "$ADB_SERIAL" shell getprop ro.product.device
adb -s "$ADB_SERIAL" shell getprop ro.build.display.id
adb -s "$ADB_SERIAL" shell ls -1 /sys/class/power_supply
adb -s "$ADB_SERIAL" shell cat /sys/class/power_supply/<entry>/uevent
adb -s "$ADB_SERIAL" shell readlink /sys/class/power_supply/<entry>/device/driver
```

The host collector used the selected serial in memory and printed neither it nor raw command output. All seven `uevent` reads returned permission errors. Driver-link queries produced no classified driver name; no elevated retry or alternate read path was attempted.

From the extracted source-tree root, the focused source checks were:

```sh
rg -n -C 3 -F 'hisi_bk_battery' kernel/platform_source/basicplatform/drivers/power/platform/bci_battery.c
rg -n -C 2 -F 'battery_gauge' kernel/drivers/hwpower/cc_battery/battery_core.c
rg -n -F -e 'battery_gauge' -e 'charger_detection' kernel/drivers/huawei_platform/power
rg -l -F 'hisi_bk_battery' kernel
rg -l -F 'battery_gauge' kernel
rg -l -F 'charger_detection' kernel
```

**Next:** Keep the runtime power-supply driver and hardware identities unknown. Do not retry the denied `uevent` reads with elevated access.

**Follow-up:** E084 compares 118 power-related config symbols between the live kernel and candidate defconfig. The match confirms config alignment, not driver binding or fitted IC identity.
