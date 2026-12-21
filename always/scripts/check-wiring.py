#!/usr/bin/env python3
"""Report drift between repo-owned wiring and installed harnesses.

The map below enforces SETUP.md's contract; update both together. Resolve
relative symlinks and command-link chains before comparing targets. Only
repo-pointing extras in managed directories are errors; foreign entries,
including links into the gitignored machine-owned local/, are informational. Hand-merged configs are parsed with Python 3.11+ tomllib.
Never write live files. --generate rebuilds codex/AGENTS.md; --check checks
only that generated file. Exit 1 for drift, 0 when checks pass.
"""

# simplified: report-only, run by hand and in the gate. upgrade when: the
# other machine is found drifted after a pull a second time (then a
# SessionStart hook), or the report has been hand-applied identically on
# two machines (then --fix).

import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from codex_registry import CODEX_FAMILIES, resolve_model  # noqa: E402


# Harness name, home-relative root, installation gate (Claude is required).
HARNESSES = (
    ("Claude", ".claude", None),
    ("Codex", ".codex", ".codex"),
    ("Pi", ".pi/agent", ".pi/agent"),
    ("Grok", ".grok", ".grok"),
    ("Antigravity", ".gemini/config", ".gemini/config"),
    ("Hermes", ".hermes", ".hermes/skills"),
)

# Paths on the left are relative to the harness root; sources to the repo.
LINKS = {
    "Claude": {
        "CLAUDE.md": "claude-root.md",
        "settings.json": "always/settings.json",
        "mcp/playwright.json": "always/mcp/playwright.json",
        "mcp/playwright-browser.json": "always/mcp/playwright-browser.json",
        "mcp/playwright-browser-headed.json": "always/mcp/playwright-browser-headed.json",
    },
    "Codex": {
        "AGENTS.md": "codex/AGENTS.md",
        "rules/command-safety.rules": "codex/command-safety.rules",
        "hooks.json": "codex/hooks.json",
    },
    "Pi": {
        "AGENTS.md": "instructions/principles.md",
        "settings.json": "pi/settings.json",
        "APPEND_SYSTEM.md": "pi/model-defaults.md",
        "scripts": "always/scripts",
    },
    "Grok": {
        "rules/00-principles.md": "instructions/principles.md",
        "rules/10-git-operations.md": "instructions/git-operations.md",
        "rules/05-dispatch-bootstrap.md": "instructions/dispatch-bootstrap.md",
        "rules/30-model-defaults.md": "grok/model-defaults.md",
    },
    "Antigravity": {
        "AGENTS.md": "instructions/principles.md",
        "rules/dispatch-bootstrap.md": "antigravity/rules/dispatch-bootstrap.md",
        "rules/model-defaults.md": "antigravity/model-defaults.md",
        "hooks.json": "antigravity/hooks.json",
    },
    "Hermes": {
        "scripts/sync-soul-principles.py": "hermes/scripts/sync-soul-principles.py",
        "skills/software-development/docs": "always/skills/docs",
        "skills/software-development/clearcut-review": "always/skills/clearcut-review",
    },
}

# Repo-maintenance scripts run from the checkout (by hand or CI), never linked
# into a harness.
REPO_ONLY_SCRIPTS = {Path(__file__).name, "check-private-terms.sh", "check-workflow-stubs.py",
                     "settings-clean-filter.py"}

DIRECTORIES = {
    "Claude": (
        ("skills", "always/skills"),
        ("skills", "claude/skills"),
        ("commands", "always/commands/shared"),
        ("commands", "always/commands/claude"),
    ),
    "Codex": (("skills", "always/skills"), ("skills", "codex/skills")),
    "Pi": (
        ("skills", "always/skills"),
        ("skills", "pi/skills"),
        ("agents", "pi/agents"),
        ("extensions", "pi/extensions"),
        ("prompts", "always/commands/shared"),
        ("prompts", "always/commands/pi"),
    ),
    "Grok": (("skills", "always/skills"), ("skills", "grok/skills")),
    "Antigravity": (("skills", "always/skills"), ("skills", "claude/skills")),
    "Hermes": (("skills/software-development", "hermes/skills"),),
}


CONVEX_MCP = {
    "command": "npx",
    "args": ["-y", "convex@latest", "mcp", "start"],
}


