"""Pure comparison of already-computed SHA-256 evidence manifests."""

import hashlib
import json


_ALLOWED_PATH_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-/"
)
_ALLOWED_DIGEST_CHARS = frozenset("0123456789abcdef")


def _validate_manifest(manifest):
    """Validate a manifest without modifying its contents."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a dictionary")

    for path, digest in manifest.items():
        if not isinstance(path, str) or not path:
            raise ValueError("invalid manifest path")

        if any(char not in _ALLOWED_PATH_CHARS for char in path):
            raise ValueError("invalid manifest path")

        if any(part in ("", ".", "..") for part in path.split("/")):
            raise ValueError("invalid manifest path")

        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(char not in _ALLOWED_DIGEST_CHARS for char in digest)
        ):
            raise ValueError("invalid SHA-256 digest")

def verify_manifest(expected, observed):
    """Compare two path-to-digest dictionaries. See the pinned tests."""
    _validate_manifest(expected)
    _validate_manifest(observed)

    expected_paths = set(expected)
    observed_paths = set(observed)

    missing = sorted(expected_paths - observed_paths)
    unexpected = sorted(observed_paths - expected_paths)
    changed = sorted(
        path
        for path in expected_paths & observed_paths
        if expected[path] != observed[path]
    )

    return {
        "ok": not (missing or unexpected or changed),
        "missing": missing,
        "unexpected": unexpected,
        "changed": changed,
    }


def canonical_manifest_sha256(manifest):
    """Return the deterministic SHA-256 identity of a validated manifest."""
    _validate_manifest(manifest)

    canonical = json.dumps(
        manifest,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")

    return hashlib.sha256(canonical).hexdigest()
