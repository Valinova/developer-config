#!/usr/bin/env python3
"""Expectation table for secret-output-guard.py.

A command that prints process arguments, the environment, an env file or a
secrets manager's values is denied; the names-only and PID-only forms of the
same checks pass. Quoted text, redirect targets and heredoc bodies never trip it.
"""
import json
import pathlib
import subprocess
import sys

HOOK = str(pathlib.Path(__file__).with_name("secret-output-guard.py"))

CASES = [
    # (command, expected)  expected in {"deny", "allow"}
    # --- process listings that print arguments ---
    ('pgrep -fl "convex|next dev|next-server"', "deny"),
    ("pgrep -lf node", "deny"),
    ("pgrep -f -l node", "deny"),
    ("pgrep --full --list-name node", "deny"),
    ("pgrep -a node", "deny"),
    ("pgrep --list-full node", "deny"),
    ("ps", "deny"),
    ("ps aux | grep next", "deny"),
    ("ps -ef", "deny"),
    ("ps eww -p 123", "deny"),
    ("ps -U someone", "deny"),
    ("ps -p 123 -o pid,args", "deny"),
    ("ps -eo pid,command", "deny"),
    ("ps -o pid,comm,command= -p 1", "deny"),
    ("ps -opid,args -p 1", "deny"),
    ("ps --format=pid,cmd", "deny"),
    ("sudo ps aux", "deny"),
    ("echo hi; ps aux", "deny"),
    ("x=$(ps aux)", "deny"),
    ('bash -lc "pgrep -fl node"', "deny"),
    ("cat <<'EOF' > /tmp/x\nbody\nEOF\nps aux", "deny"),
    # --- environment dumps ---
    ("env", "deny"),
    ("env | grep FOO", "deny"),
    ("env 2>/dev/null | sort", "deny"),
    ("FOO=1 env", "deny"),
    ("printenv TEST_PASSWORD", "deny"),
    ("cd /repo && printenv", "deny"),
    ("doppler run --config dev -- printenv", "deny"),
    ("doppler run --config dev -- env", "deny"),
    ("set", "deny"),
    ("export -p", "deny"),
    ("declare -x", "deny"),
    # --- env files ---
    ("cat .env", "deny"),
    ("cat /repo/.env.local", "deny"),
    ("head -5 apps/web/.env.production", "deny"),
    ("cat .envrc", "deny"),
    ("cat /proc/123/environ", "deny"),
    # --- secrets managers ---
    ("doppler secrets --config dev", "deny"),
    ("doppler secrets get TEST_PASSWORD --plain", "deny"),
    ("doppler secrets download --no-file --format env", "deny"),
    ("npx convex env list", "deny"),
    ("bunx convex env get CLERK_SECRET_KEY --prod", "deny"),
    # --- the safe forms of the same checks ---
    ("pgrep -l node", "allow"),
    ('pgrep -f "convex dev"', "allow"),
    ("ps -p 123 -o pid,ppid,etime,comm", "allow"),
    ("ps -eo pid,comm", "allow"),
    ("ps -A -o pid=,comm=", "allow"),
    ("ps axo pid,comm", "allow"),
    ("lsof -i :4797", "allow"),
    ("env FOO=1 bun test", "allow"),
    ("env -i bash script.sh", "allow"),
    ("set -euo pipefail", "allow"),
    ("set -e && bun run check", "allow"),
    ("export FOO=bar", "allow"),
    ('export PATH="$HOME/bin:$PATH"', "allow"),
    ("declare -a items=(a b)", "allow"),
    ("cat .env.example", "allow"),
    ("cat README.md", "allow"),
    ("grep -c CONVEX_DEPLOYMENT .env.local", "allow"),
    ("doppler secrets --only-names --config dev", "allow"),
    ("doppler secrets set FOO --silent", "allow"),
    ("doppler run --config dev -- bun run dev", "allow"),
    ("npx convex env set FOO bar", "allow"),
    ("npx convex dev --once", "allow"),
    ('[ -n "$TEST_EMAIL" ] && echo set', "allow"),
    # --- not a command ---
    ('echo "never run ps aux or printenv here"', "allow"),
    ('git commit -m "guard: deny env dumps; ps aux too"', "allow"),
    ("grep -rn 'pgrep -fl' docs/", "allow"),
    ("echo done > env", "allow"),
    ("git commit -F - <<'EOF'\nps aux was the leak\nenv\nEOF", "allow"),
    ("git commit -F - <<'EOF'\nit doesn't parse, so the body is skipped\nEOF", "allow"),
]


def invoke(payload: dict) -> dict | None:
    out = subprocess.run(
        [sys.executable, HOOK], input=json.dumps(payload), capture_output=True, text=True
    )
    if out.returncode != 0:
        raise SystemExit(f"hook crashed rc={out.returncode}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def claude_decision(command: str, cwd: str = "/", tool: str = "Bash") -> str:
    parsed = invoke({"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd})
    return parsed["hookSpecificOutput"]["permissionDecision"] if parsed else "allow"


def grok_decision(command: str, tool: str = "run_terminal_command") -> str:
    parsed = invoke({"toolName": tool, "toolInput": {"command": command}})
    if not parsed:
        return "allow"
    assert parsed["decision"] == parsed["hookSpecificOutput"]["permissionDecision"], parsed
    return parsed["decision"]


def agy_decision(command: str, tool: str = "run_command") -> str:
    parsed = invoke({"toolCall": {"id": "t1", "name": tool, "args": {"CommandLine": command}}})
    assert parsed and "decision" in parsed, parsed
    return parsed["decision"]


def main() -> None:
    failures = []
    for command, expected in CASES:
        for harness, decide in (
            ("claude", claude_decision),
            ("grok", grok_decision),
            ("agy", agy_decision),
        ):
            got = decide(command)
            if got != expected:
                failures.append(f"[{harness}] {command!r}: expected {expected}, got {got}")

    if claude_decision("printenv", tool="Read") != "allow":
        failures.append("non-shell tools are ignored")
    if agy_decision("printenv", tool="read_file") != "allow":
        failures.append("agy non-shell tools are ignored")

    if failures:
        print("\n".join(failures))
        raise SystemExit(1)
    print(f"ok: {len(CASES) * 3 + 2} cases")


if __name__ == "__main__":
    main()
