import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SECTION_HEADER = re.compile(r"^\[([^\]]+)\]$")
ASSIGNMENT = re.compile(r"^([^=]+?)\s*(\+=|=)\s*(.*?)\s*$")
E122_NEEDED = (
    "android.hardware.graphics.common@1.0.so",
    "libion.so",
    "libc++.so",
    "libc_secshared.so",
    "libcutils.so",
    "libutils.so",
    "libutilscallstack.so",
    "libsync.so",
    "libz.so",
    "liblog.so",
    "libnativewindow.so",
    "libbishenggpucompiler_v200.so",
    "libm.so",
    "libc.so",
    "libdl.so",
)
LLNDK_NAMES = frozenset(
    {
        "libsync.so",
        "liblog.so",
        "libnativewindow.so",
        "libm.so",
        "libc.so",
        "libdl.so",
    }
)
VNDK_SP_NAMES = frozenset(
    {
        "android.hardware.graphics.common@1.0.so",
        "libion.so",
        "libc++.so",
        "libcutils.so",
        "libutils.so",
        "libutilscallstack.so",
        "libz.so",
    }
)
LOCAL_VENDOR_NAMES = frozenset({"libc_secshared.so", "libbishenggpucompiler_v200.so"})
VENDOR_TRANSITIVE = {
    "libc_secshared.so": (
        "libc++.so",
        "libc.so",
        "libm.so",
        "libdl.so",
    ),
    "libbishenggpucompiler_v200.so": (
        "liblog.so",
        "libc_secshared.so",
        "libcutils.so",
        "libc++.so",
        "libm.so",
        "libc.so",
        "libdl.so",
    ),
}


class ModelError(ValueError):
    pass


@dataclass(frozen=True)
class NamespaceLink:
    target: str
    shared_libs: frozenset[str] | None

    def allows(self, soname: str) -> bool:
        return self.shared_libs is None or soname in self.shared_libs


@dataclass(frozen=True)
class Namespace:
    name: str
    isolated: bool
    visible: bool
    search_paths: tuple[str, ...]
    permitted_paths: tuple[str, ...]
    links: tuple[NamespaceLink, ...]


@dataclass(frozen=True)
class ElfAbi:
    elf_class: str
    data: str
    machine: str

    def matches(self, other: "ElfAbi") -> bool:
        return (self.elf_class, self.data, self.machine) == (
            other.elf_class,
            other.data,
            other.machine,
        )


@dataclass(frozen=True)
class SymbolCandidate:
    name: str
    namespace: str
    version: str | None = None
    version_hash: int | None = None
    default_version: bool = True
    abi: ElfAbi | None = None


def parse_config(text: str, wanted_section: str) -> dict[str, list[str]]:
    current_section = ""
    values: dict[str, list[str]] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        section_match = SECTION_HEADER.fullmatch(line)
        if section_match:
            current_section = section_match.group(1)
            continue
        if current_section != wanted_section:
            continue
        assignment = ASSIGNMENT.fullmatch(line)
        if not assignment:
            raise ModelError("invalid_config_assignment")
        key, operator, value = assignment.groups()
        key = key.strip()
        if not key or not value:
            raise ModelError("invalid_config_assignment")
        if operator == "=":
            values[key] = [value]
        else:
            values.setdefault(key, []).append(value)
    if not values:
        raise ModelError("config_section_missing")
    return values


def parse_capture(capture: dict, section: str) -> dict[str, list[str]]:
    if capture.get("status") != "captured_filtered_metadata":
        raise ModelError("filtered_capture_required")
    settings = capture.get("selected_settings", {}).get(section)
    if not isinstance(settings, dict):
        raise ModelError("config_section_missing")
    values: dict[str, list[str]] = {}
    for key, operations in settings.items():
        if not isinstance(key, str) or not isinstance(operations, list):
            raise ModelError("invalid_filtered_capture")
        for item in operations:
            if not isinstance(item, dict) or not isinstance(item.get("value"), str):
                raise ModelError("invalid_filtered_capture")
            operation = item.get("operation")
            if operation == "set":
                values[key] = [item["value"]]
            elif operation == "append":
                values.setdefault(key, []).append(item["value"])
            else:
                raise ModelError("invalid_filtered_capture")
    return values


