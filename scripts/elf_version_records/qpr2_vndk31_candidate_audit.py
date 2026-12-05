import base64
import hashlib
import subprocess
import sys
from pathlib import Path


sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


VNDK_COMMIT = "1a059a5a203352d3e0c2fd3ccff5719cc37fc340"
VNDK_BASE = f"https://android.googlesource.com/platform/prebuilts/vndk/v31/+/{VNDK_COMMIT}/arm64/arch-arm64-armv8-a/shared/vndk-sp/"
CONSUMER_PATH = "/vendor/lib64/egl/libGLES_v200.so"
CONSUMER_SHA256 = "2b49bd99d87ed0c89fe21d3307c3d582fc0faebd03f399764280060ccd2ced2e"
MAX_ELF_BYTES = 128 * 1024 * 1024
MAX_PROVIDER_BYTES = 512 * 1024 * 1024
EXPECTED_PROPERTIES = {
    "ro.product.model": "MLR-W09",
    "ro.product.device": "HWMLR",
    "ro.build.display.id": "MLR-W09 4.3.0.118(C301E3R1P2)",
    "ro.build.version.incremental": "104.3.0.118C301",
}
PROVIDERS = {
    "android.hardware.graphics.common@1.0.so": "f5afa1029e3e258d1f20679d581930505cd1bf69482df8a196f8d3c39784f7db",
    "libc++.so": "dfe00c553710df290c7dd0928ed6eafd906c276c68560c12be8bb97e137cbd98",
    "libcutils.so": "d03586f264eb85f9069653d45b85458fca045d6bf0eb77a2ba05b042b96de6e7",
    "libion.so": "abdcdaa78553907e33ab4156ea658fae3dd4ae9632e71d2d1d5997d640d93581",
    "libutils.so": "04ed727b5ca64b2b1599a37cd392bbb4e85e39e5288e475c9040d58ff2bebb52",
    "libutilscallstack.so": "b7db0c188dfed0547513519532396374ff85ccadfb5e94e40c2e34a62e691971",
    "libz.so": "68056ee2e644754f7693eb903b6fa51819b6655ff8a82a0c58e56aff3ff48e31",
}


def run_adb(arguments, text=True):
    try:
        result = subprocess.run(
            ["adb", *arguments],
            check=False,
            capture_output=True,
            text=text,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise SystemExit("adb_query_failed") from None
    if result.returncode != 0:
        raise SystemExit("adb_query_failed")
    return result.stdout


def guarded_consumer():
    lines = run_adb(["devices", "-l"]).splitlines()[1:]
    ready = [line.split()[0] for line in lines if len(line.split()) > 1 and line.split()[1] == "device"]
    if len(ready) != 1:
        raise SystemExit("target_guard_failed")
    serial = ready[0]
    for prop, expected in EXPECTED_PROPERTIES.items():
        value = run_adb(["-s", serial, "shell", "getprop", prop]).strip()
        if value != expected:
            raise SystemExit("target_guard_failed")
    consumer = run_adb(["-s", serial, "exec-out", "cat", CONSUMER_PATH], text=False)
    if len(consumer) > MAX_ELF_BYTES:
        raise SystemExit("consumer_size_limit")
    if hashlib.sha256(consumer).hexdigest() != CONSUMER_SHA256:
        raise SystemExit("consumer_digest_mismatch")
    return consumer


def fetch_provider(library, max_bytes):
    url = f"{VNDK_BASE}{library}?format=TEXT"
    try:
        max_encoded_bytes = ((max_bytes + 2) // 3) * 4
        response = subprocess.run(
            ["curl", "-fsSL", "--max-filesize", str(max_encoded_bytes), url],
            check=False,
            capture_output=True,
            timeout=45,
        )
        if response.returncode != 0:
            raise SystemExit("provider_fetch_failed")
        encoded = response.stdout
        provider = base64.b64decode(encoded.strip(), validate=True)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        raise SystemExit("provider_fetch_failed") from None
    if len(provider) > max_bytes:
        raise SystemExit("provider_size_limit")
    if hashlib.sha256(provider).hexdigest() != PROVIDERS[library]:
        raise SystemExit("provider_digest_mismatch")
    return library, provider


def main():
    consumer = guarded_consumer()
    providers = {}
    provider_bytes = 0
    for library in PROVIDERS:
        remaining = min(MAX_ELF_BYTES, MAX_PROVIDER_BYTES - provider_bytes)
        if remaining <= 0:
            raise SystemExit("provider_total_size_limit")
        library, provider = fetch_provider(library, remaining)
        provider_bytes += len(provider)
        providers[library] = provider
    try:
        result = audit.audit_symbol_compatibility(consumer, providers)
    except Exception:
        raise SystemExit("audit_failed") from None
    if result["provider_errors"] or result["import_count"] != 270:
        raise SystemExit("audit_input_mismatch")

    provider_names = {library: set() for library in providers}
    nonweak_names = {library: set() for library in providers}
    names_to_providers = {}
    for imported in result["imports"]:
        if imported["version_state"] != "unversioned":
            continue
        for candidate in imported["candidates"]:
            library = candidate["library"]
            name = imported["symbol"]
            provider_names[library].add(name)
            names_to_providers.setdefault(name, set()).add(library)
            if candidate["binding"] != audit.STB_WEAK:
                nonweak_names[library].add(name)

    union = set().union(*provider_names.values())
    nonweak_union = set().union(*nonweak_names.values())
    weak_only_union = union - nonweak_union
    ambiguous_count = sum(len(libraries) > 1 for libraries in names_to_providers.values())
    unversioned_count = result["classification_counts"]["unversioned_import"]
    versioned_count = result["import_count"] - unversioned_count
    if (
        unversioned_count != 152
        or versioned_count != 118
        or len(union) != 87
        or len(nonweak_union) != 46
        or len(weak_only_union) != 41
        or ambiguous_count != 0
    ):
        raise SystemExit("candidate_count_mismatch")

    print(f"consumer_sha256={CONSUMER_SHA256}")
    print(f"imports={result['import_count']} versioned={versioned_count} unversioned={unversioned_count}")
    print(f"candidate_names={len(union)} nonweak={len(nonweak_union)} weak_only={len(weak_only_union)} multiple_provider_candidates={ambiguous_count}")
    for library in sorted(providers):
        candidates = provider_names[library]
        print(
            f"{library} sha256={PROVIDERS[library]} candidate_names={len(candidates)} "
            f"nonweak={len(nonweak_names[library])} weak_only={len(candidates - nonweak_names[library])}"
        )
    print("raw_import_names_printed=false consumer_binary_retained=false provider_binary_retained=false")


if __name__ == "__main__":
    main()
