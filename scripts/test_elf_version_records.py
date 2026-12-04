import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from elf_version_records.audit import (
    ElfVersionAuditError,
    SHT_GNU_VERDEF,
    SHT_GNU_VERNEED,
    SHT_STRTAB,
    audit_version_records,
    parse_version_needs,
    sysv_elf_hash,
)


def elf_fixture(
    version_needs=(),
    version_definitions=(),
    separate_version_need_auxiliaries=False,
    separate_version_definition_auxiliaries=False,
):
    string_table = bytearray(b"\x00")
    string_offsets = {}

    def add_string(value):
        if value not in string_offsets:
            string_offsets[value] = len(string_table)
            string_table.extend(value.encode("ascii") + b"\x00")
        return string_offsets[value]

    need_groups = list(version_needs)
    for library, names in need_groups:
        add_string(library)
        for name, _ in names:
            add_string(name)
    for name, _ in version_definitions:
        add_string(name)
    need_data = bytearray()
    need_section_offset = 64 + 4 * 64 + len(string_table)
    if separate_version_need_auxiliaries:
        need_headers = bytearray()
        need_auxiliaries = bytearray()
        header_size = 16 * len(need_groups)
        for group_index, (library, names) in enumerate(need_groups):
            header_offset = group_index * 16
            auxiliary_offset = header_size + len(need_auxiliaries) - header_offset
            next_record = 16 if group_index + 1 < len(need_groups) else 0
            need_headers.extend(struct.pack("<HHIII", 1, len(names), string_offsets[library], auxiliary_offset, next_record))
            for name_index, (name, hash_value) in enumerate(names):
                next_auxiliary = 16 if name_index + 1 < len(names) else 0
                need_auxiliaries.extend(struct.pack("<IHHII", hash_value, 0, 2 + name_index, string_offsets[name], next_auxiliary))
        need_data.extend(need_headers)
        need_data.extend(need_auxiliaries)
    else:
        for group_index, (library, names) in enumerate(need_groups):
            record_size = 16 + 16 * len(names)
            next_record = record_size if group_index + 1 < len(need_groups) else 0
            need_data.extend(struct.pack("<HHIII", 1, len(names), string_offsets[library], 16, next_record))
            for name_index, (name, hash_value) in enumerate(names):
                next_auxiliary = 16 if name_index + 1 < len(names) else 0
                need_data.extend(struct.pack("<IHHII", hash_value, 0, 2 + name_index, string_offsets[name], next_auxiliary))

    definition_data = bytearray()
    definition_section_offset = need_section_offset + len(need_data)
    if separate_version_definition_auxiliaries:
        definition_headers = bytearray()
        definition_auxiliaries = bytearray()
        header_size = 20 * len(version_definitions)
        for index, (name, hash_value) in enumerate(version_definitions):
            header_offset = index * 20
            auxiliary_offset = header_size + len(definition_auxiliaries) - header_offset
            next_record = 20 if index + 1 < len(version_definitions) else 0
            definition_headers.extend(struct.pack("<HHHHIII", 1, 0, 2 + index, 1, hash_value, auxiliary_offset, next_record))
            definition_auxiliaries.extend(struct.pack("<II", string_offsets[name], 0))
        definition_data.extend(definition_headers)
        definition_data.extend(definition_auxiliaries)
    else:
        for index, (name, hash_value) in enumerate(version_definitions):
            record_size = 20 + 8
            next_record = record_size if index + 1 < len(version_definitions) else 0
            definition_data.extend(struct.pack("<HHHHIII", 1, 0, 2 + index, 1, hash_value, 20, next_record))
            definition_data.extend(struct.pack("<II", string_offsets[name], 0))

    string_offset = 64 + 4 * 64
    section_offset = 64
    ident = b"\x7fELF" + bytes((2, 1, 1)) + bytes(9)
    header = struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 0, section_offset, 0, 64, 0, 0, 64, 4, 0)
    section_headers = [bytes(64)]
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_STRTAB, 0, 0, string_offset, len(string_table), 0, 0, 1, 0))
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_GNU_VERNEED, 0, 0, need_section_offset, len(need_data), 1, 0, 4, 0))
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_GNU_VERDEF, 0, 0, definition_section_offset, len(definition_data), 1, 0, 4, 0))
    data = ident + header + b"".join(section_headers) + bytes(string_table) + bytes(need_data) + bytes(definition_data)
    return data, {"version_needs": need_section_offset}


