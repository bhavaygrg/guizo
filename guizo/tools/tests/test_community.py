# Copyright 2026 Caio Figueirôa
# SPDX-License-Identifier: Apache-2.0

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

GUIZO = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


take = load("take_community", GUIZO / "community/take.py")
projects = load("projects", GUIZO / "ci/projects.py")


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def build(self, name, text):
        (self.root / name).mkdir(parents=True, exist_ok=True)
        (self.root / name / "BUILD.bazel").write_text(text, encoding="utf-8")


class LacksTest(Folder):
    def lacks(self, **more):
        with mock.patch.object(take, "HERE", self.root):
            return take.lacks({"folder": "a", **more})

    def test_a_package_that_was_left_behind_is_found(self):
        self.build("a/zstd", 'deps = ["//digest/xxhash:xxhash"]\n')
        self.assertEqual(self.lacks(), ["a needs //digest/xxhash, which is not here: take it, or say why in `lacks`"])
        self.assertEqual(self.lacks(lacks={"digest": "Nobody read it."}), [])
        self.build("a/digest/xxhash", 'name = "xxhash"\n')
        self.assertEqual(self.lacks(), [])
        self.assertEqual(self.lacks(lacks={"digest": "Nobody read it."}), ["a lacks digest no more: take it out of `lacks`"])

    def test_what_names_no_package_of_the_project_is_not_missed(self):
        self.build("a", 'visibility = ["//visibility:public", "//b:__subpackages__"]  # "//gone:gone"\n'
                        'deps = ["//:here", "@rattle//library/std", "//conditions:default"]\n')
        self.assertEqual(self.lacks(), [])


class ResultsTest(Folder):
    def run_projects(self, *words):
        """Runs it on a project with one package, whose one target gives `state`."""
        def one_package(packages, project, name, scratch, box):
            self.assertEqual(list(scratch.iterdir()), [])
            return [[project, name, "x", "compiles", "new"]]
        self.build("in/a", "")
        words = ["projects.py", "toolchain", "rattle", str(self.root / "scratch"), str(self.root / "in/a"), "--trusted", *words]
        with mock.patch.object(projects, "one_package", one_package), mock.patch.object(projects, "Project"), \
                mock.patch.object(sys, "argv", words), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return projects.main()

    def test_an_update_keeps_the_other_projects_and_nothing_old_of_this_one(self):
        results = self.root / "results.jsonl"
        old = [["a", "", "gone", "passes", ""], ["b", "", "y", "passes", ""]]
        results.write_text("".join(json.dumps(line) + "\n" for line in old), encoding="utf-8")
        self.assertEqual(self.run_projects("--results", str(results), "--update"), 0)
        lines = [json.loads(line) for line in results.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(lines, [["a", "", "x", "compiles", "new"], ["b", "", "y", "passes", ""]])
        self.run_projects("--results", str(results))
        self.assertEqual(len(results.read_text(encoding="utf-8").splitlines()), 1)

    def test_what_an_earlier_run_built_is_not_used_again(self):
        (self.root / "scratch/a/made").mkdir(parents=True)
        self.assertEqual(self.run_projects(), 0)

    def test_a_project_is_never_in_the_folder_that_is_removed(self):
        self.build("in/a", "")
        words = ["projects.py", "toolchain", "rattle", str(self.root / "in"), str(self.root / "in/a"), "--trusted"]
        with mock.patch.object(sys, "argv", words), contextlib.redirect_stderr(io.StringIO()):
            self.assertRaises(SystemExit, projects.main)
        self.assertTrue((self.root / "in/a/BUILD.bazel").exists())


if __name__ == "__main__":
    unittest.main()
