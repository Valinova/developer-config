# Implementer brief

Every implementer gets this file plus a numbered item list (finding, owner
file:line, suggested fix) and a file allowlist disjoint from any other
implementer's, except shared translation files.

## Scope

Implement only the listed items. The suggested fix is a strong hint; read the
code and make the correct minimal fix at the owner. If an item turns out not
clear-cut (needs a design choice, changes behaviour beyond the stated fix, or
its owner is shared with something unexpected), skip it and say why. A fix that
needs a file outside the allowlist: skip that part and report the patch.

## Rules

- Edit tracked files with the harness's edit tool, never an in-place shell
  rewrite. Shell stays plain. Never `rm`.
- Re-read a shared translation file right before each edit; keep each edit a
  small unique replacement.
- Every user-visible string, aria text included, goes through the repo's i18n
  with every locale updated. Prefer reusing or composing existing keys.
  Protected terms follow the repo's vocabulary rules.
- For a shared shade, measure text against each affected background, including
  supported themes and interactive states. Keep the hue.
- Update an existing test only when it asserts behaviour or copy the item
  intentionally changes; report each. No new tests unless the brief asks.
- Allowed checks: the repo's linter on changed files and its i18n check, once
  at the end. No dev server, build, full gate, test suite, typecheck or
  database command unless the brief names it; the orchestrator runs the gate.
- Make no git writes of any kind. Leave edits unstaged and report changed files
  by path. Leave pre-existing changes untouched.
- Nested delegation: forbidden.

## End with

SUMMARY:
ITEMS: <item → DONE (files) | SKIPPED (reason)>, one per line
CHANGED_FILES: <file + 1-line rationale>
UNSTAGED_EXTRAS: <files outside the allowlist + why; empty if none>
OUT_OF_SCOPE_FINDINGS: <noticed, not touched, with blast radius; empty if none>
