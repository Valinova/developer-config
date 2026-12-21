#!/usr/bin/env python3
"""Drop machine-local entries from staged agent settings and hook files.

Session preferences and Orca's status hooks belong to the machine: Orca
installs its hooks into these symlinked files, and users without Orca must
not inherit them.
"""
import json
import sys

MACHINE_LOCAL_KEYS = {
    "always/settings.json": ("model", "effortLevel", "modelSettings"),
    "pi/settings.json": (
        "defaultProvider", "defaultModel", "defaultThinkingLevel", "theme",
        "lastChangelogVersion", "extensionChangelogVersions",
    ),
    "codex/hooks.json": (),
    "antigravity/hooks.json": (),
}
ORCA_MARKER = ".orca/agent-hooks"


def is_orca(node):
    text = json.dumps(node)
    return ORCA_MARKER in text and "developer-config" not in text


def strip_orca(node):
    if isinstance(node, list):
        kept = [strip_orca(item) for item in node if not is_orca(item)]
        return [item for item in kept if item not in ([], {})]
    if isinstance(node, dict):
        kept = {k: strip_orca(v) for k, v in node.items() if not is_orca(v)}
        return {k: v for k, v in kept.items() if v not in ([], {}) or v == node[k]}
    return node


# Older clones configured the Claude filter without a path argument.
path = sys.argv[1] if len(sys.argv) > 1 else "always/settings.json"
settings = json.load(sys.stdin)
for key in MACHINE_LOCAL_KEYS[path]:
    settings.pop(key, None)
settings = strip_orca(settings)
sys.stdout.write(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
