# Walker brief

Every walker gets this file plus an area brief from the orchestrator: area name,
routes and states to reach, browser session name, scratch dir, and the
`principles.md` sections most at risk.

## Goal

Review the area's screens for usability, accessibility and craft, and return
verified findings sorted into the three kinds in SKILL.md "Classify every
finding", so the orchestrator can fix the clear-cut ones and bring the rest to
the user.

## Method

- Follow SKILL.md "Judge" and the `browser-test` skill. Read
  `agent-browser skills get core` once. Read the repo's `AGENTS.md` UI and
  vocabulary rules and `principles.md` §12; they win over the checklist.
- Pass `--session <name>` on every command. Viewport 1440×900; add 1024×768
  where layout is at risk. For sticky UI, scroll both axes and check the
  controls it passes. Screenshot per screen; run probe.js per screen and
  viewport, saving its JSON to scratch.
- The orchestrator's area brief gives sign-in steps, the scroll container and
  known click interceptors. Sign in from env vars; never print a secret.
- Exercise the states that exist: empty, loading, error or refused input,
  disabled, hover and focus. For a changed control, use the keyboard to activate it and observe the result.
- Confirm every probe hit in a screenshot or the DOM. Find each finding's owner
  file:line with grep (required for clear-cut).

## Hard limits

- Read-only. Never save, submit, approve, reject, delete, transfer or send.
  Typing into an unsaved form is fine; opening a dialog and cancelling is fine.
- Never change a stored user preference (language, theme, view settings
  persisted server-side). If a check needs one, restore it before moving on.
- Never start or stop a server, run builds, typechecks or tests. Edit no file
  in the repo. No git writes. Never `rm`. No questions to the user: record a
  blocker as a gap and continue.
- Do not re-report findings the area brief lists as already known.

## Report (≤ 2,500 tokens), exactly these sections

AREA / SCREENS COVERED / GAPS (not reached, and why)
CLEAR-CUT: numbered; each with P0–P3, route + state, what is wrong, evidence
(probe numbers, screenshot path or DOM text), owner file:line, exact fix
DECISION: numbered; same fields, plus the options
STRUCTURAL: numbered
UX IDEAS: up to 3, each with who benefits and the trade-off
Say what you verified versus inferred. Close the browser session at the end.
