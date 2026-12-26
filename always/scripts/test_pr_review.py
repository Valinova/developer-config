#!/usr/bin/env python3
"""Exercise the review CLI against local commits in a disposable repository."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().with_name("pr-review.py")


class ReviewTests(unittest.TestCase):
    def run_command(self, *args):
        return subprocess.run(args, cwd=self.repo, env=self.env, capture_output=True, text=True)

    def git(self, *args):
        result = self.run_command("git", "-c", "user.name=test", "-c", "user.email=t@example.invalid", *args)
        result.check_returncode()
        return result.stdout.strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {"PATH": os.environ["PATH"], "HOME": tmp.name, "GIT_CONFIG_NOSYSTEM": "1"}
        self.git("init", "--template=", "-b", "base")
        for name in ("mode", "old"):
            (self.repo / name).write_text(name)
        self.git("add", ".")
        self.git("commit", "-m", "fork")
        self.fork = self.git("rev-parse", "HEAD")
        (self.repo / "upstream").write_text("outside review")
        self.git("add", ".")
        self.git("commit", "-m", "base moved")
        self.base = self.git("rev-parse", "HEAD")
        self.git("switch", "-c", "topic", self.fork)
        self.git("mv", "old", "new")
        (self.repo / "z\n-\tΩ ").write_bytes(b"\x00\xff")
        self.git("add", ".")
        self.git("update-index", "--chmod=+x", "mode")
        self.git("commit", "-m", "review")
        self.head = self.git("rev-parse", "HEAD")

    def review(self, *args):
        result = self.run_command(sys.executable, CLI, *args)
        self.assertNotIn(str(CLI), result.stderr)
        return result

    # PR creation guards cannot detect paths omitted or added by local Git state.
    def test_inventory_is_the_committed_three_dot_diff_in_raw_path_order(self):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.fork},zmodule")
        self.git("commit", "-m", "add gitlink")
        self.head = self.git("rev-parse", "HEAD")
        (self.repo / "new").write_text("dirty")
        self.git("add", ".")
        self.git("replace", self.head, self.base)
        self.git("config", "diff.external", "false")
        self.git("config", "diff.relative", "true")
        self.git("config", "diff.ignoreSubmodules", "all")
        self.repo = self.repo / "subdir"
        self.repo.mkdir()
        result = self.review("base", "HEAD")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([json.loads(line) for line in result.stdout.splitlines()], [
            {"base": self.base, "head": self.head, "merge_base": self.fork},
            {"id": 1, "path": "mode", "status": "M"},
            {"id": 2, "path": "new", "status": "A"},
            {"id": 3, "path": "old", "status": "D"},
            {"id": 4, "path": "z\n-\tΩ ", "status": "A"},
            {"id": 5, "path": "zmodule", "status": "A"},
        ])

    # A single well-formed diff cannot expose an arbitrary choice of ref or fork.
    def test_undefined_or_empty_scope_never_yields_an_inventory(self):
        self.git("tag", "topic", self.base)
        left = self.git("commit-tree", "base^{tree}", "-p", self.base, "-p", self.head, "-m", "left")
        right = self.git("commit-tree", self.fork + "^{tree}", "-p", self.head, "-p", self.base, "-m", "right")
        for base, head in (("private-ref", "HEAD"), (self.fork, "topic"), ("HEAD", "HEAD"), (left, right)):
            with self.subTest(base=base, head=head):
                result = self.review(base, head)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
                self.assertNotIn("private-ref", result.stderr)

    # The diff alone says nothing about stale, double-counted or unexamined paths.
    def test_only_exact_complete_coverage_of_the_pinned_pair_passes(self):
        valid = {"base": self.base, "head": self.head,
                 "examined": {"mode": [1], "move and binary": [2, 3, 4]}, "gaps": {}}
        receipt = self.repo / "receipt"
        for case, changes, status in (
            ("complete", {}, 0),
            ("missing", {"examined": {"partial": [1, 2, 3]}}, 1),
            ("gap", {"examined": {"partial": [1, 2, 3]}, "gaps": {"private-reason": [4]}}, 1),
            ("stale base", {"base": self.fork}, 2),
            ("stale head", {"head": self.fork}, 2),
            ("overlap", {"gaps": {"unseen": [4]}}, 2),
            ("foreign ID", {"examined": {"all": [1, 2, 3, 4, 5]}}, 2),
            ("boolean", {"examined": {"all": [True, 2, 3, 4]}}, 2),
            ("no reason", {"examined": {" ": [1, 2, 3, 4]}}, 2),
            ("unknown field", {"private-reason": [4]}, 2),
            ("overwritten gaps", '{"gaps":{"private-reason":[4]},' + json.dumps(valid)[1:], 2),
        ):
            with self.subTest(case=case):
                receipt.write_text(changes if isinstance(changes, str) else json.dumps(valid | changes))
                result = self.review(self.base, self.head, "--check", receipt)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertEqual(bool(result.stderr), status != 0)
                self.assertNotIn("private-reason", result.stderr)
                if status == 1:
                    self.assertIn("4", result.stderr)


if __name__ == "__main__":
    unittest.main()
