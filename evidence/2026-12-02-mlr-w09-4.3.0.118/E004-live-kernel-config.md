# E004: Live kernel config comparison

**Capture date:** 2026-12-02

**Research question:** Does the running MLR-W09 kernel expose config features that match the owner-supplied `merge_charlotte_defconfig`?

**Device/build:** MLR-W09 / HWMLR, 4.3.0.118(C301E3R1P2).

**Authorization and scope:** Read-only ADB access previously authorized by the owner. The device identity was checked before reading `/proc/config.gz`. The config was filtered and compared in memory; no full config dump was saved or added to Git. No elevated access or state-changing command was used.

## Provenance

`adb devices` reported one row in state `device`, with no other rows. The serial was omitted. `ro.product.model`, `ro.product.device` and `ro.build.display.id` returned the expected model, device and firmware. Each command exited 0.

Host tools: Android Debug Bridge 1.0.41, ripgrep 15.2.0, Python 3.14.4, Apple gzip 487.40.2, macOS 27.2.1.

## Results

`adb shell 'test -r /proc/config.gz && echo readable || echo unavailable'` returned `readable` with exit status 0.

The filtered active config reported:

```text
CONFIG_MODULES=y
CONFIG_OF=y
CONFIG_DM_SNAPSHOT=y
CONFIG_DM_VERITY=y
CONFIG_ANDROID=y
CONFIG_ANDROID_BINDER_IPC=y
# CONFIG_F2FS_FS is not set
CONFIG_HW_F2FS_FS=y
CONFIG_HW_F2FS_CHIP_KIRIN=y
CONFIG_EROFS_FS=y
CONFIG_SECURITY_SELINUX=y
CONFIG_DKMD_DPU_VERSION=700
CONFIG_KERNEL_CAMERA=y
CONFIG_SCSI_UFSHCD_PLATFORM=y
CONFIG_IKCONFIG_PROC=y
CONFIG_CC_VERSION_TEXT="BiSheng Mobile CPU STD 202.0.0.B043 clang version 15.0.4 (244ede6e545d)"
CONFIG_CLANG_VERSION=150004
CONFIG_LLD_VERSION=150004
```

The same selected filesystem, Android, device-tree, verified-boot and display symbols have matching values in the owner's `merge_charlotte_defconfig` from E003. This includes Huawei's Kirin F2FS option with generic `CONFIG_F2FS_FS` unset.

The active config SHA-256 is `39551114e954208c8eb9743b30aa933073667b36258de6206f59d4492fa15125`. The E003 defconfig SHA-256 is `299e7fbe1a799bbb4da1d24e0529ac108ffa7ce00a2644039b8d24c34b3c65ba`. They are not byte-identical. A host-side symbol-map comparison counted 76 entries with differing presence or value, 25 present only in the active config and 38 only in the defconfig. It printed no values for differing entries. Because a defconfig may omit symbols that receive Kconfig defaults, these counts are not a resolved Kconfig compatibility diff.

**Inference:** The active config and the source package's defconfig share substantial platform, storage and Android support. This strengthens the source tree's relevance to the tablet. The byte difference and unresolved config defaults leave exact defconfig/source correspondence unknown.

**Not tested:** Kconfig resolution, compilation, module signing behavior, or any device changes.

## Commands

The device-side and filtered host commands were:

```sh
adb devices
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.display.id
adb shell 'test -r /proc/config.gz && echo readable || echo unavailable'
adb exec-out cat /proc/config.gz | gzip -dc | rg -N '^(CONFIG_(MODULES|OF|ANDROID|ANDROID_BINDER_IPC|DM_VERITY|DM_SNAPSHOT|EROFS_FS|HW_F2FS_FS|HW_F2FS_CHIP_KIRIN|SECURITY_SELINUX)=|# CONFIG_F2FS_FS is not set)'
adb exec-out cat /proc/config.gz | gzip -dc | rg -N '^CONFIG_(DKMD_DPU_VERSION|KERNEL_CAMERA|SCSI_UFSHCD_PLATFORM|IKCONFIG_PROC|CC_VERSION_TEXT|CLANG_VERSION|LLD_VERSION)='
adb exec-out cat /proc/config.gz | gzip -dc | shasum -a 256
shasum -a 256 <source-tree>/kernel/arch/arm64/configs/merge_charlotte_defconfig
```

The symbol-map comparison used this host-side Python command from the extracted kernel root. It printed counts only; the full config stream and differing symbol values were not saved.

```sh
adb exec-out cat /proc/config.gz | gzip -dc | python3 -c 'import pathlib,sys

def parse(lines):
    result = {}
    for line in lines:
        if line.startswith("CONFIG_") and "=" in line:
            key, value = line.split("=", 1)
            result[key] = value
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            result[line[2:].split(" ", 1)[0]] = "n"
    return result

active = parse(sys.stdin.read().splitlines())
source = parse(pathlib.Path(sys.argv[1]).read_text().splitlines())
keys = set(active) | set(source)
changed = [key for key in keys if active.get(key) != source.get(key)]
active_only = set(active) - set(source)
source_only = set(source) - set(active)
print("active_symbols={} defconfig_symbols={} differing_entries={} active_only={} defconfig_only={}".format(len(active), len(source), len(changed), len(active_only), len(source_only)))' arch/arm64/configs/merge_charlotte_defconfig
```

Each filtered query and hash command exited 0 with no stderr. The full config stream was not saved.
