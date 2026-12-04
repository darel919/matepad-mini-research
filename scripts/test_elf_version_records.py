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
    STB_GLOBAL,
    STB_WEAK,
    STT_FUNC,
    STV_DEFAULT,
    audit_version_records,
    audit_symbol_compatibility,
    parse_dynamic_symbols,
    parse_version_needs,
    sysv_elf_hash,
)


def dynamic_symbol(name, binding, section_index, version_index=1, hidden=False, visibility=STV_DEFAULT):
    return {
        "name": name,
        "binding": binding,
        "type": STT_FUNC,
        "visibility": visibility,
        "section_index": section_index,
        "version_index": version_index,
        "hidden": hidden,
    }


def elf_fixture(
    version_needs=(),
    version_definitions=(),
    separate_version_need_auxiliaries=False,
    separate_version_definition_auxiliaries=False,
    dynamic_symbols=None,
    include_versym=True,
):
    string_table = bytearray(b"\x00")
    string_offsets = {"": 0}

    def add_string(value):
        if value not in string_offsets:
            string_offsets[value] = len(string_table)
            string_table.extend(value.encode("ascii") + b"\x00")
        return string_offsets[value]

    need_groups = list(version_needs)
    for library, names in need_groups:
        add_string(library)
        for name, *_ in names:
            add_string(name)
    for name, _ in version_definitions:
        add_string(name)
    if dynamic_symbols is not None:
        for symbol in dynamic_symbols:
            add_string(symbol["name"])
    need_data = bytearray()
    section_count = 4 + (1 + int(include_versym) if dynamic_symbols is not None else 0)
    string_offset = 64 + section_count * 64
    need_section_offset = string_offset + len(string_table)
    if separate_version_need_auxiliaries:
        need_headers = bytearray()
        need_auxiliaries = bytearray()
        header_size = 16 * len(need_groups)
        for group_index, (library, names) in enumerate(need_groups):
            header_offset = group_index * 16
            auxiliary_offset = header_size + len(need_auxiliaries) - header_offset
            next_record = 16 if group_index + 1 < len(need_groups) else 0
            need_headers.extend(struct.pack("<HHIII", 1, len(names), string_offsets[library], auxiliary_offset, next_record))
            for name_index, version in enumerate(names):
                name, hash_value, *flags = version
                next_auxiliary = 16 if name_index + 1 < len(names) else 0
                need_auxiliaries.extend(struct.pack("<IHHII", hash_value, flags[0] if flags else 0, 2 + name_index, string_offsets[name], next_auxiliary))
        need_data.extend(need_headers)
        need_data.extend(need_auxiliaries)
    else:
        for group_index, (library, names) in enumerate(need_groups):
            record_size = 16 + 16 * len(names)
            next_record = record_size if group_index + 1 < len(need_groups) else 0
            need_data.extend(struct.pack("<HHIII", 1, len(names), string_offsets[library], 16, next_record))
            for name_index, version in enumerate(names):
                name, hash_value, *flags = version
                next_auxiliary = 16 if name_index + 1 < len(names) else 0
                need_data.extend(struct.pack("<IHHII", hash_value, flags[0] if flags else 0, 2 + name_index, string_offsets[name], next_auxiliary))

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

    section_offset = 64
    ident = b"\x7fELF" + bytes((2, 1, 1)) + bytes(9)
    header = struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 0, section_offset, 0, 64, 0, 0, 64, section_count, 0)
    section_headers = [bytes(64)]
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_STRTAB, 0, 0, string_offset, len(string_table), 0, 0, 1, 0))
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_GNU_VERNEED, 0, 0, need_section_offset, len(need_data), 1, 0, 4, 0))
    section_headers.append(struct.pack("<IIQQQQIIQQ", 0, SHT_GNU_VERDEF, 0, 0, definition_section_offset, len(definition_data), 1, 0, 4, 0))
    dynamic_symbol_data = bytearray()
    version_symbol_data = bytearray()
    if dynamic_symbols is not None:
        symbol_rows = [
            {"name": "", "binding": 0, "type": 0, "visibility": 0, "section_index": 0, "version_index": 0}
        ] + list(dynamic_symbols)
        for symbol in symbol_rows:
            name_offset = add_string(symbol["name"])
            info = (symbol["binding"] << 4) | symbol["type"]
            dynamic_symbol_data.extend(
                struct.pack(
                    "<IBBHQQ",
                    name_offset,
                    info,
                    symbol["visibility"],
                    symbol["section_index"],
                    0,
                    0,
                )
            )
            version_index = symbol["version_index"] | (0x8000 if symbol.get("hidden", False) else 0)
            version_symbol_data.extend(struct.pack("<H", version_index))
        dynamic_symbol_offset = definition_section_offset + len(definition_data)
        section_headers.append(
            struct.pack(
                "<IIQQQQIIQQ",
                0,
                11,
                0,
                0,
                dynamic_symbol_offset,
                len(dynamic_symbol_data),
                1,
                1,
                8,
                24,
            )
        )
        if include_versym:
            version_symbol_offset = dynamic_symbol_offset + len(dynamic_symbol_data)
            section_headers.append(
                struct.pack(
                    "<IIQQQQIIQQ",
                    0,
                    0x6FFFFFFF,
                    0,
                    0,
                    version_symbol_offset,
                    len(version_symbol_data),
                    4,
                    0,
                    2,
                    2,
                )
            )
    data = (
        ident
        + header
        + b"".join(section_headers)
        + bytes(string_table)
        + bytes(need_data)
        + bytes(definition_data)
        + bytes(dynamic_symbol_data)
        + (bytes(version_symbol_data) if dynamic_symbols is not None and include_versym else b"")
    )
    return data, {"version_needs": need_section_offset}


