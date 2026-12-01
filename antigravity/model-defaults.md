---
trigger: always_on
description: "Antigravity dispatch defaults: Gemini 4 Neon default seat, native subagents, cross-family dispatch, and agy -p leaf usage."
---

# Antigravity dispatch defaults

Before dispatch, read
`~/Development/developer-config/instructions/dispatch-bootstrap.md`,
`~/Development/developer-config/instructions/git-operations.md`,
`~/Development/developer-config/instructions/codex-delegation.md`, and
`~/Development/developer-config/instructions/model-selection.md`, especially
"Announce-then-proceed preamble", "Harness seats", and "Subagent fan-out".
Those sections own shared policy; this card is not a substitute for them. An
explicit user or per-dispatch model/reasoning choice always wins.

## Default seat

- **Session default:** Gemini 4 Neon @ `medium`–`high`
  (`gemini-4-neon-medium` / `gemini-4-neon-high`) unless overridden by the user.
- **Role parity:** Gemini 4 Neon can fill the Opus 5.5 seat (orchestration,
  planning, implementation, or cross-family review) on demand.

## Native subagents

- Use `invoke_subagent` with `Model: "inherit"` (default) for same-family work.
- For multi-way fan-out or staged pipelines, `run_workflow` is available; keep
  subagent counts within canonical "Subagent fan-out" limits.

## Cross-family dispatch

Follow the "Never the author's family" rule in `instructions/model-selection.md`:

- **Codex:** `~/.claude/scripts/codex-exec.sh` and twins (follow
  `instructions/codex-delegation.md`).
- **Claude:** `claude -p` (follow `instructions/codex-delegation.md` "Raw
  `claude -p` process lifecycle").
- If the session model was manually overridden to Claude Opus 5.5, cross-family
  review routes to Codex or Gemini 4 Neon — never Claude.

## Antigravity as a leaf (`agy -p`)

From Claude Code or Codex, invoke Gemini 4 Neon on demand as a cross-family
reviewer (filling the Opus 5.5 seat when requested):

- Contained review: `agy -p --model gemini-4-neon-medium ...`
- Complex or cross-cutting review: `agy -p --model gemini-4-neon-high ...`
