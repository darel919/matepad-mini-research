import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

from validate_evidence_links import markdown_files, visible_markdown


EVIDENCE_ID = re.compile(r"\bE[0-9]{3}\b")
EVIDENCE_RANGE = re.compile(r"\b(E[0-9]{3})\s*[-–—]\s*(E[0-9]{3})\b")
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|$)", re.DOTALL)
MARKDOWN_HEADING = re.compile(r"^ {0,3}#(?:[ \t]|$)")
JOURNAL_ENTRY = re.compile(r"\bEntry[ \t]+([0-9]{1,3})\b")


def mask_html_comment(match):
    return "".join("\n" if char == "\n" else " " for char in match.group())


def non_code_markdown(markdown):
    return HTML_COMMENT.sub(mask_html_comment, visible_markdown(markdown))


def has_symlinked_path(root, path):
    current = root
    for part in path.relative_to(root).parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def document_texts(root, files):
    documents = []
    for path in files:
        if has_symlinked_path(root, path):
            continue
        relative = path.relative_to(root).as_posix()
        markdown = path.read_text(encoding="utf-8")
        documents.append((relative, non_code_markdown(markdown)))
    return documents


def record_definitions(documents):
    evidence_records = defaultdict(list)
    journal_records = defaultdict(list)
    for relative, visible in documents:
        lines = visible.splitlines()
        scope = Path(relative).parts[0]
        if scope == "evidence":
            for line_number, line in enumerate(lines, 1):
                if MARKDOWN_HEADING.match(line):
                    match = EVIDENCE_ID.search(line)
                    if match:
                        evidence_records[match.group()].append((relative, line_number))
                    break
        elif scope == "journal":
            for line_number, line in enumerate(lines, 1):
                if not MARKDOWN_HEADING.match(line):
                    continue
                match = JOURNAL_ENTRY.search(line)
                if match:
                    record_id = f"E{int(match.group(1)):03d}"
                    journal_records[record_id].append((relative, line_number))
    return evidence_records, journal_records


def document_references(documents):
    references = defaultdict(list)
    issues = []
    for relative, visible in documents:
        for line_number, line in enumerate(visible.splitlines(), 1):
            line_ids = set(EVIDENCE_ID.findall(line))
            for match in EVIDENCE_RANGE.finditer(line):
                start_id, end_id = match.groups()
                start = int(start_id[1:])
                end = int(end_id[1:])
                if start > end:
                    issues.append(
                        f"{relative}:{line_number}: descending evidence ID range: "
                        f"{start_id}-{end_id}"
                    )
                    continue
                line_ids.update(f"E{number:03d}" for number in range(start, end + 1))
            for record_id in line_ids:
                references[record_id].append((relative, line_number))
    return references, issues


def validate_evidence_references(root):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("repository root is not a directory")
    files = markdown_files(root)
    documents = document_texts(root, files)
    evidence_records, journal_records = record_definitions(documents)
    references, issues = document_references(documents)
    canonical_records = dict(journal_records)
    canonical_records.update(evidence_records)

    duplicate_records = {
        record_id: locations
        for record_id, locations in evidence_records.items()
        if len(locations) > 1
    }
    duplicate_records.update({
        record_id: locations
        for record_id, locations in journal_records.items()
        if record_id not in evidence_records and len(locations) > 1
    })
    for record_id, locations in sorted(duplicate_records.items()):
        rendered_locations = ", ".join(f"{path}:{line}" for path, line in locations)
        issues.append(
            f"duplicate evidence record {record_id}: {rendered_locations}"
        )

    for record_id, locations in sorted(references.items()):
        if record_id in canonical_records:
            continue
        for path, line_number in locations:
            issues.append(f"{path}:{line_number}: missing evidence record: {record_id}")

    scanned_files = [path for path, _ in documents]
    return scanned_files, len(canonical_records), len(references), sorted(issues)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="validate_evidence_references")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        files, record_count, reference_count, issues = validate_evidence_references(
            args.root
        )
    except (OSError, UnicodeError, ValueError):
        print(
            "evidence reference validation failed: filesystem or text read error",
            file=sys.stderr,
        )
        return 2
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    summary = (
        f"checked {len(files)} Markdown files; "
        f"all {reference_count} visible evidence ID references "
        f"resolve to {record_count} records"
    )
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
