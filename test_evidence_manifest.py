import copy
import unittest
from evidence_manifest import verify_manifest

A = "a" * 64
B = "b" * 64

class ManifestTests(unittest.TestCase):
    def test_exact(self):
        x = {"src/a.py": A, "out/report.json": B}
        self.assertEqual(verify_manifest(x, dict(reversed(list(x.items())))),
                         {"ok": True, "missing": [], "unexpected": [], "changed": []})

    def test_empty(self):
        self.assertEqual(verify_manifest({}, {}),
                         {"ok": True, "missing": [], "unexpected": [], "changed": []})

    def test_differences_sorted(self):
        e = {"z": A, "c": A, "a": B, "same": A, "d": B}
        o = {"x": A, "b": B, "c": B, "same": A, "d": A}
        self.assertEqual(verify_manifest(e, o),
                         {"ok": False, "missing": ["a", "z"], "unexpected": ["b", "x"], "changed": ["c", "d"]})

    def test_missing_unexpected(self):
        self.assertEqual(verify_manifest({"a": A}, {"b": A}),
                         {"ok": False, "missing": ["a"], "unexpected": ["b"], "changed": []})

    def test_invalid_input_types(self):
        for bad in (None, [], [("a", A)], True, 1, "a"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    verify_manifest(bad, {})
                with self.assertRaises(ValueError):
                    verify_manifest({}, bad)

    def test_invalid_paths(self):
        for path in ("", "/a", "../a", "a/../b", "./a", "a/./b", "a//b", "a/", ".", "..", "a\\b", "C:/a", "a b", "é", 1):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    verify_manifest({path: A}, {})
                with self.assertRaises(ValueError):
                    verify_manifest({}, {path: A})

    def test_invalid_digests(self):
        for digest in ("A" * 64, "g" * 64, "a" * 63, "a" * 65, " " + A, None, 1, True):
            with self.subTest(digest=digest):
                with self.assertRaises(ValueError):
                    verify_manifest({"a": digest}, {})
                with self.assertRaises(ValueError):
                    verify_manifest({}, {"a": digest})

    def test_case_and_valid_paths(self):
        self.assertEqual(verify_manifest({"A": A, "dir-1/.index_2": B}, {"a": A, "dir-1/.index_2": B}),
                         {"ok": False, "missing": ["A"], "unexpected": ["a"], "changed": []})

    def test_inputs_unchanged(self):
        e, o = {"a": A, "b": B}, {"a": B, "c": A}
        before = copy.deepcopy((e, o))
        verify_manifest(e, o)
        self.assertEqual((e, o), before)

if __name__ == "__main__":
    unittest.main()