class ElfVersionRecordTests(unittest.TestCase):
    def test_sysv_hash_matches_a_known_elf_hash_vector(self):
        self.assertEqual(sysv_elf_hash("printf"), 0x077905A6)

    def test_matching_requirement_and_provider_hashes_are_counted(self):
        names = [("LIBC", sysv_elf_hash("LIBC")), ("LIBC_N", sysv_elf_hash("LIBC_N"))]
        consumer, _ = elf_fixture(version_needs=(("libc.so", names),))
        provider, _ = elf_fixture(version_definitions=tuple(names))

        result = audit_version_records(consumer, {"libc.so": provider})

        self.assertEqual(result["requirement_count"], 2)
        self.assertEqual(result["required_hash_sysv_matches"], 2)
        self.assertEqual(result["provider_hash_matches"], 2)
        self.assertEqual(result["provider_hash_mismatches"], 0)
        self.assertEqual(result["provider_hash_sysv_matches"], 2)
        self.assertTrue(result["all_provider_requirements_have_matching_definition_and_hash"])

    def test_top_level_and_auxiliary_chains_can_be_separate(self):
        label_one = ("LIBC", sysv_elf_hash("LIBC"))
        label_two = ("LIBLOG", sysv_elf_hash("LIBLOG"))
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", (label_one,)), ("liblog.so", (label_two,))),
            separate_version_need_auxiliaries=True,
        )
        provider_one, _ = elf_fixture(version_definitions=(label_one,))
        provider_two, _ = elf_fixture(version_definitions=(label_two,))
        providers = {"libc.so": provider_one, "liblog.so": provider_two}

        result = audit_version_records(consumer, providers)

        self.assertEqual(result["requirement_count"], 2)
        self.assertEqual(result["provider_hash_matches"], 2)
        self.assertTrue(result["all_provider_requirements_have_matching_definition_and_hash"])

    def test_separate_provider_definition_chain_is_followed(self):
        label_one = ("LIBC", sysv_elf_hash("LIBC"))
        label_two = ("LIBC_N", sysv_elf_hash("LIBC_N"))
        consumer, _ = elf_fixture(version_needs=(("libc.so", (label_one, label_two)),))
        provider, _ = elf_fixture(
            version_definitions=(label_one, label_two),
            separate_version_definition_auxiliaries=True,
        )

        result = audit_version_records(consumer, {"libc.so": provider})

        self.assertEqual(result["provider_hash_matches"], 2)
        self.assertTrue(result["all_provider_requirements_have_matching_definition_and_hash"])

    def test_missing_version_definition_is_not_reported_as_a_match(self):
        needs = [("LIBNATIVEWINDOW", sysv_elf_hash("LIBNATIVEWINDOW"))]
        consumer, _ = elf_fixture(version_needs=(("libnativewindow.so", needs),))
        unversioned_provider, _ = elf_fixture()

        result = audit_version_records(consumer, {"libnativewindow.so": unversioned_provider})

        self.assertEqual(result["provider_files_found"], 1)
        self.assertEqual(result["provider_definitions_missing"], 1)
        self.assertEqual(result["provider_hash_matches"], 0)
        self.assertFalse(result["all_provider_requirements_have_matching_definition_and_hash"])

    def test_wrong_provider_hash_is_reported_separately_from_requirement_self_check(self):
        correct = sysv_elf_hash("LIBC")
        consumer, _ = elf_fixture(version_needs=(("libc.so", (("LIBC", correct),)),))
        provider, _ = elf_fixture(version_definitions=(("LIBC", correct ^ 1),))

        result = audit_version_records(consumer, {"libc.so": provider})

        self.assertEqual(result["required_hash_sysv_matches"], 1)
        self.assertEqual(result["provider_hash_mismatches"], 1)
        self.assertEqual(result["provider_hash_sysv_mismatches"], 1)
        self.assertFalse(result["all_provider_requirements_have_matching_definition_and_hash"])

    def test_invalid_auxiliary_chain_is_rejected(self):
        names = [("LIBC", sysv_elf_hash("LIBC")), ("LIBC_N", sysv_elf_hash("LIBC_N"))]
        consumer, offsets = elf_fixture(version_needs=(("libc.so", names),))
        malformed = bytearray(consumer)
        first_auxiliary = offsets["version_needs"] + 16
        struct.pack_into("<I", malformed, first_auxiliary + 12, 0)

        with self.assertRaisesRegex(ElfVersionAuditError, "invalid_version_need_auxiliary_chain"):
            parse_version_needs(bytes(malformed))

    def test_cli_outputs_aggregate_counts_without_private_paths(self):
        names = [("LIBC", sysv_elf_hash("LIBC"))]
        consumer, _ = elf_fixture(version_needs=(("libc.so", names),))
        provider, _ = elf_fixture(version_definitions=tuple(names))
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            (provider_dir / "libc.so").write_bytes(provider)
            result = subprocess.run(
                [sys.executable, str(script), str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["provider_hash_matches"], 1)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)

    def test_cli_rejects_provider_name_path_traversal(self):
        name = "../outside/libc.so"
        consumer, _ = elf_fixture(version_needs=((name, (("LIBC", sysv_elf_hash("LIBC")),)),))
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            result = subprocess.run(
                [sys.executable, str(script), str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid_provider_library_name", result.stderr)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)

    def test_cli_rejects_absolute_provider_name(self):
        name = "/private/outside/libc.so"
        consumer, _ = elf_fixture(version_needs=((name, (("LIBC", sysv_elf_hash("LIBC")),)),))
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            result = subprocess.run(
                [sys.executable, str(script), str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid_provider_library_name", result.stderr)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)

    def test_cli_rejects_windows_drive_relative_provider_name(self):
        name = "C:outside.so"
        consumer, _ = elf_fixture(version_needs=((name, (("LIBC", sysv_elf_hash("LIBC")),)),))
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            result = subprocess.run(
                [sys.executable, str(script), str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid_provider_library_name", result.stderr)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)

    def test_cli_rejects_provider_symlink_outside_selected_directory(self):
        name = "libc.so"
        names = (("LIBC", sysv_elf_hash("LIBC")),)
        consumer, _ = elf_fixture(version_needs=((name, names),))
        external_provider, _ = elf_fixture(version_definitions=names)
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            outside_path = root / "outside.elf"
            consumer_path.write_bytes(consumer)
            outside_path.write_bytes(external_provider)
            (provider_dir / name).symlink_to(outside_path)
            result = subprocess.run(
                [sys.executable, str(script), str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid_provider_path", result.stderr)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)


if __name__ == "__main__":
    unittest.main()
