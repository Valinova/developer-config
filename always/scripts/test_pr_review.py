#!/usr/bin/env python3
"""Exercise the review CLIs with disposable repositories and private state."""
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


class ShadowTests(unittest.TestCase):
    base, head = "a" * 40, "b" * 40
    risk = {"risk": "high", "reason": "private change"}
    local = {"status": "complete", "report": "private result"}
    finding = {"issue": "private issue", "source": "both", "impact": "material", "decision": "fixed"}
    outcome = {"status": "paired", "note": "private note", "cost_usd": 0.5, "findings": [finding]}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / ".local/state/pr-review-shadow"
        self.directory = self.root / "org/repo/7" / self.head

    def freeze(self, phase, data, *, reject=False, repo="Org/Repo", pr="7", base=base, head=head):
        script = CLI.with_name("review-shadow.py")
        result = subprocess.run(
            [sys.executable, script, repo, pr, base, head, phase], cwd=self.home,
            env={"HOME": str(self.home)}, capture_output=True, text=True,
            input=data if isinstance(data, str) else json.dumps(data),
        )
        self.assertNotIn(str(script), result.stderr)
        self.assertNotIn("private", result.stderr)
        self.assertEqual(result.returncode, 2 if reject else 0, result.stderr)
        self.assertEqual(bool(result.stderr), reject)
        path = self.directory / (phase + ".json")
        self.assertEqual(result.stdout, "" if reject else str(path) + "\n")
        return path

    # A coverage receipt cannot prove when each side was frozen or protect the original.
    def test_private_records_stay_bound_to_the_first_pinned_comparison(self):
        self.freeze("local", self.local, reject=True)
        for phase, data in (("risk", self.risk), ("local", self.local), ("outcome", self.outcome)):
            with self.subTest(phase=phase):
                path = self.freeze(phase, data)
                if phase == "risk":
                    self.freeze("outcome", self.outcome, reject=True)
                    self.freeze("local", self.local, base="c" * 40, reject=True)
                key = {"risk": "reason", "local": "report", "outcome": "note"}[phase]
                self.freeze(phase, data | {key: "revised"}, repo="org/repo", reject=True)
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                record = json.loads(path.read_text())
                self.assertTrue(record.pop("frozen_at"))
                self.assertEqual(record, dict(data, repo="org/repo", pr=7, base=self.base, head=self.head))
        self.assertEqual(self.root.stat().st_mode & 0o777, 0o700)

    # A restart must not recreate the original risk assessment with hindsight.
    def test_missing_or_damaged_predecessor_stops_the_comparison(self):
        risk = self.freeze("risk", self.risk)
        self.freeze("local", self.local)
        backup = risk.rename(self.home / "backup")
        self.freeze("risk", self.risk, reject=True)
        risk.symlink_to(backup)
        self.freeze("outcome", self.outcome, reject=True)
        risk.unlink()
        risk.write_text("{")
        self.freeze("outcome", self.outcome, reject=True)
        self.assertFalse((self.directory / "outcome.json").exists())

    # An incomplete report is useful evidence but never a valid paired observation.
    def test_only_valid_evidence_can_be_frozen(self):
        for data in ('{"risk":"low","risk":"high","reason":"private"}', self.risk | {"reason": " "},
                     self.risk | {"extra": 1}, "[]", "private"):
            with self.subTest(data=data):
                self.freeze("risk", data, reject=True)
        self.freeze("risk", self.risk)
        self.freeze("local", self.local | {"status": "incomplete"})
        self.freeze("outcome", self.outcome, reject=True)
        valid = self.outcome | {"status": "unpaired", "cost_usd": None}
        for change in ({"cost_usd": True}, {"cost_usd": -1}, {"cost_usd": float("inf")},
                       {"findings": [self.finding | {"source": "unknown"}]}):
            with self.subTest(change=change):
                self.freeze("outcome", valid | change, reject=True)
        self.freeze("outcome", valid)

    # Git ref checks do not protect paths supplied to a local recorder.
    def test_invalid_identity_and_symlinks_cannot_redirect_evidence(self):
        for change in ({"repo": "org/.."}, {"pr": "../7"}, {"head": "bad"}, {"base": "abc"}):
            with self.subTest(change=change):
                self.freeze("risk", self.risk, reject=True, **change)
        self.root.parent.mkdir(parents=True)
        self.root.symlink_to(self.home)
        self.freeze("risk", self.risk, reject=True)
        self.assertFalse((self.home / "org").exists())


if __name__ == "__main__":
    unittest.main()