def split_values(values: dict[str, list[str]], key: str, separator: str) -> tuple[str, ...]:
    return tuple(
        item.strip()
        for value in values.get(key, [])
        for item in value.split(separator)
        if item.strip()
    )


def bool_value(values: dict[str, list[str]], key: str, default: bool = False) -> bool:
    raw = values.get(key, ["true" if default else "false"])[-1].lower()
    if raw not in {"true", "false"}:
        raise ModelError("invalid_boolean_property")
    return raw == "true"


def namespace_from_values(values: dict[str, list[str]], name: str) -> Namespace:
    prefix = f"namespace.{name}."
    links = []
    for target in split_values(values, prefix + "links", ","):
        allow_all_key = prefix + f"link.{target}.allow_all_shared_libs"
        shared_libs_key = prefix + f"link.{target}.shared_libs"
        allow_all = bool_value(values, allow_all_key)
        shared_libs = frozenset(split_values(values, shared_libs_key, ":"))
        if allow_all and shared_libs:
            raise ModelError("conflicting_link_filters")
        links.append(NamespaceLink(target, None if allow_all else shared_libs))
    return Namespace(
        name=name,
        isolated=bool_value(values, prefix + "isolated"),
        visible=bool_value(values, prefix + "visible"),
        search_paths=split_values(values, prefix + "search.paths", ":"),
        permitted_paths=split_values(values, prefix + "permitted.paths", ":"),
        links=tuple(links),
    )


def expand_library_path(path: str, bitness: int) -> str:
    if bitness not in {32, 64}:
        raise ModelError("unsupported_bitness")
    directory = "lib64" if bitness == 64 else "lib"
    return path.replace("${LIB}", directory)


def path_admission(namespace: Namespace, path: str, bitness: int = 64) -> str:
    if not path.startswith("/") or ".." in Path(path).parts:
        return "invalid_path"
    if not namespace.isolated:
        return "allowed_unisolated"
    parent = str(Path(path).parent)
    search = tuple(expand_library_path(item, bitness) for item in namespace.search_paths)
    if parent in search:
        return "allowed_search_path"
    permitted = tuple(expand_library_path(item, bitness).rstrip("/") for item in namespace.permitted_paths)
    if any(parent == base or parent.startswith(base + "/") for base in permitted):
        return "allowed_permitted_path"
    return "blocked_by_isolation"


def linked_admission(
    source: Namespace,
    target: Namespace,
    soname: str,
    provider_path: str | None = None,
    bitness: int = 64,
) -> str:
    link = next((item for item in source.links if item.target == target.name), None)
    if link is None:
        return "namespace_link_missing"
    if not link.allows(soname):
        return "shared_library_filter_blocked"
    if provider_path is not None:
        path_result = path_admission(target, provider_path, bitness)
        if path_result.startswith("blocked") or path_result == "invalid_path":
            return "target_namespace_path_blocked"
        return "allowed_by_namespace_link_and_target_path"
    return "name_allowed_by_namespace_link"


def ordered_library_namespaces(source: Namespace, soname: str) -> tuple[str, ...]:
    return tuple(link.target for link in source.links if link.allows(soname))


def resolve_symbol(
    name: str,
    binding: str,
    candidates: Iterable[SymbolCandidate],
    required_version: str | None = None,
    required_hash: int | None = None,
    importer_abi: ElfAbi | None = None,
) -> dict[str, str | None]:
    for candidate in candidates:
        if candidate.name != name:
            continue
        if importer_abi is not None and candidate.abi is not None and not importer_abi.matches(candidate.abi):
            continue
        if required_version is not None:
            if candidate.version != required_version:
                continue
            if required_hash is not None and candidate.version_hash != required_hash:
                continue
        elif candidate.version is not None and not candidate.default_version:
            continue
        return {"status": "resolved", "namespace": candidate.namespace}
    if binding == "WEAK":
        return {"status": "unresolved_weak_allowed", "namespace": None}
    if binding != "GLOBAL":
        raise ModelError("unsupported_symbol_binding")
    return {"status": "unresolved_strong_error", "namespace": None}


