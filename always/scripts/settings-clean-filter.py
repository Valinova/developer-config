#!/usr/bin/env python3
"""Git clean filter for always/settings.json (wired in .gitattributes).

Claude Code's /model and /effort rewrite these keys in the symlinked file on
every machine; they are per-machine state, never repo config, so git never
sees them. Formatting must match Claude Code's own write (2-space indent,
trailing newline) or the whole file shows as modified.
"""
import json
import sys

MACHINE_LOCAL_KEYS = ("model", "effortLevel", "modelSettings")

settings = json.load(sys.stdin)
for key in MACHINE_LOCAL_KEYS:
    settings.pop(key, None)
sys.stdout.write(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
