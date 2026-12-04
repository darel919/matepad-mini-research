import argparse
import json
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath


MAX_ELF_BYTES = 128 * 1024 * 1024
MAX_PROVIDER_FILES = 256
MAX_PROVIDER_BYTES = 512 * 1024 * 1024
ELF_HEADER = struct.Struct("<HHIQQQIHHHHHH")
SECTION_HEADER = struct.Struct("<IIQQQQIIQQ")
ELF_SYMBOL = struct.Struct("<IBBHQQ")
ELF_HALF = struct.Struct("<H")
VERNEED = struct.Struct("<HHIII")
VERNAUX = struct.Struct("<IHHII")
VERDEF = struct.Struct("<HHHHIII")
VERDAUX = struct.Struct("<II")
SHT_STRTAB = 3
SHT_DYNSYM = 11
SHT_NOBITS = 8
SHT_GNU_VERDEF = 0x6FFFFFFD
SHT_GNU_VERNEED = 0x6FFFFFFE
SHT_GNU_VERSYM = 0x6FFFFFFF
SHN_UNDEF = 0
STB_GLOBAL = 1
STB_WEAK = 2
STB_GNU_UNIQUE = 10
STT_FUNC = 2
STV_DEFAULT = 0
STV_PROTECTED = 3
VER_FLG_WEAK = 0x2
VER_NDX_GLOBAL = 1
VERSYM_VERSION = 0x7FFF
VERSYM_HIDDEN = 0x8000
SYMBOL_BINDINGS = {STB_GLOBAL, STB_WEAK, STB_GNU_UNIQUE}
SYMBOL_CLASSIFICATIONS = (
    "exact_symbol_and_version_candidate",
    "name_match_with_unresolved_version",
    "version_mismatch",
    "weak_only_provider_candidate",
    "multiple_ambiguous_provider_candidates",
    "missing_provider",
    "unversioned_import",
    "insufficient_metadata",
)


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
    info: int
    entry_size: int


@dataclass(frozen=True)
class VersionRequirement:
    library: str
    name: str
    hash_value: int
    version_index: int
    flags: int


@dataclass(frozen=True)
class VersionDefinition:
    name: str
    hash_value: int
    version_index: int
    flags: int


@dataclass(frozen=True)
class SymbolVersion:
    state: str
    index: int
    hidden: bool
    name: str | None
    library: str | None
    hash_value: int | None
    flags: int | None


