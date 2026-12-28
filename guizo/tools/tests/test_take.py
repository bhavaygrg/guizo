# Copyright 2026 Caio Figueirôa
# SPDX-License-Identifier: Apache-2.0

import importlib.util
import tempfile
import unittest
from pathlib import Path

TAKE = Path(__file__).resolve().parents[2] / "stack" / "take.py"
spec = importlib.util.spec_from_file_location("take", TAKE)
take = importlib.util.module_from_spec(spec)
spec.loader.exec_module(take)


class TakeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.files = {name: take.ours(name, b"fn a() {}\n", "0" * 40) for name in ("a/src/lib.rs", "a/src/b.rs")}
        for name, data in self.files.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_bytes(data)
        self.list("# What this is\n")

    def list(self, text):
        (self.root / take.AHEAD).write_bytes(text.encode("utf-8"))

    def read(self, name):
        return (self.root / name).read_bytes().decode("utf-8")

    def differences(self):
        return take.differences(self.files, ["a"], self.root)

    def test_a_change_without_a_line_is_found(self):
        self.assertEqual(self.differences(), [])
        (self.root / "a/src/lib.rs").write_bytes(self.files["a/src/lib.rs"] + b"fn c() {}\n")
        (self.root / "a/src/new.rs").write_bytes(b"fn n() {}\n")
        self.assertEqual(self.differences(), ["a/src/new.rs is not in the origin", "a/src/lib.rs is not what the origin has"])

    def test_a_pull_request_goes_ahead(self):
        (self.root / "a/src/new.rs").write_bytes(b"fn n() {}\n")
        for _ in range(2):  # The second time changes nothing.
            take.go_ahead(self.root, 7, "somebody", ["a/src/lib.rs", "a/src/new.rs"])
        self.assertEqual(self.differences(), [])
        self.assertEqual(self.read(take.AHEAD), "# What this is\na/src/lib.rs: pull request 7, by somebody\n"
                                                "a/src/new.rs: pull request 7, by somebody\n")
        changed = self.read("a/src/lib.rs")
        self.assertIn("project: this note was added, and pull request 7, by somebody, changed it.\n", changed)
        self.assertNotIn("nothing else changed", changed)
        self.assertIn("by pull request 7, by somebody.\n\nfn n() {}\n", self.read("a/src/new.rs"))
        take.go_ahead(self.root, 9, "another", ["a/src/lib.rs"])
        self.assertIn("by somebody, changed it, and pull request 9, by another, changed it.\n", self.read("a/src/lib.rs"))

    def test_a_line_that_is_old_is_found(self):
        self.list("a/src/b.rs: pull request 7, by x\na/src/gone.rs: pull request 7, by x\n")
        self.assertEqual(self.differences(), [
            "a/src/gone.rs is not here", "a/src/b.rs is what the origin has, so ahead.txt may not name it"])


if __name__ == "__main__":
    unittest.main()
