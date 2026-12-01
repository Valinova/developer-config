#!/usr/bin/env python3
"""Require seen-failing evidence in the PR body when a branch changes tests.

testing.md "Authoring gate" enforcement (why: rationale.md#test-proof): deny
`gh pr create` when the branch changes a test file and the PR body carries no
`Test proof` heading. Re-sending with the section passes; the hook judges
presence, a reviewer judges content. A branch that changes no test file is
never stopped.

Same envelope as issue-bar-guard.py (Claude, Codex, Grok, Antigravity).
"""

import json
import os
import re
import shlex
import subprocess
import sys

CMD_POSITION = r"(?:^|[;&|(]|\n)\s*(?:\w+=\S*\s+)*(?:\S*/)?"
PR_CREATE = re.compile(CMD_POSITION + r"gh\s+pr\s+create\b(?P<args>[^\n;&|]*)")
LEADING_CD = re.compile(r"(?:^|[;&|(]|\n)\s*cd\s+(?P<dir>\S+)\s*&&")
BASE_FLAG = re.compile(r"(?:^|\s)(?:-B|--base)[=\s]+(?P<base>\S+)")
BODY_FILE = re.compile(r"(?:^|\s)(?:-F|--body-file)[=\s]+(?P<path>\S+)")
PROOF_HEADING = re.compile(r"^\s*#{1,6}\s*Test proof\b", re.IGNORECASE | re.MULTILINE)
# File-name conventions only: helpers and fixtures under a tests/ folder are not tests.
TEST_FILE = re.compile(r"(?:[.-](?:test|spec|vitest)\.[a-z]+|(?:^|/)test_[^/]+\.py|_test\.(?:py|go|rb))$")

SHELL_TOOLS = {"Bash", "bash", "run_terminal_command", "run_terminal_cmd", "run_command"}

REASON = (
    "Test proof (instructions/testing.md \"Authoring gate\"): this branch changes "
    "{count} test file(s) ({sample}). Before opening the PR, for each new or changed "
    "test, break the production code it protects, watch the test fail for that "
    "reason, and restore the code; a test that stays green under its break is fixed "
    "or removed, not described. Then add a `## Test proof` section to the PR body "
    "that names, per test or table (one line may cover the tests one break proves): "
    "the break made and the assertion that went red; for a new test or test file, "
    "why no existing test could be extended; for a deleted test, the test that still "
    "catches its failure. Commit messages that already carry this may be cited by "
    "SHA. Re-send once the body carries the section."
)
NO_BASE = (
    "Test proof: cannot find the branch this PR targets (tried {tried}). Pass "
    "`--base <branch>` after `git fetch origin <branch>` so the changed test files "
    "can be listed."
)


def envelope(data: dict) -> tuple[str, dict, str]:
    if isinstance(data.get("toolCall"), dict):
        tc = data["toolCall"]
        args = tc.get("args") or {}
        tool_input = dict(args)
        if "CommandLine" in args and "command" not in tool_input:
            tool_input["command"] = args["CommandLine"]
        return tc.get("name") or "", tool_input, "agy"
    if "toolName" in data or "toolInput" in data:
        return data.get("toolName") or "", data.get("toolInput") or {}, "grok"
    return data.get("tool_name") or "", data.get("tool_input") or {}, "claude"


def allow(dialect: str) -> None:
    if dialect == "agy":
        print(json.dumps({"decision": "allow"}))
    sys.exit(0)


def deny(reason: str, *, dialect: str) -> None:
    if dialect == "agy":
        print(json.dumps({"decision": "deny", "reason": reason}))
        sys.exit(0)
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    if dialect == "grok":
        payload["decision"] = "deny"
        payload["reason"] = reason
    print(json.dumps(payload))
    sys.exit(0)


def unquote(token: str) -> str:
    try:
        parts = shlex.split(token)
    except ValueError:
        return token
    return parts[0] if parts else token


def changed_test_files(cwd: str, bases: list[str]) -> list[str] | None:
    for base in bases:
        out = subprocess.run(
            ["git", "-C", cwd, "diff", "--name-only", f"{base}...HEAD"],
            capture_output=True,
            text=True,
        )
        if out.returncode == 0:
            return [path for path in out.stdout.splitlines() if TEST_FILE.search(path)]
    return None


def main() -> None:
    data = json.load(sys.stdin)
    tool_name, tool_input, dialect = envelope(data)
    if tool_name not in SHELL_TOOLS:
        allow(dialect)
    command = tool_input.get("command", "")
    create = PR_CREATE.search(command)
    if not create:
        allow(dialect)

    cwd = tool_input.get("Cwd") or data.get("cwd") or os.getcwd()
    moved = LEADING_CD.search(command[: create.start() + 1])
    if moved:
        cwd = os.path.join(cwd, os.path.expanduser(unquote(moved.group("dir"))))

    named = BASE_FLAG.search(create.group("args"))
    bases = [f"origin/{unquote(named.group('base'))}"] if named else ["origin/HEAD", "origin/main", "origin/master"]
    tests = changed_test_files(cwd, bases)
    if tests is None:
        deny(NO_BASE.format(tried=", ".join(bases)), dialect=dialect)
    if not tests:
        allow(dialect)

    body = command
    body_file = BODY_FILE.search(create.group("args"))
    if body_file and body_file.group("path") != "-":
        path = os.path.join(cwd, os.path.expanduser(unquote(body_file.group("path"))))
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                body += "\n" + handle.read()
    if PROOF_HEADING.search(body):
        allow(dialect)

    sample = ", ".join(tests[:3]) + (", …" if len(tests) > 3 else "")
    deny(REASON.format(count=len(tests), sample=sample), dialect=dialect)


if __name__ == "__main__":
    main()
