# E121: VINTF system-manifest tuple comparison

**Capture date:** 2026-12-04

**Goal:** G010, apply the VINTF tuple comparator to the retained MLR-W09 system-manifest capture and the available Android 12 app-testing image.

**Research question:** Do the top-level MLR-W09 and `aosp_arm64-exp` system manifests declare the same normalized HAL tuples?

**Scope:** Reused the official Android 12 app-testing archive and system image recorded in E065/E096. Read the image's `/etc/vintf/manifest.xml` from ext4 with `debugfs` in read-only mode. Parsed that XML and a retained private file under `device/system/etc/vintf/manifest.xml` with the current `collect_readonly.parse_vintf`, then called `compare_vintf.compare_summaries`. No raw XML or private capture was copied into the repository. No device query or state change ran.

**Tools:** Python 3.14.4 standard library (`hashlib`, `json`, `subprocess`, `xml.etree.ElementTree`); e2fsprogs `debugfs` 1.47.4; current checkout of `scripts/collect_readonly.py` and `scripts/compare_vintf.py`; macOS 27.2.1. The comparison ran in memory and exited 0.

## Inputs and provenance

**External:** E065 records the official Android 12 `aosp_arm64-exp` ZIP and published SHA-256. The private ZIP was 776,920,909 bytes and matched that digest. E096 records the extracted 1,774,059,520-byte `system.img` SHA-256 as `0d0e5645410978185e5a22e57b476d518ecbd4551fbf0a4c8db5710653dd7a1f`; the private image matched it.

**Observed:** The private XML candidate was 3,004 bytes with SHA-256 `7649f44f4d86cf8362ffec88f3e143f0b6c5827ff8641e6db91fbc97ce5016aa`. Its path class was `device/system/etc/vintf/manifest.xml`. Its root type, root version, target level and 16 tuple rows match the fields retained in E094's sanitized `/system/etc/vintf/manifest.xml` summary. E094's 16 rows contain `package`, `version`, `interface` and `instance`; they do not contain `format` or `instance_kind`. E094 did not record this private XML's digest, so the content match is not a cryptographic binding to that capture.

## Findings

**Observed:** `debugfs -R 'cat /etc/vintf/manifest.xml'` exited 0 against the verified image. Both XML documents parsed successfully. Each current parser result has root type `framework`, root version `4.0`, and 16 normalized tuples. The comparator returned 16 shared tuples, zero left-only tuples, zero right-only tuples, equal tuple sets, and no root-metadata differences.

**Inference:** The retained device-side candidate and the app-testing image's top-level system manifest declare the same normalized tuple set. This is a declaration comparison for those two files only.

**Independent review:** A separate GPT-6-luna (max) reviewer found no actionable issues. It confirmed that the result covers only the two root manifests, the conclusion stays within the normalized tuple set, and the private candidate's limited E094 binding is disclosed. The reviewer made no edits. No human validation was recorded.

**Limitations:** E094's summary lacks the current parser's `format` and `instance_kind` fields, so it cannot serve as a direct E114 comparator input. The comparison used the retained private XML candidate, whose correspondence to E094 is supported by path and field equality but is not digest-anchored. It does not assemble the app image's manifest fragments or `system_ext` manifest, and it does not evaluate libvintf compatibility. E100 remains the formal `checkvintf` result for the full app-testing image against captured vendor/ODM metadata. The signed `gsi_arm64-user` manifest remains unknown.

**Follow-up (2026-12-04, G017):** A fresh exact-target guarded read of `/system/etc/vintf/manifest.xml` returned 3,004 bytes with SHA-256 `7649f44f4d86cf8362ffec88f3e143f0b6c5827ff8641e6db91fbc97ce5016aa`, identical to the retained private candidate used here. The candidate is now hash-bound to this fresh capture. E094 itself still has no raw-file digest, so this does not retroactively add a digest to its historical capture record.

## Reproduction

The device-side XML and image remain in private storage. With those inputs available, run the following in the repository root, replacing the placeholders with private paths:

```sh
python3 - "$DEVICE_SYSTEM_MANIFEST" "$SYSTEM_IMAGE" "$DEBUGFS" <<'PY'
import json
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, "scripts")
from collect_readonly import parse_vintf
from compare_vintf import compare_summaries

with open(sys.argv[1], "rb") as source:
    device = parse_vintf(source.read())
image_xml = subprocess.run(
    [sys.argv[3], "-R", "cat /etc/vintf/manifest.xml", sys.argv[2]],
    check=True,
    capture_output=True,
).stdout
ET.fromstring(image_xml)
print(json.dumps(compare_summaries(device, parse_vintf(image_xml)), indent=2))
PY
```

`debugfs` read the ext4 image without mounting it or writing image data. The private files and raw XML were not added to Git.

**Next:** Keep the VINTF comparator limited to complete, provenance-recorded XML inputs. Treat E114's CLI as unavailable for E094's legacy JSON summary until a versioned summary-input path exists. Keep signed-target composition, firmware inventory and vendor ELF dependency analysis open.
