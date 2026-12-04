import argparse
import json
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath


MAX_ELF_BYTES = 128 * 1024 * 1024
ELF_HEADER = struct.Struct("<HHIQQQIHHHHHH")
SECTION_HEADER = struct.Struct("<IIQQQQIIQQ")
VERNEED = struct.Struct("<HHIII")
VERNAUX = struct.Struct("<IHHII")
VERDEF = struct.Struct("<HHHHIII")
VERDAUX = struct.Struct("<II")
SHT_STRTAB = 3
SHT_NOBITS = 8
SHT_GNU_VERDEF = 0x6FFFFFFD
SHT_GNU_VERNEED = 0x6FFFFFFE


class ElfVersionAuditError(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Section:
    section_type: int
    offset: int
    size: int
    link: int


@dataclass(frozen=True)
class VersionRequirement:
    library: str
    name: str
    hash_value: int


@dataclass(frozen=True)
class VersionDefinition:
    name: str
    hash_value: int


def _unpack(record, data, offset, limit, code):
    if offset < 0 or offset + record.size > limit or limit > len(data):
        raise ElfVersionAuditError(code)
    try:
        return record.unpack_from(data, offset)
    except struct.error:
        raise ElfVersionAuditError(code) from None


def _elf_sections(data):
    if len(data) < 64 or data[:4] != b"\x7fELF":
        raise ElfVersionAuditError("invalid_elf_header")
    if data[4:6] != b"\x02\x01" or data[6] != 1:
        raise ElfVersionAuditError("unsupported_elf_format")
    header = _unpack(ELF_HEADER, data, 16, 64, "invalid_elf_header")
    if header[7] < 64 or header[10] < SECTION_HEADER.size:
        raise ElfVersionAuditError("invalid_section_header_size")
    section_offset = header[5]
    section_entry_size = header[10]
    section_count = header[11]
    if section_count == 0 or section_count == 0xFFFF:
        raise ElfVersionAuditError("unsupported_extended_section_count")
    if section_offset < 64 or section_offset + section_entry_size * section_count > len(data):
        raise ElfVersionAuditError("invalid_section_table")
    sections = []
    for index in range(section_count):
        offset = section_offset + index * section_entry_size
        fields = _unpack(SECTION_HEADER, data, offset, len(data), "invalid_section_table")
        section = Section(fields[1], fields[4], fields[5], fields[6])
        if section.section_type != SHT_NOBITS and section.offset + section.size > len(data):
            raise ElfVersionAuditError("section_out_of_bounds")
        sections.append(section)
    return sections


def _string_table(data, sections, section_index):
    if section_index >= len(sections):
        raise ElfVersionAuditError("invalid_string_table_link")
    section = sections[section_index]
    if section.section_type != SHT_STRTAB:
        raise ElfVersionAuditError("linked_section_is_not_string_table")
    return data[section.offset : section.offset + section.size]


def _string_at(table, offset):
    if offset <= 0 or offset >= len(table):
        raise ElfVersionAuditError("invalid_string_offset")
    end = table.find(b"\x00", offset)
    if end < 0:
        raise ElfVersionAuditError("unterminated_string")
    try:
        value = table[offset:end].decode("ascii")
    except UnicodeDecodeError:
        raise ElfVersionAuditError("non_ascii_version_name") from None
    if not value:
        raise ElfVersionAuditError("empty_version_name")
    return value


def _provider_library_name(value):
    windows_path = PureWindowsPath(value)
    if (
        value in {"", ".", ".."}
        or "/" in value
        or "\\" in value
        or Path(value).is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
    ):
        raise ElfVersionAuditError("invalid_provider_library_name")
    return value


def _version_needs(data, sections):
    requirements = []
    for section in sections:
        if section.section_type != SHT_GNU_VERNEED:
            continue
        content_end = section.offset + section.size
        table = _string_table(data, sections, section.link)
        cursor = section.offset
        visited_records = set()
        while cursor < content_end:
            if cursor in visited_records:
                raise ElfVersionAuditError("cyclic_version_need_chain")
            visited_records.add(cursor)
            version, auxiliary_count, library_offset, auxiliary_offset, next_record = _unpack(
                VERNEED,
                data,
                cursor,
                content_end,
                "truncated_version_need",
            )
            if version != 1 or auxiliary_count == 0 or auxiliary_offset < VERNEED.size:
                raise ElfVersionAuditError("invalid_version_need")
            library = _provider_library_name(_string_at(table, library_offset))
            auxiliary = cursor + auxiliary_offset
            visited_auxiliaries = set()
            for index in range(auxiliary_count):
                if auxiliary in visited_auxiliaries:
                    raise ElfVersionAuditError("cyclic_version_need_auxiliary_chain")
                visited_auxiliaries.add(auxiliary)
                hash_value, _, _, name_offset, next_auxiliary = _unpack(
                    VERNAUX,
                    data,
                    auxiliary,
                    content_end,
                    "truncated_version_need_auxiliary",
                )
                name = _string_at(table, name_offset)
                requirements.append(VersionRequirement(library, name, hash_value))
                if index + 1 < auxiliary_count:
                    if next_auxiliary < VERNAUX.size:
                        raise ElfVersionAuditError("invalid_version_need_auxiliary_chain")
                    auxiliary += next_auxiliary
                elif next_auxiliary != 0:
                    raise ElfVersionAuditError("invalid_terminal_version_need_auxiliary")
            if next_record == 0:
                break
            if next_record < VERNEED.size or cursor + next_record + VERNEED.size > content_end:
                raise ElfVersionAuditError("invalid_version_need_chain")
            cursor += next_record
    return requirements


def _version_definitions(data, sections):
    definitions = []
    for section in sections:
        if section.section_type != SHT_GNU_VERDEF:
            continue
        content_end = section.offset + section.size
        table = _string_table(data, sections, section.link)
        cursor = section.offset
        visited_records = set()
        while cursor < content_end:
            if cursor in visited_records:
                raise ElfVersionAuditError("cyclic_version_definition_chain")
            visited_records.add(cursor)
            version, _, _, auxiliary_count, hash_value, auxiliary_offset, next_record = _unpack(
                VERDEF,
                data,
                cursor,
                content_end,
                "truncated_version_definition",
            )
            if version != 1 or auxiliary_count == 0 or auxiliary_offset < VERDEF.size:
                raise ElfVersionAuditError("invalid_version_definition")
            auxiliary = cursor + auxiliary_offset
            primary_name = None
            visited_auxiliaries = set()
            for index in range(auxiliary_count):
                if auxiliary in visited_auxiliaries:
                    raise ElfVersionAuditError("cyclic_version_definition_auxiliary_chain")
                visited_auxiliaries.add(auxiliary)
                name_offset, next_auxiliary = _unpack(
                    VERDAUX,
                    data,
                    auxiliary,
                    content_end,
                    "truncated_version_definition_auxiliary",
                )
                name = _string_at(table, name_offset)
                if index == 0:
                    primary_name = name
                if index + 1 < auxiliary_count:
                    if next_auxiliary < VERDAUX.size:
                        raise ElfVersionAuditError("invalid_version_definition_auxiliary_chain")
                    auxiliary += next_auxiliary
                elif next_auxiliary != 0:
                    raise ElfVersionAuditError("invalid_terminal_version_definition_auxiliary")
            definitions.append(VersionDefinition(primary_name, hash_value))
            if next_record == 0:
                break
            if next_record < VERDEF.size or cursor + next_record + VERDEF.size > content_end:
                raise ElfVersionAuditError("invalid_version_definition_chain")
            cursor += next_record
    return definitions


def parse_version_needs(data):
    sections = _elf_sections(data)
    return _version_needs(data, sections)


def parse_version_definitions(data):
    sections = _elf_sections(data)
    return _version_definitions(data, sections)


def sysv_elf_hash(name):
    value = 0
    for character in name.encode("ascii"):
        value = (value << 4) + character
        high = value & 0xF0000000
        if high:
            value ^= high >> 24
        value &= ~high
    return value & 0xFFFFFFFF


def audit_version_records(consumer, providers):
    requirements = parse_version_needs(consumer)
    definitions = {library: parse_version_definitions(data) for library, data in providers.items()}
    definitions_by_library_and_name = defaultdict(list)
    for library, library_definitions in definitions.items():
        for definition in library_definitions:
            definitions_by_library_and_name[library, definition.name].append(definition)

    library_counts = defaultdict(lambda: {
        "requirement_count": 0,
        "required_hash_sysv_matches": 0,
        "required_hash_sysv_mismatches": 0,
        "provider_definitions_found": 0,
        "provider_hash_matches": 0,
        "provider_hash_mismatches": 0,
        "provider_definitions_missing": 0,
        "provider_file_missing": 0,
        "provider_definition_ambiguous": 0,
    })
    total = {
        "requirement_count": len(requirements),
        "required_hash_sysv_matches": 0,
        "required_hash_sysv_mismatches": 0,
        "provider_definitions_found": 0,
        "provider_hash_matches": 0,
        "provider_hash_mismatches": 0,
        "provider_definitions_missing": 0,
        "provider_file_missing": 0,
        "provider_definition_ambiguous": 0,
        "provider_hash_sysv_matches": 0,
        "provider_hash_sysv_mismatches": 0,
    }

    for requirement in requirements:
        counts = library_counts[requirement.library]
        counts["requirement_count"] += 1
        if sysv_elf_hash(requirement.name) == requirement.hash_value:
            counts["required_hash_sysv_matches"] += 1
            total["required_hash_sysv_matches"] += 1
        else:
            counts["required_hash_sysv_mismatches"] += 1
            total["required_hash_sysv_mismatches"] += 1
        if requirement.library not in providers:
            counts["provider_file_missing"] += 1
            total["provider_file_missing"] += 1
            continue
        matches = definitions_by_library_and_name[requirement.library, requirement.name]
        if not matches:
            counts["provider_definitions_missing"] += 1
            total["provider_definitions_missing"] += 1
            continue
        if len(matches) != 1:
            counts["provider_definition_ambiguous"] += 1
            total["provider_definition_ambiguous"] += 1
            continue
        definition = matches[0]
        counts["provider_definitions_found"] += 1
        total["provider_definitions_found"] += 1
        if definition.hash_value == requirement.hash_value:
            counts["provider_hash_matches"] += 1
            total["provider_hash_matches"] += 1
        else:
            counts["provider_hash_mismatches"] += 1
            total["provider_hash_mismatches"] += 1
        if sysv_elf_hash(definition.name) == definition.hash_value:
            total["provider_hash_sysv_matches"] += 1
        else:
            total["provider_hash_sysv_mismatches"] += 1

    total["providers"] = [
        {"library": library, **library_counts[library]}
        for library in sorted(library_counts)
    ]
    total["provider_files_found"] = sum(
        1 for library in library_counts if library in providers
    )
    total["all_required_hashes_match_sysv"] = total["required_hash_sysv_mismatches"] == 0
    total["all_available_provider_hashes_match_sysv"] = total["provider_hash_sysv_mismatches"] == 0
    total["all_provider_requirements_have_matching_definition_and_hash"] = (
        total["provider_hash_mismatches"] == 0
        and total["provider_definitions_missing"] == 0
        and total["provider_file_missing"] == 0
        and total["provider_definition_ambiguous"] == 0
    )
    return total


def _read_elf(path):
    try:
        with Path(path).open("rb") as source:
            data = source.read(MAX_ELF_BYTES + 1)
    except OSError:
        raise ElfVersionAuditError("input_unreadable") from None
    if len(data) > MAX_ELF_BYTES:
        raise ElfVersionAuditError("input_too_large")
    return data


def _provider_file(providers_dir, library):
    try:
        root = Path(providers_dir).resolve(strict=True)
    except OSError:
        raise ElfVersionAuditError("provider_directory_unreadable") from None
    if not root.is_dir():
        raise ElfVersionAuditError("provider_directory_unreadable")
    candidate = root / _provider_library_name(library)
    try:
        resolved = candidate.resolve(strict=True)
    except FileNotFoundError:
        return None
    except OSError:
        raise ElfVersionAuditError("invalid_provider_path") from None
    if not resolved.is_relative_to(root):
        raise ElfVersionAuditError("invalid_provider_path")
    if not resolved.is_file():
        return None
    return resolved


def main(argv=None):
    parser = argparse.ArgumentParser(prog="elf_version_record_audit")
    parser.add_argument("consumer", help="private ELF file containing .gnu.version_r")
    parser.add_argument("providers_dir", help="directory of private provider ELFs named by DT_NEEDED")
    args = parser.parse_args(argv)
    try:
        consumer = _read_elf(args.consumer)
        requirements = parse_version_needs(consumer)
        provider_names = sorted({requirement.library for requirement in requirements})
        providers = {}
        for library in provider_names:
            candidate = _provider_file(args.providers_dir, library)
            if candidate is not None:
                providers[library] = _read_elf(candidate)
        summary = audit_version_records(consumer, providers)
    except ElfVersionAuditError as error:
        print(f"ELF version audit stopped: {error.code}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