@dataclass(frozen=True)
class DynamicSymbol:
    name: str
    index: int
    symbol_table_index: int
    binding: int
    symbol_type: int
    visibility: int
    section_index: int
    version: SymbolVersion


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
        section = Section(fields[1], fields[4], fields[5], fields[6], fields[7], fields[9])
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
                hash_value, flags, other, name_offset, next_auxiliary = _unpack(
                    VERNAUX,
                    data,
                    auxiliary,
                    content_end,
                    "truncated_version_need_auxiliary",
                )
                name = _string_at(table, name_offset)
                requirements.append(
                    VersionRequirement(
                        library,
                        name,
                        hash_value,
                        other & VERSYM_VERSION,
                        flags,
                    )
                )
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
            version, flags, version_index, auxiliary_count, hash_value, auxiliary_offset, next_record = _unpack(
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
            definitions.append(
                VersionDefinition(
                    primary_name,
                    hash_value,
                    version_index & VERSYM_VERSION,
                    flags,
                )
            )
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


def _symbol_string_at(table, offset):
    if offset == 0:
        return ""
    if offset >= len(table):
        raise ElfVersionAuditError("invalid_dynamic_symbol_name_offset")
    end = table.find(b"\x00", offset)
    if end < 0:
        raise ElfVersionAuditError("unterminated_dynamic_symbol_name")
    return table[offset:end].decode("utf-8", "surrogateescape")


def _version_maps(data, sections):
    requirements_by_index = defaultdict(list)
    for requirement in _version_needs(data, sections):
        requirements_by_index[requirement.version_index].append(requirement)
    definitions_by_index = defaultdict(list)
    for definition in _version_definitions(data, sections):
        definitions_by_index[definition.version_index].append(definition)
    return requirements_by_index, definitions_by_index


def _symbol_version(index_value, undefined, requirements, definitions, has_unlinked_metadata):
    index = index_value & VERSYM_VERSION
    hidden = bool(index_value & VERSYM_HIDDEN)
    if index <= VER_NDX_GLOBAL:
        return SymbolVersion("unversioned", index, hidden, None, None, None, None)
    records = requirements[index] if undefined else definitions[index]
    if len(records) > 1:
        return SymbolVersion("ambiguous", index, hidden, None, None, None, None)
    if not records:
        state = "insufficient" if has_unlinked_metadata else "unresolved"
        return SymbolVersion(state, index, hidden, None, None, None, None)
    record = records[0]
    if undefined:
        return SymbolVersion(
            "required",
            index,
            hidden,
            record.name,
            record.library,
            record.hash_value,
            record.flags,
        )
    return SymbolVersion(
        "defined",
        index,
        hidden,
        record.name,
        None,
        record.hash_value,
        record.flags,
    )


def parse_dynamic_symbols(data):
    sections = _elf_sections(data)
    dynamic_symbol_sections = [
        (index, section)
        for index, section in enumerate(sections)
        if section.section_type == SHT_DYNSYM
    ]
    if not dynamic_symbol_sections:
        raise ElfVersionAuditError("missing_dynamic_symbol_table")
    version_sections = [section for section in sections if section.section_type == SHT_GNU_VERSYM]
    has_version_records = any(
        section.section_type in {SHT_GNU_VERNEED, SHT_GNU_VERDEF}
        for section in sections
    )
    has_unlinked_metadata = has_version_records or bool(version_sections)
    requirements, definitions = _version_maps(data, sections)
    symbols = []
    for table_index, table_section in dynamic_symbol_sections:
        if table_section.entry_size != ELF_SYMBOL.size or table_section.size % ELF_SYMBOL.size:
            raise ElfVersionAuditError("invalid_dynamic_symbol_table_size")
        table = _string_table(data, sections, table_section.link)
        symbol_count = table_section.size // ELF_SYMBOL.size
        matching_versions = [
            section for section in version_sections if section.link == table_index
        ]
        if len(matching_versions) > 1:
            raise ElfVersionAuditError("duplicate_dynamic_symbol_version_table")
        version_values = None
        if matching_versions:
            version_section = matching_versions[0]
            if version_section.entry_size != ELF_HALF.size or version_section.size % ELF_HALF.size:
                raise ElfVersionAuditError("invalid_dynamic_symbol_version_table_size")
            if version_section.size // ELF_HALF.size != symbol_count:
                raise ElfVersionAuditError("dynamic_symbol_version_count_mismatch")
            version_values = [
                _unpack(
                    ELF_HALF,
                    data,
                    version_section.offset + index * ELF_HALF.size,
                    version_section.offset + version_section.size,
                    "truncated_dynamic_symbol_version",
                )[0]
                for index in range(symbol_count)
            ]
        for symbol_index in range(symbol_count):
            offset = table_section.offset + symbol_index * ELF_SYMBOL.size
            name_offset, info, other, section_index, _, _ = _unpack(
                ELF_SYMBOL,
                data,
                offset,
                table_section.offset + table_section.size,
                "truncated_dynamic_symbol",
            )
            if version_values is None:
                version = SymbolVersion(
                    "insufficient" if has_unlinked_metadata else "unversioned",
                    VER_NDX_GLOBAL,
                    False,
                    None,
                    None,
                    None,
                    None,
                )
            else:
                version = _symbol_version(
                    version_values[symbol_index],
                    section_index == SHN_UNDEF,
                    requirements,
                    definitions,
                    has_unlinked_metadata,
                )
            symbols.append(
                DynamicSymbol(
                    _symbol_string_at(table, name_offset),
                    symbol_index,
                    table_index,
                    info >> 4,
                    info & 0xF,
                    other & 0x3,
                    section_index,
                    version,
                )
            )
    return symbols


def sysv_elf_hash(name):
    value = 0
    for character in name.encode("ascii"):
        value = (value << 4) + character
        high = value & 0xF0000000
        if high:
            value ^= high >> 24
        value &= ~high
    return value & 0xFFFFFFFF


def _eligible_import(symbol):
    return (
        symbol.section_index == SHN_UNDEF
        and symbol.binding in SYMBOL_BINDINGS
        and bool(symbol.name)
    )


def _eligible_export(symbol):
    return (
        symbol.section_index != SHN_UNDEF
        and symbol.binding in SYMBOL_BINDINGS
        and symbol.visibility in {STV_DEFAULT, STV_PROTECTED}
        and symbol.version.index != 0
        and bool(symbol.name)
    )


def _candidate_record(library, symbol):
    return {
        "library": library,
        "binding": symbol.binding,
        "symbol_type": symbol.symbol_type,
        "visibility": symbol.visibility,
        "version_state": symbol.version.state,
        "version_name": symbol.version.name,
        "version_hash": symbol.version.hash_value,
        "version_hidden": symbol.version.hidden,
        "version_flags": symbol.version.flags,
    }


def _symbol_version_is_valid(version):
    return (
        version.state == "defined"
        and version.name is not None
        and version.hash_value is not None
        and sysv_elf_hash(version.name) == version.hash_value
    )


def audit_symbol_compatibility(consumer, providers):
    consumer_symbols = parse_dynamic_symbols(consumer)
    imports = [symbol for symbol in consumer_symbols if _eligible_import(symbol)]
    parsed_providers = {}
    provider_errors = {}
    for library, data in providers.items():
        _provider_library_name(library)
        try:
            parsed_providers[library] = parse_dynamic_symbols(data)
        except ElfVersionAuditError as error:
            provider_errors[library] = error.code

    classification_counts = {name: 0 for name in SYMBOL_CLASSIFICATIONS}
    records = []
    required_import_count = 0
    optional_import_count = 0
    for imported in imports:
        version = imported.version
        optional = imported.binding == STB_WEAK or bool(
            version.flags is not None and version.flags & VER_FLG_WEAK
        )
        if optional:
            optional_import_count += 1
        else:
            required_import_count += 1
        candidates = []
        classification = "insufficient_metadata"
        expected_library = version.library
        if version.state == "unversioned":
            classification = "unversioned_import"
            for library, symbols in parsed_providers.items():
                candidates.extend(
                    _candidate_record(library, candidate)
                    for candidate in symbols
                    if candidate.name == imported.name and _eligible_export(candidate)
                )
        elif (
            version.state == "required"
            and version.name is not None
            and version.library is not None
            and version.hash_value is not None
            and sysv_elf_hash(version.name) == version.hash_value
        ):
            if expected_library not in providers:
                classification = "missing_provider"
            elif expected_library in provider_errors:
                classification = "insufficient_metadata"
            else:
                provider_symbols = parsed_providers[expected_library]
                matching_symbols = [
                    candidate
                    for candidate in provider_symbols
                    if candidate.name == imported.name and _eligible_export(candidate)
                ]
                candidates = [
                    _candidate_record(expected_library, candidate)
                    for candidate in matching_symbols
                ]
                exact = [
                    candidate
                    for candidate in matching_symbols
                    if _symbol_version_is_valid(candidate.version)
                    and candidate.version.name == version.name
                    and candidate.version.hash_value == version.hash_value
                ]
                unresolved = [
                    candidate
                    for candidate in matching_symbols
                    if candidate.version.state != "defined"
                    or not _symbol_version_is_valid(candidate.version)
                ]
                mismatched = [
                    candidate
                    for candidate in matching_symbols
                    if _symbol_version_is_valid(candidate.version)
                    and (
                        candidate.version.name != version.name
                        or candidate.version.hash_value != version.hash_value
                    )
                ]
                if len(exact) > 1 or (exact and unresolved):
                    classification = "multiple_ambiguous_provider_candidates"
                elif exact:
                    if all(candidate.binding == STB_WEAK for candidate in exact):
                        classification = "weak_only_provider_candidate"
                    else:
                        classification = "exact_symbol_and_version_candidate"
                elif unresolved and (len(unresolved) > 1 or mismatched):
                    classification = "multiple_ambiguous_provider_candidates"
                elif unresolved:
                    classification = "name_match_with_unresolved_version"
                elif mismatched:
                    classification = "version_mismatch"
                else:
                    classification = "missing_provider"
        elif version.state == "required":
            classification = "insufficient_metadata"
        elif version.state in {"ambiguous", "unresolved", "insufficient"}:
            classification = "insufficient_metadata"

        classification_counts[classification] += 1
        records.append(
            {
                "symbol": imported.name,
                "symbol_index": imported.index,
                "symbol_table_index": imported.symbol_table_index,
                "binding": imported.binding,
                "symbol_type": imported.symbol_type,
                "visibility": imported.visibility,
                "required": not optional,
                "classification": classification,
                "version_state": version.state,
                "version_index": version.index,
                "version_hidden": version.hidden,
                "version_name": version.name,
                "version_library": version.library,
                "version_hash": version.hash_value,
                "version_flags": version.flags,
                "candidates": candidates,
            }
        )

    return {
        "import_count": len(imports),
        "required_import_count": required_import_count,
        "optional_import_count": optional_import_count,
        "classification_counts": classification_counts,
        "provider_errors": provider_errors,
        "imports": records,
        "all_imports_classified": sum(classification_counts.values()) == len(imports),
    }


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


def _provider_elfs(providers_dir):
    try:
        root = Path(providers_dir).resolve(strict=True)
        entries = sorted(root.iterdir(), key=lambda path: path.name)
    except OSError:
        raise ElfVersionAuditError("provider_directory_unreadable") from None
    if not root.is_dir():
        raise ElfVersionAuditError("provider_directory_unreadable")
    providers = {}
    total_bytes = 0
    for candidate in entries:
        if not candidate.name.endswith(".so") and ".so." not in candidate.name:
            continue
        _provider_library_name(candidate.name)
        try:
            if candidate.is_symlink():
                raise ElfVersionAuditError("invalid_provider_path")
            resolved = candidate.resolve(strict=True)
            if not resolved.is_relative_to(root) or not resolved.is_file():
                raise ElfVersionAuditError("invalid_provider_path")
            size = resolved.stat().st_size
        except ElfVersionAuditError:
            raise
        except OSError:
            raise ElfVersionAuditError("invalid_provider_path") from None
        if len(providers) >= MAX_PROVIDER_FILES:
            raise ElfVersionAuditError("too_many_provider_files")
        total_bytes += size
        if total_bytes > MAX_PROVIDER_BYTES:
            raise ElfVersionAuditError("provider_files_too_large")
        providers[candidate.name] = _read_elf(resolved)
    return providers


def main(argv=None):
    parser = argparse.ArgumentParser(prog="elf_version_record_audit")
    parser.add_argument("consumer", help="private consumer ELF file")
    parser.add_argument("providers_dir", help="directory of private provider ELFs")
    parser.add_argument("--symbols", action="store_true")
    args = parser.parse_args(argv)
    try:
        consumer = _read_elf(args.consumer)
        if args.symbols:
            providers = _provider_elfs(args.providers_dir)
            detail = audit_symbol_compatibility(consumer, providers)
            provider_error_counts = defaultdict(int)
            for error_code in detail["provider_errors"].values():
                provider_error_counts[error_code] += 1
            summary = {
                "import_count": detail["import_count"],
                "versioned_import_count": detail["import_count"]
                - detail["classification_counts"]["unversioned_import"],
                "unversioned_import_count": detail["classification_counts"]["unversioned_import"],
                "required_import_count": detail["required_import_count"],
                "optional_import_count": detail["optional_import_count"],
                "classification_counts": detail["classification_counts"],
                "provider_file_count": len(providers),
                "provider_parse_error_counts": dict(sorted(provider_error_counts.items())),
                "all_imports_classified": detail["all_imports_classified"],
            }
        else:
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