class ElfVersionRecordTests(unittest.TestCase):
    def test_sysv_hash_matches_a_known_elf_hash_vector(self):
        self.assertEqual(sysv_elf_hash("printf"), 0x077905A6)

    def test_dynamic_symbol_version_index_maps_to_need_label_and_hidden_bit(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2, hidden=True),),
        )

        imported = parse_dynamic_symbols(consumer)[1]

        self.assertEqual(imported.name, "required")
        self.assertEqual(imported.binding, STB_GLOBAL)
        self.assertEqual(imported.symbol_type, STT_FUNC)
        self.assertEqual(imported.visibility, STV_DEFAULT)
        self.assertEqual(imported.version.state, "required")
        self.assertEqual(imported.version.name, version_name)
        self.assertEqual(imported.version.library, "libc.so")
        self.assertTrue(imported.version.hidden)

    def test_exact_symbol_and_version_candidate_is_associated_per_import(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 1, 2, hidden=True),),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["import_count"], 1)
        self.assertEqual(result["classification_counts"]["exact_symbol_and_version_candidate"], 1)
        self.assertTrue(result["all_imports_classified"])
        self.assertTrue(result["imports"][0]["candidates"][0]["version_hidden"])

    def test_weak_import_and_weak_only_provider_are_recorded_as_optional(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name), 2),)),),
            dynamic_symbols=(dynamic_symbol("optional", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(dynamic_symbol("optional", STB_WEAK, 1, 2),),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["optional_import_count"], 1)
        self.assertEqual(result["required_import_count"], 0)
        self.assertEqual(result["classification_counts"]["weak_only_provider_candidate"], 1)
        self.assertFalse(result["imports"][0]["required"])

    def test_weak_binding_makes_an_import_optional(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("optional", STB_WEAK, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(dynamic_symbol("optional", STB_GLOBAL, 1, 2),),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["optional_import_count"], 1)
        self.assertEqual(result["classification_counts"]["exact_symbol_and_version_candidate"], 1)
        self.assertFalse(result["imports"][0]["required"])

    def test_name_match_with_different_version_is_not_an_exact_candidate(self):
        required_name = "LIBC_1"
        provided_name = "LIBC_2"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((required_name, sysv_elf_hash(required_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((provided_name, sysv_elf_hash(provided_name)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 1, 2),),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["classification_counts"]["version_mismatch"], 1)

    def test_defined_local_version_index_is_not_an_export_candidate(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 1, 0),),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["classification_counts"]["missing_provider"], 1)

    def test_unversioned_provider_name_match_is_not_promoted_to_version_match(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 1),),
            include_versym=False,
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["classification_counts"]["name_match_with_unresolved_version"], 1)

    def test_duplicate_exact_symbol_candidates_are_ambiguous(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(
                dynamic_symbol("required", STB_GLOBAL, 1, 2),
                dynamic_symbol("required", STB_GLOBAL, 1, 2),
            ),
        )

        result = audit_symbol_compatibility(consumer, {"libc.so": provider})

        self.assertEqual(result["classification_counts"]["multiple_ambiguous_provider_candidates"], 1)

    def test_missing_provider_unversioned_import_and_missing_index_metadata_are_distinct(self):
        version_name = "LIBC_1"
        versioned, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        unversioned, _ = elf_fixture(
            dynamic_symbols=(dynamic_symbol("plain", STB_GLOBAL, 0, 1),),
        )
        unresolved, _ = elf_fixture(
            dynamic_symbols=(dynamic_symbol("unknown", STB_GLOBAL, 0, 2),),
        )

        missing = audit_symbol_compatibility(versioned, {})
        plain = audit_symbol_compatibility(unversioned, {})
        insufficient = audit_symbol_compatibility(unresolved, {})

        self.assertEqual(missing["classification_counts"]["missing_provider"], 1)
        self.assertEqual(plain["classification_counts"]["unversioned_import"], 1)
        self.assertEqual(insufficient["classification_counts"]["insufficient_metadata"], 1)

    def test_dynamic_symbol_version_table_count_mismatch_is_rejected(self):
        elf, _ = elf_fixture(dynamic_symbols=(dynamic_symbol("plain", STB_GLOBAL, 0),))
        malformed = bytearray(elf)
        struct.pack_into("<Q", malformed, 64 + 5 * 64 + 32, 2)

        with self.assertRaisesRegex(ElfVersionAuditError, "dynamic_symbol_version_count_mismatch"):
            parse_dynamic_symbols(bytes(malformed))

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

    def test_symbol_cli_outputs_only_aggregate_classifications(self):
        version_name = "LIBC_1"
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", ((version_name, sysv_elf_hash(version_name)),)),),
            dynamic_symbols=(dynamic_symbol("private_symbol_name", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=((version_name, sysv_elf_hash(version_name)),),
            dynamic_symbols=(dynamic_symbol("private_symbol_name", STB_GLOBAL, 1, 2),),
        )
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            (provider_dir / "libc.so").write_bytes(provider)
            result = subprocess.run(
                [sys.executable, str(script), "--symbols", str(consumer_path), str(provider_dir)],
                capture_output=True,
                text=True,
                check=False,
            )

        summary = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(summary["import_count"], 1)
        self.assertEqual(summary["versioned_import_count"], 1)
        self.assertEqual(summary["unversioned_import_count"], 0)
        self.assertEqual(summary["classification_counts"]["exact_symbol_and_version_candidate"], 1)
        self.assertTrue(summary["all_imports_classified"])
        self.assertNotIn("private_symbol_name", result.stdout)
        self.assertNotIn(directory, result.stdout)
        self.assertNotIn(directory, result.stderr)

    def test_symbol_cli_rejects_provider_symlink_outside_selected_directory(self):
        consumer, _ = elf_fixture(
            version_needs=(("libc.so", (("LIBC", sysv_elf_hash("LIBC")),)),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 0, 2),),
        )
        provider, _ = elf_fixture(
            version_definitions=(("LIBC", sysv_elf_hash("LIBC")),),
            dynamic_symbols=(dynamic_symbol("required", STB_GLOBAL, 1, 2),),
        )
        script = Path(__file__).parent / "elf_version_records" / "audit.py"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            consumer_path = root / "consumer.elf"
            provider_dir = root / "providers"
            provider_dir.mkdir()
            consumer_path.write_bytes(consumer)
            outside_path = root / "outside.so"
            outside_path.write_bytes(provider)
            (provider_dir / "libc.so").symlink_to(outside_path)
            result = subprocess.run(
                [sys.executable, str(script), "--symbols", str(consumer_path), str(provider_dir)],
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
