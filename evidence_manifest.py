"""Pure comparison of already-computed SHA-256 evidence manifests."""

import hashlib
import json
import re


_PATH_RE = re.compile(r"[A-Za-z0-9._/-]+")
_DIGEST_RE = re.compile(r"[0-9a-f]{64}")


def _validate_manifest(manifest):
    """Validate an exact built-in dictionary of paths and SHA-256 digests."""
    if type(manifest) is not dict:
        raise ValueError("manifest must be an exact built-in dict")

    for path, digest in manifest.items():
        if type(path) is not str:
            raise ValueError("manifest path must be an exact built-in str")
        if _PATH_RE.fullmatch(path) is None:
            raise ValueError("invalid manifest path")
        if any(part in ("", ".", "..") for part in path.split("/")):
            raise ValueError("invalid manifest path segment")

        if type(digest) is not str:
            raise ValueError("manifest digest must be an exact built-in str")
        if _DIGEST_RE.fullmatch(digest) is None:
            raise ValueError("invalid lowercase SHA-256 digest")


def verify_manifest(expected, observed):
    """Compare validated manifests with deterministic sorted differences."""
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
    """Return the deterministic SHA-256 of the canonical JSON manifest."""
    _validate_manifest(manifest)
    canonical = json.dumps(
        manifest,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")
    return hashlib.sha256(canonical).hexdigest()
