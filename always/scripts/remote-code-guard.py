#!/usr/bin/env python3
"""Deny shell commands that fetch code and run it, install agent skills and plugins,
or change a repo's dependencies with a package manager it does not use.

security.md "Remote code" enforcer: a skill is instructions the agent obeys, and
under bypass a poisoned one runs its script with no prompt. This stops the usual
routes (a download piped into an interpreter, a one-off registry package, a
skill or plugin install) and fails open on what it cannot parse. It is not a
sandbox: a script downloaded by one command and run by the next still runs.

Another package manager ignores the repo's lockfile and its install-script and
cooldown settings, so only the repo's own one may change dependencies.

Same envelope as issue-bar-guard.py (Claude, Codex, Grok, Antigravity).
"""

import json
import os
import pathlib
import re
import shlex
import sys

SHELL_TOOLS = {"Bash", "bash", "run_terminal_command", "run_terminal_cmd", "run_command"}

# Registry packages an agent may fetch and run once. Adding one is the user's decision.
ALLOWED_PACKAGES = {
    "@playwright/mcp", "convex", "eslint", "knip", "madge", "next", "oxlint",
    "playwright", "tsx", "typescript", "vitest",
}

OPERATOR_CHARS = "();<>|&\n"
ASSIGNMENT = re.compile(r"^\w+=")
WRAPPERS = {"sudo", "command", "exec", "time", "nohup", "env", "timeout", "xargs"}
WRAPPER_VALUE_FLAGS = {"-u", "-g", "-n", "-I", "-P", "-L", "-s", "-k", "-S", "-C"}
DURATION = re.compile(r"^\d+(?:\.\d+)?[smhd]?$")
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
INTERPRETER = re.compile(r"^(?:python[\d.]*|node|bun|deno|perl|ruby|osascript|php)$")
FETCHERS = {"curl", "wget"}
# At the start of a program its output is what runs; later on it is usually a stored value.
FETCH_SUBSTITUTION = re.compile(r"\s*(?:\$\(|`|<\()\s*(?:\S*/)?(?:curl|wget)\b")

# Runner spelling -> whether it prefers a binary already installed in the project.
RUNNERS = {
    ("npx",): True, ("bunx",): True, ("pnpx",): False, ("uvx",): False,
    ("npm", "exec"): True, ("npm", "x"): True, ("bun", "x"): True,
    ("pnpm", "dlx"): False, ("yarn", "dlx"): False,
    ("pipx", "run"): False, ("uv", "tool", "run"): False,
}
PACKAGE_FLAGS = {"-p", "--package", "--from", "--with", "--spec"}
RUNNER_VALUE_FLAGS = {"-w", "--workspace", "--python", "--prefix", "--index-url"}
CREATORS = {("npm", "create"), ("npm", "init"), ("pnpm", "create"), ("yarn", "create"), ("bun", "create")}

# In order of preference when a folder holds more than one.
LOCKFILES = {
    "pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "bun.lockb": "bun",
    "yarn.lock": "yarn", "package-lock.json": "npm",
}
PACKAGE_MANAGERS = set(LOCKFILES.values())
DEPENDENCY_VERBS = {
    "install", "i", "add", "ci", "clean-install", "uninstall", "un", "remove", "rm", "unlink",
    "update", "up", "upgrade", "dedupe", "prune", "link", "ln", "import",
}
DIRECTORY_FLAGS = {"--prefix", "-C", "--dir", "--cwd"}
MANAGER_VALUE_FLAGS = {"--filter", "-F", "--workspace"}

AGENT_CLIS = {"claude", "codex", "agy", "grok", "gemini", "hermes", "pi", "gh"}
AGENT_NOUNS = {"plugin", "plugins", "skill", "skills", "extension", "extensions"}
INSTALL_VERBS = {"add", "install", "i", "update", "upgrade", "tap"}

REASON = (
    'Remote code (instructions/security.md "Remote code"): this command {what}. '
    "Do not reach the same effect another way. If the task needs it, tell the user "
    "what it runs and where it comes from, and let them run it in their own terminal. "
    "For a tool the project already installs, use `pnpm exec <tool>`, "
    "`npx --no-install <tool>` or `bunx --no-install <tool>`."
)


