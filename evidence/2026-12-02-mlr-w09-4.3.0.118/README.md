# Baseline evidence E001

Recorded 2026-12-02 (date of submission, not a verified capture timestamp). Model MLR-W09; firmware 4.3.0.118(C301E3R1P2). Source: owner-supplied ADB transcript. The device was not modified by the documented commands. These are normalized, selected extracts, not a full raw transcript. The original is retained privately.

- `properties.txt`: 46 allowlisted properties, normalized from getprop.
- `partitions.tsv`: 100 observed symlinks, including disk aliases; names are not proof of contents, size or write access.
- `mounts.tsv`: selected mount records; only the first mount option (ro/rw) is retained.
- `hal-inventory.tsv`: 115 declarations parsed from the main vendor VINTF manifest; not an inventory of all fragments or proof of functional hardware.
- `kernel-and-errors.txt`: kernel identity and denied probes.

Main manifest attributes: version=4.0, type=device, target-level=4; SELinux policy declaration 31.0.

The source included serial numbers and account-linked mount metadata; these and other nonessential private data were omitted by selection, not indiscriminate regex redaction. No device image, personal data, or proprietary firmware binary is distributed. Independent reproduction is welcome.
