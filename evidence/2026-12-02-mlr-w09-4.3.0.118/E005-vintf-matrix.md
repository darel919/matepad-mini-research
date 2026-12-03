# E005: Vendor compatibility matrix

**Capture date:** 2026-12-02

**Research question:** What framework HAL requirements does the stock MLR-W09 vendor compatibility matrix declare?

**Device/build:** MLR-W09 / HWMLR, 4.3.0.118(C301E3R1P2).

**Authorization and scope:** Owner-authorized, read-only ADB. Exactly one ready device was present, and model/build properties matched the baseline. The XML was parsed in memory. No binaries or full directory listing were saved.

## Results

The matrix root is `compatibility-matrix`, version `4.0`, type `device`; it declares vendor NDK version `31`. It contains 11 HIDL entries: eight mandatory entries (`optional=false`) and three optional entries (`optional=true`), each with one interface instance.

| HAL | Optional | Version | Interface instance |
|---|---|---|---|
| `android.frameworks.displayservice` | No | 1.0 | `IDisplayService/default` |
| `android.frameworks.gpucommon` | Yes | 1.0 | `IGpuCommon/gpucommon` |
| `android.frameworks.schedulerservice` | No | 1.0 | `ISchedulingPolicyService/default` |
| `android.frameworks.sensorservice` | No | 1.0 | `ISensorManager/default` |
| `android.hardware.configstore` | Yes | 1.0 | `ISurfaceFlingerConfigs/default` |
| `android.hidl.allocator` | No | 1.0 | `IAllocator/ashmem` |
| `android.hidl.manager` | No | 1.0 | `IServiceManager/default` |
| `android.hidl.memory` | No | 1.0 | `IMapper/ashmem` |
| `android.hidl.token` | No | 1.0 | `ITokenManager/default` |
| `android.system.wifi.keystore` | No | 1.0 | `IKeystore/default` |
| `vendor.huawei.hardware.ai` | Yes | 1.0 | `IAiEngineService/default` |

The version and vendor NDK level match the E001 device manifest's VINTF 4.0 and VNDK 31 metadata. Eight entries are mandatory and three are optional; the matrix does not show whether another system image satisfies them.

**Correction (2026-12-03):** The initial E005 summary incorrectly classified all 11 entries as mandatory. Its parser read `optional` as a child element, but the XML stores it as an attribute. E100 re-parsed the private read-only capture and confirmed the three `optional=true` rows above. The initial “optional=false” output was a parser default, not an observed XML value.

`/vendor/bin/hw` contained 64 entries and `/vendor/lib64/hw` contained 106 entries. Only counts were retained. The names were not copied into this evidence file.

**Inference:** A compatible system image must account for these mandatory HIDL interfaces and the vendor NDK level. This inventory does not establish that a candidate GSI provides them.

**Not tested:** Runtime VINTF matching against another system image, service startup, or hardware operation.

## Commands

Before each query, `adb devices` showed one row in state `device` and no others. `ro.product.model` and `ro.build.display.id` matched the device/build above. Serial omitted.

```sh
adb exec-out cat /vendor/etc/vintf/compatibility_matrix.xml | python3 -c 'import sys,xml.etree.ElementTree as ET
root = ET.parse(sys.stdin).getroot()
print("root={}".format(root.tag))
print("attributes={}".format(" ".join("{}={}".format(k,v) for k,v in sorted(root.attrib.items()))))
for tag in ("sepolicy", "kernel", "vendor-ndk", "system-sdk", "avb"):
    for elem in root.findall(tag):
        values = ["{}={}".format(child.tag,(child.text or "").strip()) for child in list(elem) if (child.text or "").strip()]
        print("{}: {}".format(tag, ", ".join(values) if values else "present"))
hals = root.findall("hal")
names = sorted({(hal.findtext("name") or "").strip() for hal in hals if hal.findtext("name")})
optional = sum(1 for hal in hals if (hal.get("optional", "false") or "").strip().lower() == "true")
interfaces = sum(len(hal.findall("interface")) for hal in hals)
print("hal_entries={} distinct_names={} optional={} mandatory={} interfaces={}".format(len(hals), len(names), optional, len(hals) - optional, interfaces))
print("hal_names=" + ", ".join(names))'
adb exec-out cat /vendor/etc/vintf/compatibility_matrix.xml | python3 -c 'import sys,xml.etree.ElementTree as ET
root = ET.parse(sys.stdin).getroot()
for hal in root.findall("hal"):
    name = (hal.findtext("name") or "").strip()
    versions = [((node.text or "").strip()) for node in hal.findall("version")]
    interfaces = []
    for interface in hal.findall("interface"):
        iname = (interface.findtext("name") or "").strip()
        instances = [((node.text or "").strip()) for node in interface.findall("instance")]
        interfaces.append("{}[{}]".format(iname, ",".join(instances)))
    print("{} format={} versions={} optional={} interfaces={}".format(name, hal.get("format", "unspecified"), ",".join(versions) or "unspecified", hal.get("optional", "false").strip(), ";".join(interfaces)))'
adb shell ls -1 /vendor/lib64/hw /vendor/bin/hw
adb shell ls -1 /vendor/lib64/hw /vendor/bin/hw | python3 -c 'import sys
counts = {}
current = None
for raw in sys.stdin:
    line = raw.strip()
    if line.endswith(":"):
        current = line[:-1]
        counts[current] = 0
    elif line and current is not None:
        counts[current] += 1
for path, count in sorted(counts.items()):
    print("{} entries={}".format(path, count))'
```

All queries exited 0 with no stderr. Host tools: ADB 1.0.41, Python 3.14.4, macOS 27.2.1.