def hook_scripts(settings):
    """Extract basenames from command hooks, including quoted repo paths."""
    names = set()
    for groups in settings["hooks"].values():
        for group in groups:
            for hook in group["hooks"]:
                if hook.get("type") == "command":
                    tokens = re.findall(r"[^\s\"';&|()]+", hook["command"])
                    names.update(token.rsplit("/", 1)[-1] for token in tokens)
    return names


def expected_links(harness, root, repo, settings):
    expected = {root / live: repo / source
                for live, source in LINKS[harness].items()}
    managed = {path.parent for path in expected if path.parent != root}
    for live, source in DIRECTORIES[harness]:
        managed.add(root / live)
        for child in sorted((repo / source).iterdir()):
            path = root / live / child.name
            if path in expected and expected[path] != child:
                raise ValueError("Conflicting wiring owners for {}".format(path))
            expected[path] = child
    if harness == "Claude":
        managed.add(root / "scripts")
        excluded = hook_scripts(settings)
        for child in sorted((repo / "always/scripts").iterdir()):
            if (child.is_file() and not child.match("test_*.py")
                    and child.name not in REPO_ONLY_SCRIPTS
                    and child.name not in excluded):
                expected[root / "scripts" / child.name] = child
    return expected, managed


def actual_entry(path):
    if path.is_symlink():
        target = path.resolve()
        suffix = " (target absent)" if not path.exists() else ""
        return "symlink -> {}{}".format(target, suffix)
    if path.is_dir():
        return "directory"
    return "regular file" if path.exists() else "absent"


def audit_links(expected, managed, root, repo, harness):
    findings = []
    paths = set(expected)
    for directory in managed:
        if directory.is_dir():
            paths.update(directory.iterdir())
    for path in sorted(paths):
        target = expected.get(path)
        want = str(target) if target else "no repo-owned entry"
        actual = actual_entry(path)
        forbidden = (harness in ("Pi", "Grok")
                     and path == root / "skills/convex"
                     and (path.exists() or path.is_symlink()))
        if forbidden:
            findings.append(("FORBIDDEN", path, "absent (use convex-mcp)", actual))
        if target is not None:
            if not path.is_symlink():
                kind = "NOT_SYMLINK" if path.exists() else "MISSING"
                # SETUP.md tolerates a plain copy of ~/.claude/settings.json:
                # what matters is that its permissions and hooks blocks match
                # the repo, which audit_settings reports on separately.
                if (kind == "NOT_SYMLINK" and harness == "Claude"
                        and path == root / "settings.json"):
                    kind = "INFO"
                findings.append((kind, path, want, actual))
            elif path.resolve() != target.resolve():
                findings.append(("WRONG_TARGET", path, want, actual))
        resolved = path.resolve()
        if (path.is_symlink() and resolved.is_relative_to(repo)
                and not resolved.is_relative_to(repo / "local")):
            if not path.exists():
                findings.append(("DANGLING", path, want, actual))
            if target is None:
                findings.append(("UNEXPECTED", path, want, actual))
        elif target is None and not forbidden:
            findings.append(("FOREIGN", path, "unmanaged (no repo target)", actual))
    return findings


def config_value(config, *keys):
    value = config
    for key in keys:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def audit_merge(harness, root):
    path = root / "config.toml"
    if not path.exists():
        return [("MISSING", path, "SETUP.md config merge", "absent")]
    try:
        config = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError:
        return [("MERGE", path, "valid TOML", "invalid TOML")]
    if harness == "Codex":
        # Native projections of codex_registry.CODEX_MODELS: Codex cannot read
        # the role names, so these hold exact IDs, re-merged on every upgrade.
        # The primary's role is the user's pick; only its version is checked.
        approved = sorted(resolve_model(family) for family in CODEX_FAMILIES)
        default_model = resolve_model()
        checks = [
            ('approval_policy = "on-request"',
             config.get("approval_policy") == "on-request"),
            ('approvals_reviewer = "auto_review"',
             config.get("approvals_reviewer") == "auto_review"),
            ("project_doc_max_bytes = 65536",
             config.get("project_doc_max_bytes") == 65536),
            ("model = one of {}".format(approved), config.get("model") in approved),
            ('[agents] default_subagent_model = "{}"'.format(default_model),
             config_value(config, "agents", "default_subagent_model") == default_model),
            ('[agents] default_subagent_reasoning_effort = "high"',
             config_value(config, "agents", "default_subagent_reasoning_effort") == "high"),
        ]
    else:
        checks = [("[compat.claude] {} = false".format(key),
                   config_value(config, "compat", "claude", key) is False)
                  for key in ("skills", "agents")]
        checks.extend(('[subagents.models] {} = "grok-4.7"'.format(key),
                       config_value(config, "subagents", "models", key) == "grok-4.7")
                      for key in ("explore", "plan", "general-purpose"))
        checks.extend(("[mcp_servers.convex] " + key,
                       config_value(config, "mcp_servers", "convex", key) == expected)
                      for key, expected in CONVEX_MCP.items())
    return [("MERGE", path, expected, "required value absent or different")
            for expected, passed in checks if not passed]


