# Model selection

Profiles, not rules — general criteria for what each model tends to be best
at. They fill in a default when a dispatch doesn't specify one; the user
overrides any of them where they see fit, for the unit they named, and the
next unit derives its own. Hard model-specific constraints below still apply.

## Harness seats

The roster and the shared policy (effort, reviewer selection) are canonical
here. `codex-delegation.md` owns briefs, native Codex mechanics, and shared CLI
lifecycle; other harness mechanics — IDs, provider routing, sandbox limits —
live in `antigravity/`, `grok/`, `pi/`, and `hermes/model-defaults.md`. Hermes paths and auth
doctrine live in `coding-orchestration.md`.

Every session starts in one of two families, by harness. Inside a range, the
task's complexity picks the rung; complex work takes the higher side.

| | Claude Code (and `claude -p` from anywhere) | Codex |
|---|---|---|
| Orchestrate | Opus or Fable, the user's `/model` pick | Astra |
| Mechanical (retrieval, recon, a tail with an exact spec) | Sonnet @ `medium`–`high` | Sol @ `medium`–`high` |
| Work (implement, research, docs fold, judged exploration) | Opus, fresh native `Agent` @ `medium`–`high` | Astra @ `medium`–`high` |
| Browser walk, when delegated per `browser-test` (why: rationale.md#opus-browser-walks) | Opus (Sonnet for a purely scripted walk) @ `medium` | — |
| Review, contained | Astra @ `high`–`xhigh` | Opus @ `high`, `claude -p` |
| Review, complex or cross-cutting | Astra @ `high`–`xhigh` | Fable @ `high` with nested Opus discovery |

- **Use the latest available model in the chosen family.** Pass the harness's
  family alias where supported (Claude CLI `fable`, `opus`, `sonnet`; Codex
  wrappers `astra`, `sol`, with IDs owned by `CODEX_MODELS` in
  `always/scripts/lib/codex_registry.py`). When a dispatch requires an exact
  ID, resolve it from the harness's live schema or the catalog for the
  selected provider. For Codex CLI, compare the approved IDs against
  `~/.codex/models_cache.json`. A catalog is only as new as its CLI:
  before the first cross-family dispatch of a session, compare the dispatched
  CLI's version with the published latest (`codex --version` vs
  `npm view @openai/codex version`; `claude --version` vs
  `npm view @anthropic-ai/claude-code version`). If it is behind, say so in
  the preamble with both versions and proceed on the installed one; never
  update it yourself. Any pinned slug you read or touch
  (script defaults, configs, tests) that is older than the catalog's gets
  bumped in the same change. Honor a valid version the user explicitly names
  for the dispatch.
- **Never the author's family.** The review row follows who wrote the work,
  after an implementer override the actual author. No third family unless
  the user names one.
- **Unavailable seat:** if the seat is unavailable under the harness's access
  rules, stop and say so; the user decides the substitute.
- **Ceilings:** `high` for Claude models, `xhigh` for Codex models; never
  `max` or `ultra` (Astra's delegate-for-you rung: delegation is the
  orchestrator's job). The wrappers pass `--effort` through verbatim, so
  doctrine closes them, not tooling.
- **Pass the rung on every fresh dispatch.** Every lane takes it as a parameter
  (`Agent` `effort`, the wrappers' `--effort`); this table is the explicit
  instruction the `Agent` tool's `effort` parameter requires. The session's
  own effort and `always/settings.json` `effortLevel` are transient TUI state,
  never the baseline (why: rationale.md#session-effort).
- **Pi** (`pi -p`) dispatches default to DeepSeek Flash @ `high` (Pi's own
  `subagent` defaults live in `pi/model-defaults.md`); **Hermes** runs its
  machine's local default. Both follow the cross-family rule.
- **Any other model runs only when the user names it or gives guidance for
  it**, never as a default seat, a cost saving, or an extra opinion.

(why: rationale.md#effort)

## Announce-then-proceed preamble

Under granted autonomy without an invoked skill, state first whether an
external call is warranted and why; only if one is, add the complexity read,
seat, and rung per call. For an invoked workflow, announce its gates and each
reviewer's seat and rung. Name mode (`workflows/longrun.md` "Delivery pipeline
modes") and stage only inside a running delivery workflow. Then continue
without waiting unless the action itself requires permission. This is the
user's refinement loop, so it runs even when the answer is "none".
Interactive work without an invoked workflow gets no preamble. Silence means
default; a non-default choice made silently is a defect, not discretion. In
non-interactive runs, the same block goes at the top of the final report.

## Family tendencies — a lens, not a checklist

Opus can under-prove: assert inferences as fact, call a partial check a full
read, check a plan against its own requirements (Opus 5.5 System Card p.36).
Astra can over-build: files, types, tests, research the brief did not ask for.
Sol can reshape what it was told to keep: trim rationale, rename names and test
titles, add unasked assertions. As author, say in the summary how you
compensated (Opus: claims verified vs inferred; Astra, Sol: what went beyond
the brief and why). As reviewer, apply the author's tendency as the lens
(Opus: which claims lack proof; Astra: what to delete; Sol: prose, names, tests
against the brief), then read the whole diff. A lens never asks for code to
add. A reviewer's findings carry its own tendency (Astra: guards and tests), so
they are admitted as `rev.md` "Handling findings" says, not as reported
(why: rationale.md#adversarial-bloat).

## Subagent fan-out

When independent review is warranted, start with one reviewer; add lenses
only for separable questions. A broad repo alone does not justify fan-out. An
Opus contained or Fable complex reviewer may nest Opus discovery subagents
unless the brief forbids it; the reviewer keeps the judgment, and discovery
subagents are not extra lenses. Otherwise spawn only the subagents the
situation needs, never a fleet. Soft ceiling: **eight at a time**; beyond
eight requires genuine value and a user check-in first.

## Fresh window or inherited context

Only context degradation drives this decision, never cache cost
(why: rationale.md#context-degradation). From Claude Code the same-family lane
is the native `Agent` (why: rationale.md#native-agent-lane). The orchestrator
decides lane and rung per task and states them and why in the preamble (or the
report, when non-interactive).

- **Fork** (`subagent_type: "fork"`) inherits the session window and rung:
  right when the session context *is* the input (a review lens over what was
  just discussed, a retrieval pass the orchestrator will read).
- **Fresh `Agent`** starts from zero plus the brief and takes `model` and
  `effort`: the default for any bounded pass, implementation above all.
- **`claude-exec.sh`**: callers outside Claude Code, and from Claude Code only
  a run that must outlive the session; its cold start never pays off for
  minute-scale tasks. Codex family: the wrappers or `spawn_agent(reasoning_effort=…)`.
- **Tiebreaker:** the larger the orchestrator's window, the more every bounded
  task belongs in a fresh agent; it keeps its window for review.
