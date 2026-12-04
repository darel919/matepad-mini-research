# E146: G008 one-level nested archive marker screen

**Capture date:** 2026-12-04

**Goal:** G008, check whether nested source packages contain a caller, output-name reference, or exact firmware marker missed by E143's direct-member scan.

**Research question:** Do first-level nested containers and compressed payloads in Huawei's hash-verified MLR-W09 source archive contain `pack_kernerimage_cmd.sh`, `kernel.img`, `4.3.0.118`, or `C301E3R1P2` in their member names or directly scanned content?

**Target and risk:** Research context is the primary global Wi-Fi MLR-W09 baseline on HarmonyOS 4.3.0.118(C301E3R1P2); only the public-source archive was read. Offline, read-only archive inspection. No members were extracted to disk, and no code, binary, device, or network operation was used.

**Method:** Re-verified the complete archive against E085's 612,454,394-byte size and SHA-256 before scanning. Opened the outer gzip tar in Python 3.14.4 standard-library `tarfile` stream mode and inspected the first 512 bytes of each regular member for ZIP, gzip, bzip2, xz, tar, and ar signatures. For recognized candidates, scanned one level of ZIP/TAR child names and regular-member contents; decompressed gzip/bzip2/xz single-file payloads once and scanned their bytes; searched ar candidates as raw container bytes. Used case-insensitive ASCII markers in 1 MiB chunks with overlap across chunk boundaries. No nested archive was recursively unpacked.

Limits were 64 MiB compressed input per candidate, 128 MiB per nested regular file, 256 MiB expanded content per candidate container, 3 GiB total scanned bytes, and 300,000 ZIP entries per container. Python 3.14.4 standard library (`hashlib`, `io`, `tarfile`, `zipfile`, `gzip`, `bz2`, `lzma`); macOS 27.2.1.

**Observed:** The outer archive matched E085. The first-level inventory found 763 recognized archive/compressed-payload candidates totaling 211,466,827 bytes: 10 ar, 393 bzip2, 234 gzip, six tar, 20 xz, and 100 ZIP files. All were under `Code_Opensource/external` (747) or `Code_Opensource/vendor` (16); none were under `kernel`. Two additional `.zip`-named members were zero bytes and had no archive signature.

The scan parsed 100 ZIP containers and 287 TAR containers, decompressed 366 single-file payloads, and searched ten ar containers as raw bytes. It scanned 13,106 nested TAR regular members and 44,711 nested ZIP regular members; 57,814 child files were scanned and three were skipped by the 128 MiB per-file cap. The scanner read 872,735,132 nested child/payload bytes plus 575,582 ar-container bytes, 873,310,714 bytes total. No input-size, ZIP-entry-count, total-byte, or parser-error limit was reached.

None of the four selected markers occurred in scanned member names or content. The three skipped members were exFAT test images in `vendor/open_source/exfatprogs`: declared sizes 2,199,023,910,912 bytes, 1,073,741,824 bytes, and 268,435,456 bytes. Their names did not contain any selected marker; their contents were not read.

**Inference:** The scanned first-level nested packages and compressed payloads provide no literal reference to the helper, `kernel.img`, or the exact firmware identifiers. This narrows one packaging-search surface but does not establish that the helper is unused or that Huawei does not package the candidate through generated, indirect, deeper, external, or otherwise uninspected mechanisms.

**Unknown:** Contents of the three oversized test images; references inside containers beyond one level or formats not detected by the selected signatures; the helper's effective arguments and caller; exact source-to-firmware mapping; packaging input; and E107 bootability remain unknown.

**Corrections and limitations:** The first metadata summary exited with a local `TypeError` while sorting root counts; the inventory was rerun with a corrected formatter. An initial scan cap excluded a 48,245,785-byte ZIP and the three oversized exFAT images. The ZIP input bound was raised to 64 MiB and the child-file bound to 128 MiB, and the scan was rerun; the ZIP was then included. The final three skips are only the declared-size-limited exFAT images above. The one-off scanner was not retained. Archive contents were never written to disk or executed.

**Independent review:** A separate GPT-6-luna (max) reviewer independently verified the E085 archive size/SHA and reproduced the candidate format counts, archive/member counts, byte arithmetic, three skipped image sizes, and zero-hit result using an in-memory bounded scan. Its initial ZIP-magic reconstruction was discarded after it omitted raw TAR candidates; the corrected pass matched the recorded counts. It found no privacy, scope, or link issue. No human validation has been recorded.

**Sources:** [E085](2026-12-03-huawei-opensource-archive-comparison.md), [E118](2026-12-04-g008-source-firmware-packaging-screen.md), [E140](2026-12-04-g008-archive-binary-marker-screen.md), and [E143](2026-12-04-g008-helper-callsite-screen.md).

**Next:** Keep the caller relation, exact `.118` source mapping, packaging input, and bootability unresolved. Do not run the helper or bundled tool, assemble a boot image, or send a candidate to the tablet without verified firmware and packaging evidence.