def links_for_candidate() -> tuple[NamespaceLink, ...]:
    return (
        NamespaceLink("rs", frozenset()),
        NamespaceLink("default", LLNDK_NAMES),
        NamespaceLink("vndk", VNDK_SP_NAMES),
        NamespaceLink("com_android_neuralnetworks", frozenset()),
    )


def candidate_namespaces() -> dict[str, Namespace]:
    return {
        "sphal": Namespace(
            "sphal",
            True,
            True,
            (
                "/odm/${LIB}",
                "/vendor/${LIB}",
                "/vendor/${LIB}/egl",
                "/vendor/${LIB}/hw",
            ),
            ("/odm/${LIB}", "/vendor/${LIB}", "/system/vendor/${LIB}"),
            links_for_candidate(),
        ),
        "default": Namespace("default", True, True, ("/system/${LIB}",), (), ()),
        "vndk": Namespace(
            "vndk",
            True,
            True,
            (
                "/odm/${LIB}/vndk-sp",
                "/vendor/${LIB}/vndk-sp",
                "/apex/com.android.vndk.v31/${LIB}",
                "/odm/${LIB}",
                "/vendor/${LIB}",
            ),
            (),
            (),
        ),
    }


def classification(soname: str) -> tuple[str, str, str | None]:
    if soname in LLNDK_NAMES:
        return "LLNDK", "default", None
    if soname in VNDK_SP_NAMES:
        return "VNDK-SP", "vndk", None
    if soname in LOCAL_VENDOR_NAMES:
        return "vendor-local", "sphal", f"/vendor/lib64/{soname}"
    raise ModelError("unclassified_dependency")


def route(
    namespace_map: dict[str, Namespace],
    soname: str,
    candidate_provider_path: str | None = None,
) -> str:
    source = namespace_map["sphal"]
    category, target_name, provider_path = classification(soname)
    target = namespace_map[target_name]
    if target_name == source.name:
        if provider_path is None:
            return "local_path_unknown"
        return path_admission(source, provider_path)
    if candidate_provider_path is not None:
        provider_path = candidate_provider_path
    return linked_admission(source, target, soname, provider_path)


def dependency_records(stock: dict[str, Namespace], candidate: dict[str, Namespace]) -> list[dict]:
    records = []
    for soname in E122_NEEDED:
        category, target, path = classification(soname)
        stock_route = route(stock, soname)
        candidate_provider_path = (
            "/system/lib64/libnativewindow.so" if soname == "libnativewindow.so" else None
        )
        candidate_route = route(candidate, soname, candidate_provider_path)
        if soname in LOCAL_VENDOR_NAMES:
            stock_presence = "observed_present_on_target"
            candidate_image_presence = "vendor_partition_outside_system_image"
        else:
            stock_presence = "not_checked"
            candidate_image_presence = (
                "observed_present_in_app_testing_image"
                if soname == "libnativewindow.so"
                else "not_checked_in_app_testing_image"
            )
        records.append(
            {
                "soname": soname,
                "class": category,
                "sp_hal_contract_class": (
                    "outside_LLNDK_and_VNDK_SP_inventories"
                    if category == "vendor-local"
                    else category
                ),
                "route_namespace": target,
                "stock_provider_path_observed": path,
                "candidate_provider_path_observed": candidate_provider_path,
                "stock_policy": stock_route,
                "candidate_policy": candidate_route,
                "stock_target_file_presence": stock_presence,
                "aosp_app_testing_system_image_presence": candidate_image_presence,
            }
        )
    return records


