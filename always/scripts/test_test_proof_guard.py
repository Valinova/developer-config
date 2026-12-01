#!/usr/bin/env python3
"""Expectation table for test-proof-guard.py.

Each case runs `gh pr create` against a throwaway repository whose branch
either changes a test file or does not. A branch with test changes is denied
until the PR body (inline, heredoc or body file) carries a `Test proof`
heading; a branch without them, and every command that opens no PR, passes.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

HOOK = str(pathlib.Path(__file__).with_name("test-proof-guard.py"))

PROOF = "## Test proof\n- fee cap: removed the clamp, `caps the fee` went red"

CASES = [
    # (branch, command, expected)  expected in {"deny", "allow"}
    ("tests", "gh pr create --title x --body 'Summary only'", "deny"),
    ("tests", "gh pr create --fill", "deny"),
    ("tests", "gh pr create --title x --body 'Test proof: ran the suite'", "deny"),
    ("tests", "gh pr create --title x --body-file no-proof.md", "deny"),
    ("tests", "GH_REPO=o/r gh pr create --title x --body y", "deny"),
    ("tests", "gh pr create --base main --title x --body y", "deny"),
    ("tests", f"gh pr create --title x --body '## Summary\n\n{PROOF}'", "allow"),
    ("tests", f"gh pr create --title x -F - <<'EOF'\n{PROOF}\nEOF", "allow"),
    ("tests", "gh pr create --title x --body-file proof.md", "allow"),
    ("tests", "gh pr create --base main --title x -F proof.md", "allow"),
    ("tests", "gh pr create --base missing --title x --body-file proof.md", "deny"),
    # --- no test file changed ---
    ("code", "gh pr create --title x --body 'Summary only'", "allow"),
    ("code", "gh pr create --fill", "allow"),
    # --- not a PR creation ---
    ("tests", "gh pr view 12 --json body", "allow"),
    ("tests", "gh pr edit 12 --body 'Summary only'", "allow"),
    ("tests", "gh issue create --title x --body y", "allow"),
    ("tests", "grep -rn 'gh pr create' docs/", "allow"),
    ("tests", "echo 'never run gh pr create from a leaf'", "allow"),
]


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
    )


def make_repo(root: pathlib.Path, changed: dict[str, str]) -> pathlib.Path:
    """A clone whose origin/main holds one commit and whose branch adds `changed`."""
    origin = root / "origin"
    origin.mkdir(parents=True)
    git(origin, "init", "-b", "main")
    (origin / "fee.ts").write_text("export const fee = 1\n")
    git(origin, "add", "fee.ts")
    git(origin, "commit", "-m", "base")
    clone = root / "clone"
    git(root, "clone", str(origin), str(clone))
    git(clone, "checkout", "-b", "work")
    for name, text in changed.items():
        path = clone / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        git(clone, "add", name)
    git(clone, "commit", "-m", "change")
    (clone / "proof.md").write_text(f"## Summary\n\n{PROOF}\n")
    (clone / "no-proof.md").write_text("## Summary\n\nRan the suite.\n")
    return clone


def invoke(payload: dict) -> dict | None:
    out = subprocess.run(
        [sys.executable, HOOK], input=json.dumps(payload), capture_output=True, text=True
    )
    if out.returncode != 0:
        raise SystemExit(f"hook crashed rc={out.returncode}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def claude_decision(command: str, cwd: str, tool: str = "Bash") -> str:
    parsed = invoke({"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd})
    return parsed["hookSpecificOutput"]["permissionDecision"] if parsed else "allow"


def grok_decision(command: str, cwd: str, tool: str = "run_terminal_command") -> str:
    parsed = invoke({"toolName": tool, "toolInput": {"command": command}, "cwd": cwd})
    if not parsed:
        return "allow"
    assert parsed["decision"] == parsed["hookSpecificOutput"]["permissionDecision"], parsed
    return parsed["decision"]


def agy_decision(command: str, cwd: str, tool: str = "run_command") -> str:
    parsed = invoke({"toolCall": {"id": "t1", "name": tool, "args": {"CommandLine": command, "Cwd": cwd}}})
    assert parsed and "decision" in parsed, parsed
    return parsed["decision"]


def main() -> None:
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        repos = {
            "tests": make_repo(root / "tests", {"tests/fee.vitest.ts": "it('caps the fee', () => {})\n"}),
            "code": make_repo(root / "code", {"fee.ts": "export const fee = 2\n", "tests/helpers/fee.ts": "export {}\n"}),
        }
        for branch, command, expected in CASES:
            for harness, decide in (
                ("claude", claude_decision),
                ("grok", grok_decision),
                ("agy", agy_decision),
            ):
                got = decide(command, str(repos[branch]))
                if got != expected:
                    failures.append(f"[{harness}] {branch}: {command!r}: expected {expected}, got {got}")

        tests = str(repos["tests"])
        if claude_decision("gh pr create --title x --body y", tests, tool="Read") != "allow":
            failures.append("non-shell tools are ignored")
        if agy_decision("gh pr create --title x --body y", tests, tool="read_file") != "allow":
            failures.append("agy non-shell tools are ignored")
        # The repository is the one the command moves into, not the session's directory.
        if claude_decision(f"cd {tests} && gh pr create --title x --body y", str(repos["code"])) != "deny":
            failures.append("a leading cd selects the repository")
        for name in ("a.test.tsx", "lib/a.db-test.ts", "pkg/a.spec.js", "pkg/test_a.py", "pkg/a_test.go"):
            repo = make_repo(root / name.replace("/", "-"), {name: "x\n"})
            if claude_decision("gh pr create --fill", str(repo)) != "deny":
                failures.append(f"{name} counts as a test file")

    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print(f"ok: {len(CASES) * 3 + 8} cases")


if __name__ == "__main__":
    main()
