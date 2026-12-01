# Sub-agent model defaults (Pi)

Before dispatch, read
`~/Development/developer-config/instructions/dispatch-bootstrap.md`,
`~/Development/developer-config/instructions/git-operations.md`,
`~/Development/developer-config/instructions/codex-delegation.md`, and
`~/Development/developer-config/instructions/model-selection.md`, especially
"Announce-then-proceed preamble",
"Harness seats" and "Subagent fan-out". Those sections
own shared policy; this card is not a substitute for them.

Pi-only concerns below: model ID resolution, dispatch mechanics, and
delegated `pi -p` runs. Hermes farm contracts in `coding-orchestration.md`
(`delegate_task`, cron, PR-burndown) do not apply to Pi.

An explicit user instruction wins among valid combinations; hard constraints
still apply.

## Pi seat

- The session model is the machine's local config (`model-selection.md`
  "Harness seats").
- Default `subagent` seats in Pi use the `openai-codex` subscription route
  (avoiding metered OpenRouter unless the user explicitly selects it):
  **Sol** (`openai-codex/gpt-6.2-sol` or latest Sol in the catalog) for
  medium/standard difficulty, and **Astra** (`openai-codex/gpt-6.2-astra` or
  latest Astra in the catalog) for higher difficulty, with effort rungs from
  `model-selection.md` "Harness seats". Cross-family review rules still apply
  when the author is a Codex model.
- Native Anthropic on Pi bills the API: an `anthropic/…` `subagent` runs only
  when the user names it, and the subscription-only Opus rule in canonical
  "Harness seats" does not authorize it.

## Model ID resolution

Every fresh `subagent` call needs `provider/id`. Resolve the latest available
member of the chosen family with Pi's authenticated `/model` picker or
`pi --list-models`. Use the exact ID from the owning provider.

Use `xai` for Grok, `openai-codex` for Codex seats, `anthropic` for an
explicitly authorized Claude model, and `deepseek` for DeepSeek Flash.
`instructions/coding-orchestration.md` "Auth doctrine (hard rules)" owns
provider routing. In Pi the prefix names an **authenticated Pi provider**, not
the model's vendor: `openai/gpt-6.2-astra` is OpenRouter's slug, while the
subscription route is `openai-codex/gpt-6.2-astra`; and `deepseek-v4-flash` does
not exist in the `deepseek` provider, whose model is `deepseek-flash`. A wrong
pair does not error at dispatch; it falls through to metered OpenRouter and
surfaces as a mid-run 402. Confirm the pair resolves inside the owning
provider (`/model` or `~/.pi/agent/models-store.json`) before dispatch.

**Hard constraints, restated because a prohibition must not depend on a
lookup:** never Haiku, never Sonnet, and Pi does not farm `claude -p`.

## Dispatch mechanics

- **Every fresh dispatch names model and thinking** in one field:
  `model: "<provider/id>:<level>"` (pi-subagents ignores a separate
  `thinking` on dispatch). Agent profiles under `pi/agents/` own roles and
  tools only — not model defaults; bundled builtins are disabled. Resume keeps the existing
  session model.
- Choose the seat and rung from canonical "Harness seats", then resolve the ID
  through the owning provider.
  Interactive session model/thinking is TUI state in
  `pi/settings.json` — expected to change; do not reconcile it.
- Sub-agents can only use models Pi has authenticated (`/model`). If a pick
  or its selected rung is unavailable, report the unavailable dispatch;
  do not silently substitute a model, rung, or transport.

## Delegated runs (`pi -p` from another orchestrator)

The Codex delegation pattern (`instructions/codex-delegation.md`) works for
`pi` via mirror wrappers in `~/.claude/scripts/`:

```bash
~/.claude/scripts/pi-exec.sh <task-name> /tmp/pi-<task-name>-brief.md [--model SLUG] [--provider NAME] [--thinking LEVEL]
~/.claude/scripts/pi-wait.sh <task-name> [timeout-seconds]
~/.claude/scripts/pi-resume.sh <task-name> /tmp/pi-<task-name>-followup.md [same flags]
```

Wrapper defaults: `deepseek` / `deepseek-flash` / thinking `high`; select each dispatch under `model-selection.md` and resolve Pi IDs through the owning provider. Registry: `~/.hermes/state/pi-sessions.jsonl` (separate file, created on first dispatch — it does not exist until then; Pi's own line shape: `start` carries `log_file`, not the Codex registry's `log_path`). Logs `/tmp/pi-<task>.log`, post-run summary `/tmp/pi-<task>.post-run.md`. Resume is cwd-keyed — run `pi-resume.sh` from the same repo as the dispatch.

**Waiting.** Same shape as Codex: dispatch `pi-exec.sh` alone in its own
`run_in_background` call, then attach `pi-wait.sh <task> <timeout>` in a
separate background call — it exits when the run closes, and that exit is the
completion notification. Its default timeout is 3600 s; pass a longer one (or
`0`) for runs that may exceed an hour. There is no `pi-status.sh`: a heartbeat
wake runs `pi-wait.sh <task> 1`, which reads only the current run (a resume
leaves the previous post-run file in place until it closes). Confirm the route from the log, not the flags:
`grep -oE '"(provider|model)":"[^"]+"' /tmp/pi-<task>.log | sort | uniq -c`.

**Nesting on DeepSeek.** A brief that allows nesting must pin every
nested `subagent` to `deepseek/deepseek-flash:high`, with disjoint file
lists per nested agent.

**Nested dispatch inside a delegated run.** A Pi leaf that nests falls back
to its own seat choice unless the brief's pin is stated as an override. In a
brief that allows nesting, write it as: "Every nested `subagent` call's arguments
set `model: "<provider/id>:<level>"` exactly as given here;
this overrides any seat default." Then verify at the
first wait, not at the end:
`grep -oE '"name":"subagent","arguments":\{[^}]*"model":"[^"]+"' /tmp/pi-<task>.log`
lists each nested dispatch's model. A mismatch is a brief-compliance finding:
decide keep-or-stop with the user; don't let it pass silently.

Differences from Codex that change the brief:

- **Pi is NOT sandboxed.** The same no-git-writes Sandbox note, `CHANGED_FILES` report, and post-run provenance checks apply; git centralization is policy, not mechanics.
- The vendored `destructive-guard` extension (`pi/extensions/destructive-guard.ts`) hard-blocks unrecoverable ops (`rm -rf` of a root, `sudo rm`, `git reset --hard`, `git clean -f`, force pushes) in non-interactive `pi -p` mode — a blocked command in the log means pi tried one; treat it as a brief-compliance finding, not a wrapper bug.
- The vendored `bash-timeout-guard` extension (`pi/extensions/bash-timeout-guard.ts`) caps bash timeouts so hung commands cannot block forever.
- All other brief sections (Scope, Allowlist, Do NOT, Success criteria, final SUMMARY block) and post-run discipline apply unchanged.
- This covers *delegated* pi runs dispatched by an orchestrator. Direct interactive pi use (the user driving the TUI) is out of scope for these rules.