def capture_report(capture: dict) -> dict:
    if capture.get("section_names") is None or "system" not in capture["section_names"]:
        raise ModelError("system_section_not_captured")
    stock_values = parse_capture(capture, "system")
    stock = {
        name: namespace_from_values(stock_values, name)
        for name in ("default", "sphal", "vndk", "rs")
    }
    candidate = candidate_namespaces()
    stock_sphal = stock["sphal"]
    candidate_sphal = candidate["sphal"]
    dependency_rows = dependency_records(stock, candidate)
    return {
        "schema_version": 1,
        "capture": {
            "date": capture.get("capture_date"),
            "filtered_config_sha256": capture.get("raw_sha256"),
            "section": "system",
            "exact_generated_candidate_config": False,
        },
        "namespace_comparison": {
            "stock_sphal": {
                "isolated": stock_sphal.isolated,
                "visible": stock_sphal.visible,
                "search_paths": list(stock_sphal.search_paths),
                "permitted_paths": list(stock_sphal.permitted_paths),
                "links": [item.target for item in stock_sphal.links],
            },
            "candidate_android12_source_model": {
                "isolated": candidate_sphal.isolated,
                "visible": candidate_sphal.visible,
                "search_paths": list(candidate_sphal.search_paths),
                "permitted_paths": list(candidate_sphal.permitted_paths),
                "links": [item.target for item in candidate_sphal.links],
                "source_commit": "f64a744a148895c0fbc824f717785e0d68d560b9",
            },
            "shared_sphal_properties_match": (
                stock_sphal.isolated == candidate_sphal.isolated
                and stock_sphal.visible == candidate_sphal.visible
                and stock_sphal.search_paths == candidate_sphal.search_paths
                and stock_sphal.permitted_paths == candidate_sphal.permitted_paths
                and tuple(item.target for item in stock_sphal.links)
                == tuple(item.target for item in candidate_sphal.links)
            ),
            "stock_default_first_search_path": (
                stock["default"].search_paths[0] if stock["default"].search_paths else None
            ),
            "stock_default_search_path_count": len(stock["default"].search_paths),
            "stock_vndk_search_paths": list(stock["vndk"].search_paths),
            "candidate_android12_system_default_first_path": "/system/${LIB}",
            "candidate_android12_vndk_search_paths": list(candidate["vndk"].search_paths),
            "stock_vndk_paths_match_source_model": (
                stock["vndk"].search_paths == candidate["vndk"].search_paths
            ),
            "stock_default_search_begins_with_system_path": (
                bool(stock["default"].search_paths)
                and stock["default"].search_paths[0] == "/system/${LIB}"
            ),
        },
        "dependency_graph": {
            "root": "libGLES_v200.so",
            "root_namespace": "sphal",
            "direct_edges": dependency_rows,
            "transitive_edges": [
                {"source": source, "target": target}
                for source, targets in VENDOR_TRANSITIVE.items()
                for target in targets
            ],
            "all_transitive_targets_in_direct_set": all(
                target in E122_NEEDED
                for targets in VENDOR_TRANSITIVE.values()
                for target in targets
            ),
        },
        "abi_and_symbols": {
            "gles_elf": {"class": "ELF64", "data": "little-endian", "machine": "AArch64"},
            "candidate_libnativewindow_elf": {
                "class": "ELF64",
                "data": "little-endian",
                "machine": "AArch64",
                "source": "E161 official aosp_arm64-exp system image",
                "same_abi_as_gles": True,
            },
            "gles_undefined_imports": 270,
            "gles_strong_imports": 270,
            "gles_weak_imports": 0,
            "e162_static_versioned_candidates": 118,
            "e162_static_unversioned_candidates": 152,
            "symbol_lookup_model": "ordered namespace/provider candidates; exact version label/hash when required; strong unresolved is an error; unresolved weak is allowed with relocation-type-specific handling",
        },
        "dynamic_loading": {
            "gles_imports": ["dlopen", "dlsym"],
            "android_dlopen_ext_imported": False,
            "android_get_exported_namespace_imported": False,
            "literal_dynamic_library_targets": "unresolved",
        },
        "limits": [
            "The candidate profile is derived from pinned Android 12 linkerconfig source and VNDK inventories, not an exact boot-generated ld.config.txt.",
            "Only libnativewindow.so was confirmed in the app-testing system image; other candidate system provider files were not checked here.",
            "Namespace admission is policy eligibility, not file presence, loaded-object order, successful relocation, or runtime behavior.",
            "The model does not emulate all Bionic symbol lookup scopes, constructors, dlopen arguments, or process-specific namespace creation.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(prog="linker-namespace-model")
    parser.add_argument("filtered_capture", help="private allowlisted linker-config capture JSON")
    args = parser.parse_args()
    try:
        capture = json.loads(Path(args.filtered_capture).read_text(encoding="utf-8"))
        report = capture_report(capture)
    except (OSError, UnicodeError, json.JSONDecodeError, ModelError):
        print(json.dumps({"schema_version": 1, "error": "capture_or_model_invalid"}, sort_keys=True))
        return 2
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
