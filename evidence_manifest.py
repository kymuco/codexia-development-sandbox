"""Pure comparison of already-computed SHA-256 evidence manifests."""

import re

_PATH_PATTERN = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")
_DIGEST_PATTERN = re.compile(r"[0-9a-f]{64}")


def verify_manifest(expected, observed):
    """Validate and compare two path-to-SHA-256-digest dictionaries.

    Return sorted missing, unexpected, and changed paths.
    Raise ValueError if either manifest contains invalid data.
    """
    for manifest in (expected, observed):
        if type(manifest) is not dict:
            raise ValueError("Manifest must be a plain dictionary")

        for path, digest in manifest.items():
            if (
                type(path) is not str
                or _PATH_PATTERN.fullmatch(path) is None
                or any(segment in (".", "..") for segment in path.split("/"))
            ):
                raise ValueError("Invalid manifest path")

            if (
                type(digest) is not str
                or _DIGEST_PATTERN.fullmatch(digest) is None
            ):
                raise ValueError("Invalid SHA-256 digest")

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
        "ok": not missing and not unexpected and not changed,
        "missing": missing,
        "unexpected": unexpected,
        "changed": changed,
    }