def audit_catalog(root):
    """Every approved Codex ID must be in the installed CLI's model catalog,
    and be the newest member of its family listed there. Presence is not
    entitlement; it stops an upgrade the CLI cannot run."""
    path = root / "models_cache.json"
    try:
        slugs = {model["slug"] for model in json.loads(path.read_text())["models"]}
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [("CATALOG", path, "readable catalog with models[].slug",
                 "{}: {}".format(type(error).__name__, error))]
    findings = []
    for family in CODEX_FAMILIES:
        pinned = resolve_model(family)
        if pinned not in slugs:
            findings.append(("CATALOG", path, pinned, "not in the installed catalog"))
            continue
        versions = {}
        for slug in slugs:
            match = re.fullmatch(rf"gpt-(\d+)(?:\.(\d+))?-{family}", slug)
            if match:
                versions[slug] = (int(match[1]), int(match[2] or 0))
        newest = max(versions, key=versions.get)
        if versions[newest] > versions[pinned]:
            findings.append(("CATALOG", path, "{} or newer".format(newest),
                             "{} is pinned".format(pinned)))
    return findings


def audit_settings(root, settings):
    path = root / "settings.json"
    if path.is_symlink() or not path.is_file():
        return []
    try:
        live = json.loads(path.read_text())
        if not isinstance(live, dict):
            raise ValueError("settings must be a JSON object")
    except ValueError as error:
        return [("SETTINGS", path, "valid JSON object", str(error))]
    findings = []
    for key in ("hooks", "permissions"):
        actual, expected = live.get(key), settings[key]
        if key == "permissions":
            expected = {k: v for k, v in expected.items() if k != "defaultMode"}
            if isinstance(actual, dict):
                actual = {k: v for k, v in actual.items() if k != "defaultMode"}
        equal = actual == expected
        label = key + (" minus defaultMode" if key == "permissions" else "")
        findings.append(("INFO" if equal else "SETTINGS", path,
                         "always/settings.json: " + label,
                         "equal" if equal else "different"))
    return findings


SETTINGS_FILTER_CLEAN = "python3 always/scripts/settings-clean-filter.py %f"


def audit_settings_filter(repo):
    def git(*args):
        return subprocess.run(["git", "-C", str(repo), *args],
                              capture_output=True, text=True).stdout.strip()

    findings = []
    clean = git("config", "--get", "filter.claude-local-settings.clean")
    if clean != SETTINGS_FILTER_CLEAN:
        findings.append(("GIT", repo / ".git/config",
                         "filter.claude-local-settings.clean = " + SETTINGS_FILTER_CLEAN,
                         clean or "absent"))
    for path in ("always/settings.json", "pi/settings.json"):
        if git("ls-files", "-v", "--", path).upper().startswith("S "):
            findings.append(("GIT", repo / path,
                             "no skip-worktree bit", "skip-worktree set"))
    return findings


AGY_RULE_MAX_BYTES = 24_000


def audit_json_mcp(root, filename):
    path = root / filename
    if not path.is_file():
        return [("MISSING", path, "SETUP.md Convex MCP entry", "absent")]
    try:
        config = json.loads(path.read_text())
    except ValueError:
        return [("MCP", path, "valid JSON", "invalid JSON")]
    return [("MCP", path, "mcpServers.convex." + key, "absent or different")
            for key, expected in CONVEX_MCP.items()
            if config_value(config, "mcpServers", "convex", key) != expected]


