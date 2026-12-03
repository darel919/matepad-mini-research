# E116: G008 Docker container metadata preflight

**Capture date:** 2026-12-03.

**Goal:** G008, recover the original clean-build input locations if they remain in Docker metadata.

**Research question:** Does Docker retain a container created from E107's recorded image whose mount metadata can identify the original host source, toolchain, and output paths?

**Previous evidence:** E107 records that the original build used an automatically removed Docker container. E113 found that the repository record omits the host input paths.

**Scope:** Read E107 and inspect Docker's image/container metadata for the recorded image ID. No container was started or executed, no host directories or shell history were searched, no build or download ran, and no device was queried.

## Findings

**Observed:** Docker 29.10.1 reports that the recorded image `sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf` remains available as `linux/amd64`. E107 states that Docker removed the build container after its `--rm` run. A current read-only container-list query filtered by that image ID returned zero containers, so no existing container object exposes mount metadata.

**Inference:** The original host mount paths cannot be recovered from a retained container. This does not establish that the source, toolchain, or output files are absent elsewhere.

**Unknown:** Whether the private source archive, compiler/toolchain files, and candidate output remain available and their exact host paths.

**Not tested:** Filesystem-wide searches, shell-history inspection, Docker data-root inspection, starting a replacement container, rebuilding, or device interaction.

## Method and provenance

Commands run on 2026-12-03:

```sh
docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf
docker ps -aq --filter ancestor=sha256:3353b5a3491975aa1dffd8dd4f11da21ff5dd25e7c018d40c77a39d01adf51bf | wc -l
```

Both commands completed with exit status 0. The image query returned the recorded ID and `linux/amd64`; the filtered container count was `0`. The count pipeline used `pipefail`. No container IDs, host paths, or private artifact contents were printed.

**Tools:** Docker 29.10.1, build `c48360f`.

Related evidence: [E107](2026-12-03-kernel-build-result.md) and [E113](2026-12-03-g008-rebuild-input-preflight.md).

**Independent review:** A separate GPT-6-luna (max) reviewer confirmed that E107's `--rm` record and E116's zero-result query support the bounded conclusion that no matching retained container in the queried Docker context exposes the original mount metadata. The reviewer found no private-path disclosure and made no edits.

**Status:** G008 remains open for clean reproducibility. The original clean-build inputs cannot be located from the current checkout or retained Docker container metadata.

**Next:** If the preserved host paths are supplied, verify the recorded archive and toolchain hashes and capture exact cross-tool/LZ4 hashes before any fresh-output build. Keep E107's candidate read-only.
