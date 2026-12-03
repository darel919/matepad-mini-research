# E069: Current host AOSP build feasibility

**Capture date:** 2026-12-03

**Research question:** Can the current host build the missing Android 12 GSI compliance artifact from source?

**Scope:** Read-only checks of host architecture, memory, device-backed filesystem capacity, Docker's Linux environment and AOSP checkout tools. Reviewed AOSP's official build requirements. No source checkout, dependency installation, Docker configuration change or build was started.

**Tools:** macOS 27.2.1, Python 3.14.4, Docker Desktop server 29.9.3, `df`, `sysctl`, and browser-backed AOSP documentation review. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**External:** AOSP's [build host requirements](https://source.android.com/docs/setup/start/requirements), accessed 2026-12-03, specify a 64-bit x86 workstation, at least 400 GB free for checkout and build, at least 64 GB RAM, and a 64-bit Linux distribution with glibc 2.17 or later. The page says macOS has not been supported for Android 11 and later since 2021-06-22.

**Observed:** The host runs macOS 27.2.1 on ARM64 and has 16 GiB RAM. Numeric device-backed `df -kP` rows show at most 2.28 GiB free on a 228.27 GiB filesystem. Docker Desktop reports a Linux ARM64 server with 2 CPUs and 4,107,343,824 bytes of memory (3.8 GiB). The `repo` tool and a `.repo/manifest.xml` checkout marker are absent in the research workspace.

**Inference:** This host does not meet AOSP's published build requirements, and the workspace has no AOSP checkout. A full local source build is not a practical way to obtain the missing Android 12 compliance image here. The extracted Huawei tree remains available for offline inspection.

**Unknown:** Whether another Linux host with sufficient storage and memory is available, or whether the exact signed artifact can be obtained from a separate official route.

**Not tested:** AOSP source checkout, compilation, GSI artifact generation, manifest assembly, `checkvintf`, VTS/CTS or device changes.

## Reproduction

The host checks were read-only:

```sh
uname -m
sw_vers -productVersion
sysctl -n hw.memsize
python3 - <<'PY'
import subprocess

rows = subprocess.check_output(['df', '-kP'], text=True).splitlines()[1:]
sizes = []
for row in rows:
    fields = row.split()
    if len(fields) < 6 or not fields[0].startswith('/dev/'):
        continue
    try:
        total, available = int(fields[1]), int(fields[3])
    except ValueError:
        continue
    sizes.append((available, total))
free, total = max(sizes)
print(f'max_device_backed_filesystem_gib={free / 1024 / 1024:.2f} free / {total / 1024 / 1024:.2f} total')
PY
docker info --format '{{.ServerVersion}}|{{.OperatingSystem}}|{{.Architecture}}|{{.NCPU}}|{{.MemTotal}}'
if command -v repo >/dev/null 2>&1; then echo repo_tool=present; else echo repo_tool=absent; fi
if test -f .repo/manifest.xml; then echo workspace_aosp_checkout_marker=present; else echo workspace_aosp_checkout_marker=absent; fi
```

The `df` parser kept device-backed rows and omitted mount names. It skipped virtual or automount rows whose size fields were not numeric. An initial summary script failed on one such row; a later memory formatter also failed due to shell quoting and unsupported Docker template syntax. The final values above come from the corrected parser, `sysctl`, and raw Docker info fields. No conclusion relies on the failed summaries.

## Sanitized output extract

```text
host_os=macOS 27.2.1
host_arch=arm64
host_memory=16.0 GiB
max_device_backed_filesystem=2.28 GiB free / 228.27 GiB total
docker_server=29.9.3; os=Docker Desktop; arch=aarch64; CPUs=2; memory=4,107,343,824 bytes
repo_tool=absent
workspace_aosp_checkout_marker=absent
```

