#!/usr/bin/env python3
"""Deny shell commands whose output would carry a secret's value.

security.md "Secret values" enforcer: a process listing that prints arguments
(a process that rewrote its title spills its environment into them), an
environment dump, a whole env file, or a secrets manager's value output. It
stops the reflex commands only and fails open on what it cannot parse; the
rule covers the rest.

Same envelope as issue-bar-guard.py (Claude, Codex, Grok, Antigravity).
"""

import json
import os
import re
import shlex
import sys

SHELL_TOOLS = {"Bash", "bash", "run_terminal_command", "run_terminal_cmd", "run_command"}

OPERATOR_CHARS = "();<>|&\n"
ASSIGNMENT = re.compile(r"^\w+=")
WRAPPERS = {"sudo", "command", "exec", "time", "nohup", "npx", "bunx", "pnpx"}
SHELLS = {"bash", "sh", "zsh"}
FILE_DUMPERS = {"cat", "head", "tail", "less", "more", "bat", "nl", "tac", "strings"}
ENV_FILE = re.compile(
    r"(?:^|/)\.env(?:rc|\.(?!(?:example|sample|template)$)[\w.-]+)?$|^/proc/[^/]+/environ$"
)
PS_FORMAT_FLAG = re.compile(r"^(?:-[A-Za-z]*o|--format)")
PS_ARGUMENT_COLUMNS = {"args", "command", "cmd"}

REASON = (
    'Secret output (instructions/security.md "Secret values"): this command prints {what}, '
    "and tool output is stored in transcripts and sent to the model provider. Never put a "
    "secret's value in output. For processes, match on arguments with `pgrep -f <pattern>` "
    "(prints PIDs only), then print `ps -o pid,ppid,etime,comm -p <pid>` or `lsof -i :<port>`. "
    'For variables, test that one is set (`[ -n "$VAR" ]`), list names only '
    '(`doppler secrets --only-names`), and pass it by name (`"$VAR"`).'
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


def segments(command: str) -> list[list[str]]:
    """Split into simple commands; quoted text, redirect targets and heredoc bodies are not commands."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=OPERATOR_CHARS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    found: list[list[str]] = []
    current: list[str] = []
    after_redirect = ""
    heredoc_end = ""
    in_heredoc = False
    try:
        for token in lexer:
            if in_heredoc:
                if token == heredoc_end:
                    in_heredoc, heredoc_end = False, ""
                continue
            if all(char in OPERATOR_CHARS for char in token):
                if heredoc_end and "\n" in token:
                    in_heredoc = True
                    found.append(current)
                    current = []
                elif "<" in token or ">" in token:
                    if current and current[-1].isdigit():
                        current.pop()
                    after_redirect = "heredoc" if token in ("<<", "<<-") else "target"
                else:
                    found.append(current)
                    current = []
                continue
            if after_redirect:
                if after_redirect == "heredoc":
                    heredoc_end = token.lstrip("-")
                after_redirect = ""
                continue
            current.append(token)
    except ValueError:
        pass
    found.append(current)
    return [segment for segment in found if segment]


def printed_secret(segment: list[str]) -> str | None:
    """Name what a simple command would print, or None."""
    start = 0
    while start < len(segment):
        token = segment[start]
        if ASSIGNMENT.match(token):
            start += 1
        elif os.path.basename(token) in WRAPPERS:
            start += 1
            while start < len(segment) and segment[start].startswith("-"):
                start += 1
        else:
            break
    if start >= len(segment):
        return None
    cmd, args = os.path.basename(segment[start]), segment[start + 1 :]

    if cmd == "printenv":
        return "environment values"
    if cmd == "env":
        for index, arg in enumerate(args):
            if not arg.startswith("-") and "=" not in arg:
                return printed_secret(args[index:])
        return "the whole environment"
    if cmd == "set" and not args:
        return "every shell variable"
    if cmd == "export" and all(arg == "-p" for arg in args):
        return "every exported variable"
    if cmd in ("declare", "typeset") and all(re.fullmatch(r"-[px]+", arg) for arg in args):
        return "every shell variable"
    if cmd in SHELLS:
        for index, arg in enumerate(args[:-1]):
            if re.fullmatch(r"-[A-Za-z]*c", arg):
                return violation(args[index + 1])
        return None
    if cmd == "ps":
        has_format = any(PS_FORMAT_FLAG.match(arg) for arg in args) or (
            bool(args) and re.fullmatch(r"[A-Za-z]*o", args[0]) is not None
        )
        columns = {
            column.split("=")[0]
            for arg in args
            for column in re.sub(r"^(?:-[A-Za-z]*?o|--format=?)", "", arg).split(",")
        }
        if not has_format or columns & PS_ARGUMENT_COLUMNS:
            return "process arguments, which can include a process's environment"
        return None
    if cmd == "pgrep":
        letters = "".join(arg[1:] for arg in args if re.fullmatch(r"-[A-Za-z]+", arg))
        longs = {arg.split("=")[0] for arg in args if arg.startswith("--")}
        full = "f" in letters or "--full" in longs
        listed = "l" in letters or "--list-name" in longs
        if (full and listed) or "a" in letters or "--list-full" in longs:
            return "process arguments, which can include a process's environment"
        return None
    if cmd in FILE_DUMPERS and any(ENV_FILE.search(arg) for arg in args):
        return "an environment file"
    if cmd == "doppler":
        if args[:1] == ["run"] and "--" in args:
            return printed_secret(args[args.index("--") + 1 :])
        writes = {"set", "delete", "upload"}
        if "secrets" in args and "--only-names" not in args and not writes & set(args):
            return "secret values from Doppler"
        return None
    if cmd == "convex" and args[:1] == ["env"] and {"list", "get"} & set(args):
        return "deployment environment values"
    return None


def violation(command: str) -> str | None:
    for segment in segments(command):
        what = printed_secret(segment)
        if what:
            return what
    return None


def main() -> None:
    data = json.load(sys.stdin)
    tool_name, tool_input, dialect = envelope(data)
    if tool_name in SHELL_TOOLS:
        what = violation(tool_input.get("command", ""))
        if what:
            deny(REASON.format(what=what), dialect=dialect)
    if dialect == "agy":
        print(json.dumps({"decision": "allow"}))
    sys.exit(0)


if __name__ == "__main__":
    main()
