# E113: G008 independent-build input preflight

**Capture date:** 2026-12-03

**Goal:** G008, establish whether an independent clean kernel build can be run from the current research checkout without guessing private artifact locations.

**Research question:** Are the exact source, toolchain and output inputs addressable from the recorded build evidence so a second build can be isolated and compared with E107?

**Method:** Re-read E104, E107 and E112; checked the tracked checkout for source, compiler, firmware-image and ELF/archive inputs; queried Docker's read-only image metadata for E107's recorded container image ID. No source or toolchain path outside the repository was searched, no files were extracted, no make command or download ran, and no device was queried.

**Tools:** Docker 29.10.1; Docker Engine reports Linux/aarch64. Python 3.14.4 and Git 2.54.0 (Apple Git-157). Collector: Codex agent (GPT-6-luna, max). A separate GPT-6-luna (max) agent performed a read-only review. No human validation was recorded.

**Commands:**

~~~sh
docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf
docker info --format 'OSType={{.OSType}} Architecture={{.Architecture}} DockerRootDir={{.DockerRootDir}}'
docker system df
git ls-files '*.xml' '*.zip' '*.img' '*.bin' '*.so' '*.elf' '*.tar' '*.tar.gz' '*.tgz' '*.xz' '*.bz2' | wc -l
~~~

The image query exited 0 and returned the recorded image ID with `linux/amd64`. The Docker info query exited 0 and returned `OSType=linux Architecture=aarch64`; its Docker root path is omitted here. `docker system df` reports used space but not total/free capacity. The tracked-input count returned 0. No command printed repository or private artifact paths.

**Observed:** The tracked checkout contains no `.xml`, `.img`, `.zip`, `.bin`, `.so`, `.elf`, `.tar`, `.tar.gz`, `.tgz`, `.xz` or `.bz2` input files. E107 records the Huawei source archive and Clang archive hashes, defconfig hash, complete make commands and variables, container image ID, and candidate output hashes. It does not record host paths to the private source, toolchain or output directories. GCC, binutils and LZ4 are recorded by version without binary hashes. The first `Image.lz4` build's exit status was lost; the later status-0 invocation was incremental. Docker still has E107's recorded image ID locally, reported as `linux/amd64`; the current Docker engine reports `aarch64`.

**Independent review:** The reviewer confirmed that the exact source/toolchain paths cannot be recovered from the repository record and that the incremental make result does not establish a clean build. The reviewer recommended a read-only preflight on already-preserved inputs before any fresh-output build.

**Inference:** The recorded container image is available, but the repository record is insufficient to locate and verify all exact build inputs. A clean independent build is not currently reproducible from this checkout alone. This does not establish that the private files are absent elsewhere.

**Unknown:** Whether the private source archive, compiler archive, cross-tools, LZ4 binary and candidate outputs remain available; the exact GCC/binutils/LZ4 binary hashes; and whether a fresh build would reproduce E107's artifact hashes.

**Not tested:** A clean second build, input-file digest preflight, output hash comparison, firmware correspondence, packaging or bootability.

**Status:** G008 remains open for clean reproducibility. E107's candidate compilation result remains recorded, but it does not establish a second clean build.

**Next:** If the preserved input locations become available, verify the source and Clang archive hashes, capture exact cross-tool and LZ4 binary hashes, then build into a fresh output directory while keeping E107's candidate read-only. Do not substitute new downloads for missing recorded inputs within this preflight.

**Sources:** [E104](2026-12-03-kernel-build-feasibility.md), [E107](2026-12-03-kernel-build-result.md), and [E112](2026-12-03-evidence-reference-validator.md).