MANAGER_REASON = (
    "Wrong package manager: {folder} uses {owner}, and `{command}` would change its "
    "dependencies outside {owner}'s lockfile and safeguards. Use `{owner} install`, "
    "`{owner} add <package>` or `{owner} remove <package>`."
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


def segments(command: str) -> list[tuple[str, list[str]]]:
    """Simple commands, each with the operator before it. Heredoc bodies and redirect targets are dropped."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=OPERATOR_CHARS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    found: list[tuple[str, list[str]]] = []
    operator, current = "", []
    after_redirect = heredoc_end = ""
    in_heredoc = False
    try:
        for token in lexer:
            if in_heredoc:
                if token == heredoc_end:
                    in_heredoc, heredoc_end = False, ""
                continue
            if all(char in OPERATOR_CHARS for char in token):
                redirect = ("<" in token or ">" in token) and "(" not in token
                if redirect and "\n" not in token:
                    if current and current[-1].isdigit():
                        current.pop()
                    after_redirect = "heredoc" if token in ("<<", "<<-") else "target"
                    continue
                found.append((operator, current))
                operator, current, after_redirect = token, [], ""
                in_heredoc = bool(heredoc_end) and "\n" in token
                continue
            if after_redirect:
                if after_redirect == "heredoc":
                    heredoc_end = token.lstrip("-")
                after_redirect = ""
                continue
            current.append(token)
    except ValueError:
        pass
    found.append((operator, current))
    return found


def unwrap(words: list[str]) -> list[str]:
    """Drop leading assignments and wrappers, so the real command comes first."""
    index = 0
    while index < len(words):
        name = os.path.basename(words[index])
        if ASSIGNMENT.match(words[index]):
            index += 1
        elif name in WRAPPERS:
            index += 1
            while index < len(words) and (words[index].startswith("-") or DURATION.match(words[index])):
                index += 2 if words[index] in WRAPPER_VALUE_FLAGS else 1
        elif name == "doppler" and "--" in words[index:]:
            index = words.index("--", index) + 1
        else:
            break
    return words[index:]


def runs_stdin(name: str, args: list[str]) -> bool:
    """An interpreter with no program of its own takes it from stdin."""
    if name in SHELLS:
        if any(re.fullmatch(r"-[A-Za-z]*s", arg) for arg in args):
            return True
        return all(arg.startswith("-") and not re.fullmatch(r"-[A-Za-z]*c", arg) for arg in args)
    if INTERPRETER.match(name):
        return not args or args[0] in ("-", "/dev/stdin") or args == ["run", "-"]
    return name in ("source", ".") and args[:1] == ["/dev/stdin"]


def package_name(spec: str) -> str:
    at = spec.find("@", 1)
    return spec if at < 0 else spec[:at]


def installed(binary: str, directory: pathlib.Path | None) -> bool:
    if directory is None or "/" in binary or "@" in binary:
        return False
    return any((folder / "node_modules/.bin" / binary).exists() for folder in (directory, *directory.parents))


def fetched_package(words: list[str], directory: pathlib.Path | None) -> str | None:
    """Name the package a one-off runner would fetch from outside the allowlist, or None."""
    names = [os.path.basename(words[0]), *words[1:]]
    if tuple(names[:2]) in CREATORS:
        spec = next((word for word in names[2:] if not word.startswith("-")), None)
        return f"create-{spec}" if spec else None
    runner = next((key for key in RUNNERS if tuple(names[: len(key)]) == key), None)
    if runner is None:
        return None
    packages, target = [], None
    rest = iter(names[len(runner) :])
    for word in rest:
        flag, _, value = word.partition("=")
        if word in ("--no-install", "--no"):
            return None
        if flag in PACKAGE_FLAGS:
            packages.append(value or next(rest, ""))
        elif word in RUNNER_VALUE_FLAGS:
            next(rest, None)
        elif word != "--" and not word.startswith("-"):
            target = word
            break
    if not packages:
        if target is None or (RUNNERS[runner] and installed(target, directory)):
            return None
        packages = [target]
    return next((spec for spec in packages if package_name(spec) not in ALLOWED_PACKAGES), None)


def agent_install(words: list[str]) -> bool:
    name, args = os.path.basename(words[0]), [word for word in words[1:] if not word.startswith("-")]
    if name in AGENT_CLIS and args[:1] and args[0] in AGENT_NOUNS:
        return bool(INSTALL_VERBS & set(args[1:3]))
    if name == "pi":
        return bool(INSTALL_VERBS & set(args[:1])) and args[1:2] != ["self"]
    return "convex" in {package_name(word) for word in words[:4]} and "ai-files" in args and bool(INSTALL_VERBS & set(args))


def repo_manager(directory: pathlib.Path) -> tuple[str, pathlib.Path] | None:
    """The nearest package manager pin or lockfile, and the folder that holds it."""
    directory = directory.resolve()
    for folder in (directory, *directory.parents):
        try:
            pin = json.loads((folder / "package.json").read_text()).get("packageManager")
        except (OSError, ValueError, AttributeError):
            pin = None
        if isinstance(pin, str) and (name := pin.partition("@")[0]) in PACKAGE_MANAGERS:
            return name, folder
        if name := next((name for file, name in LOCKFILES.items() if (folder / file).exists()), None):
            return name, folder
    return None


def foreign_dependency_change(words: list[str], directory: pathlib.Path | None) -> str | None:
    """Why this dependency change is refused, or None when it is the repo's own manager or no change."""
    name, args = os.path.basename(words[0]), words[1:]
    if name not in PACKAGE_MANAGERS or {"-g", "--global", "--location=global"} & set(args):
        return None
    positional = []
    rest = iter(args)
    for word in rest:
        flag, _, value = word.partition("=")
        if flag in DIRECTORY_FLAGS:
            target = os.path.expanduser(value or next(rest, ""))
            unknown = "$" in target or "`" in target or directory is None and not os.path.isabs(target)
            directory = None if unknown else pathlib.Path(directory or "/", target)
        elif word in MANAGER_VALUE_FLAGS or word == "-w" and name == "npm":  # pnpm's -w takes no value
            next(rest, None)
        elif not word.startswith("-"):
            positional.append(word)
    bare_install = name == "yarn" and not {"--version", "-v", "--help", "-h"} & set(args)
    verb = positional[0] if positional else "install" if bare_install else ""
    changes = verb in DEPENDENCY_VERBS or verb == "audit" and ("fix" in positional or "--fix" in args)
    if not changes or directory is None or (found := repo_manager(directory)) is None:
        return None
    owner, folder = found
    if owner == name:
        return None
    return MANAGER_REASON.format(folder=folder, owner=owner, command=f"{name} {verb}")


def violation(command: str, directory: pathlib.Path | None) -> str | None:
    """The reason the command is refused, or None."""
    piped_download = False
    consumer = False  # the previous command runs whatever a following $( or <( prints
    for operator, raw in segments(command):
        words = unwrap(raw)
        if not words:
            consumer = consumer and "(" in operator
            continue
        name, args = os.path.basename(words[0]), words[1:]
        piped_download = piped_download and operator in ("|", "|&")
        if name in FETCHERS and consumer and "(" in operator:
            return REASON.format(what="runs a script straight from a download")
        if piped_download and runs_stdin(name, args):
            return REASON.format(what="pipes a download into an interpreter")
        decodes = name == "base64" and bool({"-d", "-D", "--decode"} & set(args))
        piped_download = piped_download or name in FETCHERS or decodes

        evaluates = name in SHELLS or name in ("eval", "source", ".") or bool(INTERPRETER.match(name))
        program = next((arg for arg in args if not arg.startswith("-")), "")
        if evaluates and FETCH_SUBSTITUTION.match(" ".join(args) if name == "eval" else program):
            return REASON.format(what="runs a script straight from a download")
        consumer = evaluates and program in ("", "$")

        inner = None
        if name in SHELLS and any(re.fullmatch(r"-[A-Za-z]*c", arg) for arg in args):
            inner = program
        elif name == "eval":
            inner = " ".join(args)
        if inner and (reason := violation(inner, directory)):
            return reason

        if agent_install(words):
            return REASON.format(
                what="installs or updates an agent skill or plugin, which is code and instructions the agent will follow"
            )
        if package := fetched_package(words, directory):
            return REASON.format(what=f"downloads and runs the package `{package}`, which is not on the allowlist")
        if reason := foreign_dependency_change(words, directory):
            return reason

        if name == "cd":
            target = os.path.expanduser(program)
            unknown = not program or "$" in target or "`" in target or directory is None and not os.path.isabs(target)
            directory = None if unknown else pathlib.Path(directory or "/", target)
    return None


def main() -> None:
    data = json.load(sys.stdin)
    tool_name, tool_input, dialect = envelope(data)
    if tool_name in SHELL_TOOLS:
        cwd = tool_input.get("Cwd") or tool_input.get("workdir") or data.get("cwd")
        reason = violation(tool_input.get("command", ""), pathlib.Path(cwd) if cwd else None)
        if reason:
            deny(reason, dialect=dialect)
    if dialect == "agy":
        print(json.dumps({"decision": "allow"}))
    sys.exit(0)


if __name__ == "__main__":
    main()
