import argparse
import re
import sys
from bisect import bisect_right
from pathlib import Path
from urllib.parse import unquote, urlsplit


FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
WINDOWS_ABSOLUTE = re.compile(r"^[A-Za-z]:[\\/]")
ASCII_PUNCTUATION = set('!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~')
LIST_ITEM_OPEN = re.compile(r"^ {0,3}(?:[*+-]|[0-9]{1,9}[.)])([ \t]+)")


def markdown_files(root):
    paths = list(root.glob("*.md"))
    for directory in ("docs", "evidence", "journal"):
        path = root / directory
        if path.is_dir():
            paths.extend(path.rglob("*.md"))
    return sorted(set(paths))


def blockquote_content(line):
    depth = 0
    content = line
    while True:
        prefix = re.match(r"^ {0,3}>[ \t]?", content)
        if not prefix:
            break
        content = content[prefix.end():]
        depth += 1
    return depth, content


def mask_line(line):
    return "".join(char if char in "\r\n" else " " for char in line)


def visible_markdown(markdown):
    output = []
    active_fence = None
    indented_code = False
    paragraph_depth = None
    for line in markdown.splitlines(keepends=True):
        line_text = line.rstrip("\r\n")
        depth, content = blockquote_content(line_text)
        if active_fence is not None:
            marker, length, fence_depth, list_indent = active_fence
            if list_indent is not None:
                if depth == fence_depth and not content.strip():
                    output.append(mask_line(line))
                    paragraph_depth = None
                    continue
                if depth != fence_depth or not content.startswith(" " * list_indent):
                    active_fence = None
                else:
                    content = content[list_indent:]
            if active_fence is not None:
                close_pattern = rf"^ {{0,3}}{re.escape(marker)}{{{length},}}[ \t]*$"
                if depth == fence_depth and re.match(close_pattern, content):
                    active_fence = None
                output.append(mask_line(line))
                paragraph_depth = None
                continue
        opening = FENCE_OPEN.match(content)
        list_item = LIST_ITEM_OPEN.match(content)
        if opening is None and list_item:
            list_content = content[list_item.end():]
            opening = FENCE_OPEN.match(list_content)
            if opening:
                content = list_content
        if opening:
            fence = opening.group(1)
            active_fence = (fence[0], len(fence), depth, len(list_item.group(0)) if list_item else None)
            output.append(mask_line(line))
            paragraph_depth = None
            continue
        if indented_code:
            if content.startswith(("    ", "\t")) or not content.strip():
                output.append(mask_line(line))
                continue
            indented_code = False
        if paragraph_depth != depth:
            paragraph_depth = None
        if content.startswith(("    ", "\t")) and paragraph_depth is None:
            indented_code = True
            output.append(mask_line(line))
            continue
        if not content.strip():
            paragraph_depth = None
        elif re.match(r"^ {0,3}(?:#{1,6}(?:[ \t]|$)|(?:\*\s*){3,}$|(?:-\s*){3,}$|(?:_\s*){3,}$|={1,}[ \t]*$)", content):
            paragraph_depth = None
        else:
            paragraph_depth = depth
        output.append(line)
    return mask_inline_code("".join(output))


def is_escaped(text, index):
    backslashes = 0
    index -= 1
    while index >= 0 and text[index] == "\\":
        backslashes += 1
        index -= 1
    return backslashes % 2 == 1


def backtick_run(text, index):
    end = index + 1
    while end < len(text) and text[end] == "`":
        end += 1
    return end


def mask_inline_code(text):
    chars = list(text)
    index = 0
    while index < len(text):
        if text[index] != "`" or is_escaped(text, index):
            index += 1
            continue
        opening_end = backtick_run(text, index)
        run_length = opening_end - index
        search = opening_end
        closing_start = None
        while search < len(text):
            if text[search] != "`":
                search += 1
                continue
            run_end = backtick_run(text, search)
            if run_end - search == run_length and not is_escaped(text, search):
                closing_start = search
                break
            search = run_end
        if closing_start is None:
            index = opening_end
            continue
        for position in range(index, run_end):
            if chars[position] not in "\r\n":
                chars[position] = " "
        for position in range(opening_end, closing_start):
            if chars[position] not in "\r\n":
                chars[position] = " "
        index = run_end
    return "".join(chars)


