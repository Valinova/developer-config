"""Exercise the offline generator at the boundary shared by both reviewers."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("review-guidance.py")
BASE = {"all": [{"en": "One", "pt": "Um"}, {"en": "Two", "pt": "Dois"}],
        "tests": [{"en": "Test", "pt": "Teste"}]}
LOCAL = {"language": "pt", "all": "Ação: #1\n- local", "tests": {
    "path": "spec/**/*.{ts,tsx}", "instructions": "Exemplo"}}
KEY = "  path_instructions:\r\n"
BEGIN = "    # BEGIN shared-review\r\n"
END = "    # END shared-review\r\n"
BEFORE = "# schema\r\nreviews:\r\n" + KEY + BEGIN
AFTER = END + "  profile: chill  # manual"


class ReviewGuidanceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.script = self.root / "always/scripts" / SCRIPT.name
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.script)
        self.base = self.root / "review/base.json"
        self.base.parent.mkdir()
        self.base.write_text(json.dumps(BASE))
        self.repo = self.root / "app"
        self.repo.mkdir()
        self.local = self.repo / ".review.json"
        self.local.write_text(json.dumps(LOCAL))
        self.rabbit = self.repo / ".coderabbit.yaml"
        self.rabbit.write_bytes((BEFORE + AFTER).encode())
        self.rules = self.repo / ".greptile/rules.md"

    def cli(self, *args, status=0):
        before = self.snapshot() if status or "--check" in args else None
        result = subprocess.run([sys.executable, self.script, *args, self.repo],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if status:
            self.assertTrue(result.stderr.strip())
        if before is not None:
            self.assertEqual(before, self.snapshot())

    def snapshot(self):
        return {p: (p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
                for p in self.root.rglob("*")}

    # Only parsing the delivered formats catches YAML folding or escaping that changes a rule.
    def test_both_reviewers_get_the_same_localized_scopes(self):
        for language, general, tests, extra in (
            ("pt", "Um\nDois", "Teste", {}),
            ("en", "One\nTwo", "Test", {"docs": "Read first"}),
        ):
            with self.subTest(language):
                self.local.write_text(json.dumps(dict(LOCAL, language=language, **extra)))
                self.cli()
                data = self.rabbit.read_bytes()
                self.assertTrue(data.startswith(BEFORE.encode()) and data.endswith(AFTER.encode()))
                parsed = subprocess.check_output(
                    ["bun", "-e", "console.log(JSON.stringify(Bun.YAML.parse(await Bun.stdin.text())))"],
                    input=data)
                expected = [("**/*", general + "\nAção: #1\n- local"),
                            ("spec/**/*.{ts,tsx}", tests + "\nExemplo")]
                if extra:
                    expected.append(("docs/**", "Read first"))
                self.assertEqual(json.loads(parsed)["reviews"]["path_instructions"],
                                 [dict(path=p, instructions=t) for p, t in expected])
                self.assertEqual(self.rules.read_text().split("\n\n", 1)[1],
                                 "\n\n".join(f"## `{p}`\n\n{t}" for p, t in expected) + "\n")

    # A successful render alone misses check mode creating files or ignoring drift in one provider.
    def test_check_detects_missing_and_independently_stale_files_without_writing(self):
        shutil.copyfile(SCRIPT.resolve().parents[2] / "review/base.json", self.base)
        self.cli("--check", status=1)
        self.cli()
        generated = self.snapshot()
        self.cli("--check")
        self.cli()
        self.assertEqual(generated, self.snapshot())
        self.rules.unlink()
        self.cli("--check", status=1)
        for output in (self.rabbit, self.rules):
            with self.subTest(output.name):
                self.cli()
                output.write_bytes(output.read_bytes().replace(b"Exemplo", b"stale"))
                self.cli("--check", status=1)
                self.cli()
                self.assertEqual(output.read_bytes(), generated[output][1])

    # Untrusted inputs and damaged delimiters must never cause a partial or overbroad rewrite.
    def test_invalid_sources_and_ambiguous_ownership_leave_both_outputs_untouched(self):
        template = BEFORE + AFTER
        self.rules.parent.mkdir()
        for path, invalid in (
            (self.rabbit, [template.replace(part, replacement)
                           for part in (KEY, BEGIN, END) for replacement in ("", part * 2)]
             + [template.replace(BEGIN + END, END + BEGIN),
                template + "\n  path_instructions: []",
                template.replace(BEGIN, "  profile: chill\n" + BEGIN),
                template.replace(END, "  auto_review: {}\n" + END)]),
            (self.local, ["{", '{"language":"pt",' + json.dumps(LOCAL)[1:],
                          *[json.dumps(dict(LOCAL, **bad)) for bad in (
                              {"language": "fr"}, {"unknown": 1}, {"docs": " "}, {"all": []},
                              {"tests": dict(LOCAL["tests"], path="a\nb")},
                              {"tests": dict(LOCAL["tests"], unknown=True)})]]),
            (self.base, [json.dumps(dict(BASE, all=bad)) for bad in
                         ([], [{"pt": "missing translation"}], [{"pt": "Um", "en": ""}])]),
            (self.rules, ["Manual rules"]),
        ):
            original = path.read_bytes() if path.exists() else None
            for value in invalid:
                with self.subTest(path.name, value=value):
                    path.write_bytes(value.encode())
                    self.cli(status=1)
            if original is not None:
                path.write_bytes(original)

    # A valid-looking file may point outside the repo, including through the output directory.
    def test_symlinks_are_refused_before_writing(self):
        self.cli()
        self.local.write_text(json.dumps(dict(LOCAL, all="new")))
        for path in (self.local, self.rabbit, self.rules, self.rules.parent):
            with self.subTest(path.name):
                target = path.rename(self.root / path.name)
                path.symlink_to(target)
                self.cli(status=1)
                path.unlink()
                target.rename(path)


if __name__ == "__main__":
    unittest.main()
