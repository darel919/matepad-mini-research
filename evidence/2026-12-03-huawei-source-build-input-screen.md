# E037: Extracted source build-input screen

**Capture date:** 2026-12-03

**Research question:** Does the owner-supplied extracted Huawei source tree contain the inputs needed to reproduce a kernel or boot artifact for MLR-W09 firmware `4.3.0.118(C301E3R1P2)`?

**Scope:** Offline inventory of the extracted tree's top-level entries, selected build-input paths, and package README instructions. No package-supplied script, build file, or binary was executed. The host compiler was queried for version only. No compilation or device operation was attempted; no source files were copied into this repository.

**Tools:** macOS 27.2.1, Python 3.14.4, Apple clang 21.0.0, shell `find`. Collector: Codex agent (GPT-6). No separate human review was recorded.

## Findings

**Observed:** The extracted tree contains `kernel`, `external`, `vendor`, and three package README files. It contains `kernel/arch/arm64/configs/merge_charlotte_defconfig` and a generic `kernel/build.config.aarch64`; the checked `build.config.charlotte` path is absent.

`README_Kernel.txt` calls for `aarch64-linux-android-4.9` and `clang-r353983c` from an Android Linux-host toolchain layout. It gives `make ARCH=arm64 O=../out merge_charlotte_defconfig` followed by a kernel build, and names `Image.gz` as output. `README_Version.txt` instead says the package produces `zImage` and describes adding a ramdisk and kernel command line to form a boot image. It labels the package for phone software version `2026-03-18`; neither README identifies MLR-W09 firmware `.118`.

No toolchain/prebuilt directory was present at the checked package and kernel paths. The host had no `aarch64-linux-android-gcc` or `repo` executable. Its `clang` was Apple clang targeting `arm64-apple-darwin27.2.0`, not the Linux-host toolchain named by the README.

The package-root inventory had no `device`, `products`, or `build` directory. A bounded file search through depth 4 found zero `AndroidProducts.mk`, `BoardConfig.mk`, `device.mk`, `boot.img`, `vendor_boot.img`, or `ramdisk.img` files. The expected kernel output paths `kernel/arch/arm64/boot/Image.gz` and `zImage` were absent. This agrees with E003's finding that the extracted tree has no Android framework or device product tree at its root.

**Inference:** The extracted tree is useful candidate kernel source, but the checked package and host do not provide a reproducible MLR-W09 `.118` kernel/boot artifact recipe. The README output-name conflict and lack of product/ramdisk inputs leave the intended artifact path unresolved. Matching selected active config flags in E004/E021 does not establish exact source revision, full build configuration, or build success.

**Unknown:** Whether the tree is the exact portal package or source revision for `.118`; whether a supported Linux build host and matching compiler can build it; the full product configuration, generated device tree, ramdisk, kernel command line, boot-image format and signing requirements.

**Not tested:** Compilation, toolchain installation, image assembly, boot authorization, booting or device changes.

## Reproduction

From the extracted package root, the following inventory was run without executing package content:

```sh
python3 - <<'PY'
from pathlib import Path
import shutil
root = Path('.')
print('top_level_entries=' + ','.join(sorted(p.name for p in root.iterdir())))
for rel in ['prebuilts', 'toolchains', 'toolchain', 'build', 'device', 'products',
            'kernel/prebuilts', 'kernel/toolchain', 'kernel/build',
            'kernel/arch/arm64/configs/merge_charlotte_defconfig',
            'kernel/build.config.charlotte', 'kernel/build.config.aarch64',
            'kernel/arch/arm64/boot/Image.gz', 'kernel/arch/arm64/boot/zImage']:
    print(f'{rel}=' + ('present' if (root / rel).exists() else 'absent'))
for name in ['aarch64-linux-android-gcc', 'clang', 'repo']:
    print(f'host_{name}=' + (shutil.which(name) or 'absent'))
PY
clang --version | head -n 3
find . -maxdepth 4 -type f \
  \( -name 'AndroidProducts.mk' -o -name 'BoardConfig.mk' -o -name 'device.mk' \
     -o -name 'boot.img' -o -name 'vendor_boot.img' -o -name 'ramdisk.img' \) -print | wc -l
sw_vers -productVersion
```

The package README files were read as text. No README build or clean commands were run.

## Sanitized output extract

```text
top_level_entries=.DS_Store,README_Kernel.txt,README_MODULE.txt,README_Version.txt,external,kernel,vendor
prebuilts=absent
toolchains=absent
toolchain=absent
build=absent
device=absent
products=absent
kernel/prebuilts=absent
kernel/toolchain=absent
kernel/build=absent
kernel/arch/arm64/configs/merge_charlotte_defconfig=present
kernel/build.config.charlotte=absent
kernel/build.config.aarch64=present
kernel/arch/arm64/boot/Image.gz=absent
kernel/arch/arm64/boot/zImage=absent
host_aarch64-linux-android-gcc=absent
host_clang=/usr/bin/clang
host_repo=absent
Apple clang version 21.0.0 (clang-2100.4.1.1)
Target: arm64-apple-darwin27.2.0
Thread model: posix
       0
27.2.1
```
