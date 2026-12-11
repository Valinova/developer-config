#!/usr/bin/env python3
"""Drop session preferences from the staged Claude Code and Pi settings."""
import json
import sys

MACHINE_LOCAL_KEYS = {
    "always/settings.json": ("model", "effortLevel", "modelSettings"),
    "pi/settings.json": (
        "defaultProvider", "defaultModel", "defaultThinkingLevel", "theme",
        "lastChangelogVersion", "extensionChangelogVersions",
    ),
}

# Older clones configured the Claude filter without a path argument.
path = sys.argv[1] if len(sys.argv) > 1 else "always/settings.json"
settings = json.load(sys.stdin)
for key in MACHINE_LOCAL_KEYS[path]:
    settings.pop(key, None)
sys.stdout.write(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