def closing_bracket(text, opening):
    depth = 1
    index = opening + 1
    while index < len(text):
        if text[index] == "\\":
            index += 2
            continue
        if text[index] == "[":
            depth += 1
        elif text[index] == "]":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def skip_whitespace(text, index):
    while index < len(text) and text[index].isspace():
        index += 1
    return index


def parse_destination(text, index):
    index = skip_whitespace(text, index)
    if index >= len(text):
        return None
    if text[index] == "<":
        start = index + 1
        index = start
        while index < len(text) and text[index] not in ">\r\n":
            if text[index] == "\\":
                index += 2
            else:
                index += 1
        if index >= len(text) or text[index] != ">":
            return None
        destination = text[start:index]
        index += 1
    else:
        start = index
        parentheses = 0
        while index < len(text):
            char = text[index]
            if char == "\\":
                index += 2
                continue
            if char == "(":
                parentheses += 1
            elif char == ")":
                if parentheses == 0:
                    break
                parentheses -= 1
            elif char.isspace() and parentheses == 0:
                break
            index += 1
        if parentheses:
            return None
        destination = text[start:index]
    if not destination:
        return None
    index = skip_whitespace(text, index)
    if index >= len(text):
        return None
    if text[index] == ")":
        return destination, index + 1
    if text[index] not in "\"'(":
        return None
    title_close = ")" if text[index] == "(" else text[index]
    index += 1
    while index < len(text):
        if text[index] == "\\":
            index += 2
            continue
        if text[index] == title_close:
            index = skip_whitespace(text, index + 1)
            if index < len(text) and text[index] == ")":
                return destination, index + 1
            return None
        index += 1
    return None


def inline_destinations(text):
    index = 0
    while index < len(text):
        if text[index] != "[" or is_escaped(text, index):
            index += 1
            continue
        label_end = closing_bracket(text, index)
        if label_end is None or label_end + 1 >= len(text) or text[label_end + 1] != "(":
            index += 1
            continue
        parsed = parse_destination(text, label_end + 2)
        if parsed is None:
            index = label_end + 1
            continue
        destination, end = parsed
        yield index, destination
        index = end


def path_exists_with_exact_case(root, candidate):
    try:
        relative = candidate.relative_to(root)
    except ValueError:
        return False
    current = root
    for part in relative.parts:
        if not current.is_dir():
            return False
        try:
            names = {entry.name for entry in current.iterdir()}
        except OSError:
            return False
        if part not in names:
            return False
        current = current / part
    return current.exists()


def link_problem(root, source, destination):
    destination = unescape_destination(destination)
    if WINDOWS_ABSOLUTE.match(destination) or destination.startswith("\\\\"):
        return "absolute local path"
    try:
        parsed = urlsplit(destination)
    except ValueError:
        return "invalid link destination"
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    path = unquote(parsed.path)
    if path.startswith("/"):
        return "absolute local path"
    try:
        candidate = (source.parent / path).resolve(strict=False)
    except (OSError, RuntimeError):
        return "invalid local path"
    if not candidate.is_relative_to(root):
        return "path escapes repository root"
    if not path_exists_with_exact_case(root, candidate):
        return "missing local path"
    return None


def unescape_destination(destination):
    result = []
    index = 0
    while index < len(destination):
        if (
            destination[index] == "\\"
            and index + 1 < len(destination)
            and (destination[index + 1] in ASCII_PUNCTUATION or destination[index + 1].isspace())
        ):
            result.append(destination[index + 1])
            index += 2
        else:
            result.append(destination[index])
            index += 1
    return "".join(result)


def validate_markdown_links(root):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("repository root is not a directory")
    files = markdown_files(root)
    issues = []
    for source in files:
        markdown = source.read_text(encoding="utf-8")
        visible = visible_markdown(markdown)
        line_starts = [0]
        line_starts.extend(index + 1 for index, char in enumerate(visible) if char == "\n")
        for position, destination in inline_destinations(visible):
            line_number = bisect_right(line_starts, position)
            problem = link_problem(root, source, destination)
            if problem:
                relative_source = source.relative_to(root).as_posix()
                issues.append(f"{relative_source}:{line_number}: {problem}: {destination!r}")
    return files, issues


def main(argv=None):
    parser = argparse.ArgumentParser(prog="validate_evidence_links")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        files, issues = validate_markdown_links(args.root)
    except (OSError, ValueError) as error:
        print(f"link validation failed: {error}", file=sys.stderr)
        return 2
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"checked {len(files)} Markdown files; no broken inline local links")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
