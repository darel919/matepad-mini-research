import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from collect_readonly import parse_vintf


MAX_INPUT_BYTES = 16 * 1024 * 1024
ROOT_FIELDS = ("root_tag", "root_type", "root_version", "root_level")
INTERFACE_FIELDS = ("package", "version", "format", "optional", "interface", "instance_kind", "instance")


class VintfInputError(Exception):
    pass


def load_vintf(path):
    try:
        with Path(path).open("rb") as source:
            content = source.read(MAX_INPUT_BYTES + 1)
    except OSError:
        raise VintfInputError("input_unreadable") from None
    if len(content) > MAX_INPUT_BYTES:
        raise VintfInputError("input_too_large")
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        raise VintfInputError("invalid_xml") from None
    if root.tag.rsplit("}", 1)[-1] not in {"manifest", "compatibility-matrix"}:
        raise VintfInputError("root_is_not_vintf_document")
    return parse_vintf(content)


def interface_key(item):
    return tuple(item[field] for field in INTERFACE_FIELDS)


def compare_summaries(left, right):
    left_interfaces = {interface_key(item): item for item in left["interfaces"]}
    right_interfaces = {interface_key(item): item for item in right["interfaces"]}
    left_keys = set(left_interfaces)
    right_keys = set(right_interfaces)
    root_differences = [
        {"field": field, "left": left[field], "right": right[field]}
        for field in ROOT_FIELDS
        if left[field] != right[field]
    ]
    return {
        "schema_version": 1,
        "comparison_scope": "Unique normalized HAL tuple-set comparison, including optionality; repeated identical tuples collapse. It reports declaration differences and does not evaluate libvintf compatibility.",
        "left": {
            "root": {field: left[field] for field in ROOT_FIELDS},
            "interface_count": len(left_keys),
        },
        "right": {
            "root": {field: right[field] for field in ROOT_FIELDS},
            "interface_count": len(right_keys),
        },
        "root_metadata_differences": root_differences,
        "interfaces": {
            "shared_count": len(left_keys & right_keys),
            "tuple_set_equal": left_keys == right_keys,
            "left_only": [left_interfaces[key] for key in sorted(left_keys - right_keys)],
            "right_only": [right_interfaces[key] for key in sorted(right_keys - left_keys)],
        },
    }


def parse_arguments():
    parser = argparse.ArgumentParser(prog="compare_vintf")
    parser.add_argument("left", help="path to the first VINTF manifest or matrix XML")
    parser.add_argument("right", help="path to the second VINTF manifest or matrix XML")
    return parser.parse_args()


def main():
    args = parse_arguments()
    try:
        left = load_vintf(args.left)
        right = load_vintf(args.right)
    except VintfInputError as error:
        print(f"VINTF comparison stopped: {error}", file=sys.stderr)
        return 2
    result = compare_summaries(left, right)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
