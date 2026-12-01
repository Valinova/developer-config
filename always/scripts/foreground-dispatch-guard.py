#!/usr/bin/env python3
"""Deny agent-dispatch wrappers run in foreground Bash calls.

Foreground Bash tool calls have a hard timeout; on expiry the harness
SIGTERMs the whole process group. codex-exec.sh / codex-resume.sh (and the
pi twins and claude-exec.sh) have a pre-detach window (registry write + health check) during
which that SIGTERM kills the freshly dispatched run (real incidents:
2026-07-16 killed a run ~1min in; 2026-07-22 a chained dispatch survived
only because codex had already detached). The standing rule in
instructions/codex-delegation.md — dispatch wrappers (and any chained wait)
run in their own run_in_background Bash call — is enforced here
deterministically.

Unlike supervised-git-backstop.py this emits "deny", not "ask": it guards a
correctness bug, so it applies in every permission mode including
bypassPermissions (hook denies are honored in bypass; asks are not).

A wrapper-side fix was tried and reverted (set -m own-process-group killed
the job and hung the wrapper, 2026-07-16) — do not move this check into the
wrappers.

Matching requires the wrapper name at a command position (start of string,
or after ; | & ( or newline), prefixed only by an optional quote and path,
and followed by whitespace, a quote, or the end — the shape of a real
invocation. Prose mentions (backticks, parentheses, `name:` at a heredoc
line start) and `grep codex-exec.sh ...` don't trip it; a heredoc line that
reads exactly like an invocation still does. codex-wait.sh alone is
deliberately not guarded: killing a
wait only loses the notification; the detached worker is unharmed.

Background calls are guarded too, differently (2026-07-27 incident: a
background `codex-exec.sh ... && codex-wait.sh ...` task was stopped
mid-wait; the stop SIGKILLed the process group while the dispatching shell
was still alive as the worker's ancestor, killing the codex run ~18min in).
In a run_in_background call the dispatch must be the FINAL command — the
shell must exit right after the wrapper returns so a later stop has no
group to kill. Attach codex-wait.sh in a separate Bash call.
"""

import json
import re
import sys

DISPATCH_AT_COMMAND_POSITION = re.compile(
    r"(?:^|[;&|(]|\n)\s*[\"']?(?:[\w.~$/-]*/)?"
    r"(?:(?:codex|pi)-(?:exec|resume)|claude-exec)\.sh(?=[\s\"']|$)"
)

# Anything after the dispatch invocation that starts another command keeps the
# dispatching shell alive as the worker's ancestor: `;`, `&`, `|`, or a
# newline followed by a non-blank line. Trailing whitespace is fine.
COMMAND_AFTER_DISPATCH = re.compile(r"[;&|]|\n\s*\S")


SHELL_TOOLS = {"Bash", "bash", "run_terminal_command", "run_terminal_cmd", "run_command"}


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


def deny(reason: str, *, dialect: str = "claude") -> None:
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


def main() -> None:
    data = json.load(sys.stdin)
    tool_name, tool_input, dialect = envelope(data)

    if tool_name not in SHELL_TOOLS:
        if dialect == "agy":
            print(json.dumps({"decision": "allow"}))
        sys.exit(0)

    command = tool_input.get("command", "")
    match = DISPATCH_AT_COMMAND_POSITION.search(command)
    # Antigravity's run_command auto-backgrounds after WaitMsBeforeAsync (no
    # foreground SIGTERM timeout), so treat it as backgrounded while still
    # blocking chained commands after dispatch.
    background = (
        dialect == "agy"
        or tool_input.get("run_in_background") is True
        or tool_input.get("background") is True
    )

    if background:
        if match and COMMAND_AFTER_DISPATCH.search(command[match.end():]):
            deny(
                "In a run_in_background / background Bash call, the codex/pi/"
                "claude dispatch wrapper must be the FINAL command — nothing "
                "chained after it (no *-wait.sh, no `&&`, `;`, `|`). A stopped "
                "background task kills its process group; if the dispatching "
                "shell is still alive (e.g. waiting), the detached worker dies "
                "with it (2026-07-27 incident). Dispatch alone, then attach "
                "codex-wait.sh in a SEPARATE Bash call.",
                dialect=dialect,
            )
        if dialect == "agy":
            print(json.dumps({"decision": "allow"}))
        sys.exit(0)

    if match:
        deny(
            "codex-exec.sh / codex-resume.sh / pi-exec.sh / pi-resume.sh / "
            "claude-exec.sh must run "
            "in their own background shell call (Claude: run_in_background:true; "
            "Grok: background:true) — never in a foreground call: the foreground "
            "timeout SIGTERMs the process group and can kill the dispatch in its "
            "pre-detach window. Re-issue as a background call with the dispatch "
            "as the final command, and attach codex-wait.sh in a SEPARATE call.",
            dialect=dialect,
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
