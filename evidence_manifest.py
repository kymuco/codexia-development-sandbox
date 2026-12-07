"""Pure comparison of already-computed SHA-256 evidence manifests."""

def verify_manifest(expected, observed):
    """Compare two path-to-digest dictionaries. See the pinned tests."""
    def validate(manifest):
        if type(manifest) is not dict:
            raise ValueError("manifest must be a built-in dict")

        allowed_path_chars = (
            "abcdefghijklmnopqrstuvwxyz"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789._-/"
        )
        allowed_digest_chars = "0123456789abcdef"

        for path, digest in manifest.items():
            if type(path) is not str or not path:
                raise ValueError("invalid manifest path")

            segments = path.split("/")
            if any(segment in ("", ".", "..") for segment in segments):
                raise ValueError("invalid manifest path")

            if any(char not in allowed_path_chars for char in path):
                raise ValueError("invalid manifest path")

            if type(digest) is not str or len(digest) != 64:
                raise ValueError("invalid SHA-256 digest")

            if any(char not in allowed_digest_chars for char in digest):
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
