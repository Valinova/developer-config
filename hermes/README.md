# hermes

Hermes's consumption layer, owned here so it has history — the live
`~/.hermes/` is gitignored.

- `model-defaults.md` — Hermes dispatch mechanics (Claude only through
  `claude -p`); the roster is `instructions/model-selection.md`.
- `skills/` — Hermes stubs for the shared [workflows](../workflows/).
  `docs` and `clearcut-review` load directly from `always/skills/`.

Live path: `~/.hermes/skills/software-development/<name>`, symlinked per SETUP.md.
