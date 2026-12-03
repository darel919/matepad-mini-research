import argparse
import ipaddress
import re
import sys
from pathlib import Path


TEXT_SUFFIXES = {".md", ".tsv", ".txt"}
PRIVATE_DIRECTORIES = {"captures", "local", "private", "raw"}
PRIVATE_SUFFIXES = {
    ".7z",
    ".bin",
    ".bugreport",
    ".dump",
    ".elf",
    ".img",
    ".key",
    ".log",
    ".pem",
    ".pcap",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".sqlite",
    ".db",
    ".rar",
    ".tar",
    ".tar.gz",
    ".tgz",
    ".zip",
}
MAC_ADDRESS = re.compile(r"(?<![0-9A-Fa-f])(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}(?![0-9A-Fa-f])")
EMAIL_ADDRESS = re.compile(r"\b[\w.+-]+@[A-Za-z][\w.-]*\.[A-Za-z]{2,}\b")
IDENTIFIER_FIELD = re.compile(
    r"(?i)[\"']?\b(?:serial(?:[_\s-]*(?:no|number))?|imei|imsi|account(?:[_\s-]*id)?|ssid|bssid)[\"']?\s*(?:[:=]\s*|\t+)[\"']?([^\"'`\s,;|}]+)"
)
PERSONAL_PATH = re.compile(r"(?<![\w])/(?:Users|home)/[^/\s`'\"<>]+(?:/[^\s`'\"<>]*)?")
PRIVATE_TEMP_PATH = re.compile(r"(?<![\w])/(?:private/)?(?:tmp|var/tmp)/[^\s`'\"<>]+")
IPV4_ADDRESS = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
TOKEN_PATTERNS = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{12,}"),
    re.compile(r"(?i)['\"]?\b(?:api[_ -]?key|access[_ -]?token|client[_ -]?secret|password)['\"]?\s*[:=]\s*['\"]?([A-Za-z0-9._~+/=-]{16,})"),
)
PASSWORD_FIELD = re.compile(r"(?i)['\"]?\bpassword['\"]?\s*[:=]\s*['\"]?([^\"'`\s,;|}]+)")
PRIVATE_KEY = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
CREDENTIAL_URL = re.compile(r"\bhttps?://[^\s/:@]+:[^\s/@]+@", re.I)
PLACEHOLDER = re.compile(r"(?i)^(?:\[redacted[^]]*\]|<redacted[^>]*>|redacted|omitted|unknown|none|n/?a|\$[A-Z_][A-Z0-9_]*|\{[A-Z_][A-Z0-9_]*\})$")
RESERVED_EMAIL_DOMAINS = {"example.com", "example.net", "example.org", "example.test"}
DOCUMENTATION_NETWORKS = tuple(
    ipaddress.ip_network(value)
    for value in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")
)


def public_paths(root):
    paths = list(root.iterdir())
    for directory in ("docs", "evidence", "journal"):
        path = root / directory
        if path.is_symlink():
            paths.append(path)
        elif path.is_dir():
            paths.extend(path.rglob("*"))
    return sorted(set(paths))


def artifact_findings(root, paths):
    text_files = []
    findings = set()
    reported_private_directories = set()
    for path in paths:
        parts = path.relative_to(root).parts
        private_directory = next((part for part in parts if part.lower() in PRIVATE_DIRECTORIES), None)
        if private_directory:
            private_path = Path(*parts[:parts.index(private_directory) + 1]).as_posix()
            if private_path not in reported_private_directories:
                findings.add((root / private_path, 0, "private_artifact_directory"))
                reported_private_directories.add(private_path)
            continue
        if path.is_symlink():
            findings.add((path, 0, "symlink_in_public_evidence"))
            continue
        if path.is_dir():
            continue
        name = path.name.lower()
        if name == ".env" or name.startswith(".env.") or any(name.endswith(suffix) for suffix in PRIVATE_SUFFIXES):
            findings.add((path, 0, "private_artifact_file"))
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            text_files.append(path)
    return text_files, findings


def line_categories(line):
    categories = set()
    if MAC_ADDRESS.search(line):
        categories.add("mac_address")
    if any(
        (domain := match.group(0).rsplit("@", 1)[-1].lower()) not in RESERVED_EMAIL_DOMAINS
        and domain.rsplit(".", 1)[-1] not in {"example", "invalid"}
        for match in EMAIL_ADDRESS.finditer(line)
    ):
        categories.add("email_address")
    if any(not PLACEHOLDER.fullmatch(match.group(1)) for match in IDENTIFIER_FIELD.finditer(line)):
        categories.add("personal_identifier_field")
    if PERSONAL_PATH.search(line):
        categories.add("personal_path")
    if PRIVATE_TEMP_PATH.search(line):
        categories.add("private_temporary_path")
    for match in IPV4_ADDRESS.finditer(line):
        try:
            address = ipaddress.ip_address(match.group(0))
        except ValueError:
            continue
        if address.is_private and not address.is_loopback and not any(address in network for network in DOCUMENTATION_NETWORKS):
            categories.add("private_network_address")
    if any(pattern.search(line) for pattern in TOKEN_PATTERNS):
        categories.add("credential_or_token")
    if any(not PLACEHOLDER.fullmatch(match.group(1)) for match in PASSWORD_FIELD.finditer(line)):
        categories.add("credential_or_token")
    if PRIVATE_KEY.search(line):
        categories.add("private_key_material")
    if CREDENTIAL_URL.search(line):
        categories.add("url_with_credentials")
    return categories


def audit_public_evidence(root):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("repository root is not a directory")
    paths = public_paths(root)
    text_files, findings = artifact_findings(root, paths)
    path_ids = {path: index for index, path in enumerate(paths, 1)}
    for path in text_files:
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for category in line_categories(line):
                findings.add((path, line_number, category))
    safe_findings = sorted(
        (f"public_item_{path_ids[path]:03d}", line_number, category)
        for path, line_number, category in findings
    )
    return len(text_files), safe_findings


def main(argv=None):
    parser = argparse.ArgumentParser(prog="audit_public_evidence")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        file_count, findings = audit_public_evidence(args.root)
    except OSError:
        print("evidence audit failed: filesystem read error", file=sys.stderr)
        return 2
    except UnicodeError:
        print("evidence audit failed: text decoding error", file=sys.stderr)
        return 2
    except ValueError:
        print("evidence audit failed: invalid repository root", file=sys.stderr)
        return 2
    if findings:
        for path, line_number, category in findings:
            location = f"{path}:{line_number}" if line_number else path
            print(f"{location}: {category}", file=sys.stderr)
        return 1
    print(f"checked {file_count} public evidence text files; no configured privacy markers or private artifacts found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
