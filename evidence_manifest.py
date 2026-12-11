"""Pure comparison of already-computed SHA-256 evidence manifests."""

def verify_manifest(expected, observed):
    """Compare two path-to-digest dictionaries. See the pinned tests."""
    allowed_path_chars = frozenset(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
    )
    allowed_digest_chars = frozenset("0123456789abcdef")

    def validate(manifest):
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be a dictionary")

        for path, digest in manifest.items():
            if not isinstance(path, str) or not path:
                raise ValueError("invalid manifest path")

            components = path.split("/")
            if any(
                component in ("", ".", "..")
                or any(char not in allowed_path_chars for char in component)
                for component in components
            ):
                raise ValueError("invalid manifest path")

            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(char not in allowed_digest_chars for char in digest)
            ):
                raise ValueError("invalid SHA-256 digest")

    validate(expected)
    validate(observed)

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