def audit_pi_mcp(root):
    return audit_json_mcp(root, "mcp.json")


def audit_agy_cli_settings(home):
    path = home / ".gemini/antigravity-cli/settings.json"
    if not path.is_file():
        return [("MISSING", path, "SETUP.md Antigravity CLI settings merge", "absent")]
    try:
        config = json.loads(path.read_text())
    except ValueError:
        return [("MERGE", path, "valid JSON", "invalid JSON")]
    expected = {
        "model": "Gemini 4 Neon (High)",
        "toolPermission": "always-proceed",
        "artifactReviewPolicy": "always-proceed",
    }
    return [
        ("MERGE", path, '{} = "{}"'.format(key, want), "absent or different")
        for key, want in expected.items()
        if config.get(key) != want
    ]


def audit_agy_rule_sizes(repo):
    findings = []
    for live, source in LINKS["Antigravity"].items():
        if not (live == "AGENTS.md" or live.startswith("rules/")):
            continue
        path = repo / source
        if path.is_file():
            size = path.stat().st_size
            if size > AGY_RULE_MAX_BYTES:
                findings.append((
                    "RULE_SIZE",
                    path,
                    "<= {} bytes (Antigravity per-file cap)".format(AGY_RULE_MAX_BYTES),
                    "{} bytes".format(size),
                ))
    return findings


CODEX_SOURCES = (
    "instructions/principles.md",
    "instructions/dispatch-bootstrap.md",
)


def codex_agents(repo, check):
    content = (
        b"<!-- Generated by always/scripts/check-wiring.py --generate; do not edit. -->\n\n"
        + b"\n".join((repo / source).read_bytes() for source in CODEX_SOURCES)
    )
    target = repo / "codex/AGENTS.md"
    if check:
        if not target.is_file() or target.read_bytes() != content:
            print("codex/AGENTS.md is stale; run python3 always/scripts/check-wiring.py --generate")
            return 1
        print("codex/AGENTS.md is current")
    else:
        target.write_bytes(content)
        print("Generated codex/AGENTS.md")
    return 0


def main(home=None, repo=None):
    home = Path.home() if home is None else Path(home)
    repo = Path(__file__).resolve().parents[2] if repo is None else Path(repo)
    repo = repo.resolve()
    settings = json.loads((repo / "always/settings.json").read_text())
    failures = information = checked = skipped = 0
    for harness, relative, gate in HARNESSES:
        if gate and not (home / gate).exists():
            print("{}: skipped (not installed)".format(harness))
            skipped += 1
            continue
        root = home / relative
        expected, managed = expected_links(harness, root, repo, settings)
        findings = audit_links(expected, managed, root, repo, harness)
        if harness in ("Codex", "Grok"):
            findings.extend(audit_merge(harness, root))
        if harness == "Codex":
            findings.extend(audit_catalog(root))
        if harness == "Claude":
            findings.extend(audit_settings(root, settings))
            findings.extend(audit_settings_filter(repo))
        if harness == "Pi":
            findings.extend(audit_pi_mcp(root))
        if harness == "Antigravity":
            findings.extend(audit_json_mcp(root, "mcp_config.json"))
            findings.extend(audit_agy_cli_settings(home))
            findings.extend(audit_agy_rule_sizes(repo))
        errors = [item for item in findings if item[0] not in ("FOREIGN", "INFO")]
        info = [item for item in findings if item[0] in ("FOREIGN", "INFO")]
        print("{}: {}".format(harness, "{} finding(s)".format(len(errors))
                             if errors else "ok"))
        for kind, path, want, actual in errors + info:
            print("  {} {}: expected {}; found {}".format(kind, path, want, actual))
        failures += len(errors)
        information += len(info)
        checked += 1
    print("Summary: {} finding(s), {} informational; {} checked, {} skipped".format(
        failures, information, checked, skipped))
    return 1 if failures else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generate", action="store_true", help="rebuild codex/AGENTS.md")
    mode.add_argument("--check", action="store_true", help="check codex/AGENTS.md drift only")
    args = parser.parse_args()
    if args.generate or args.check:
        sys.exit(codex_agents(Path(__file__).resolve().parents[2], args.check))
    sys.exit(main())
