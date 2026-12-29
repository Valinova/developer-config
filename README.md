# developer-config

Canonical source for personal Claude Code / Codex / Grok Build / agent
configuration, shared across machines. **Every versioned instruction and tool
config has exactly one owner here**; live machines consume repo-owned files
through symlinks, with documented merges into Codex's, Grok Build's, and
Pi's machine-owned configs.

## North Star

Agents fight entropy rather than compound it. Every non-trivial change aims for
the simplest sound foundation — never a band-aid over a broken owner, never
speculative micro-hardening for loud-and-recoverable edge cases, and never
unasked future-proofing. Real hardening lands on real boundaries (money,
permissions, external input, persisted data, stated scale). Plan reviews
challenge scope and shape while pivoting is cheap; end reviews close doors on
the implementation without ratcheting guards. Human attention is reserved for
real trade-offs (multiple options with genuine upside) and missing product or
scale context — making each PR a high-signal audit log we learn from and keep
calibrating over time.

## The mental model

- **The end state is deterministic; the process is not a script.** `SETUP.md`
  defines a fixed wiring table — identical on every machine — and an agent
  (not an installer) gets each machine there, adapting to local quirks
  (Hermes shim on the Mac, ext4 paths on WSL) without changing the destination.
- **After wiring, the file you edit locally IS the repo file.** Editing
  `~/.claude/scripts/codex-exec.sh` edits this repo's copy through the symlink —
  `git status` here shows it immediately. Reaching the other machine is still
  `commit + push` there, `git pull` here; git doesn't sync by itself.
- **Reconcile any time** by asking an agent to "check SETUP.md compliance" —
  that's the standing drift audit.

## Layout

One line per top-level entry; each file's header and `SETUP.md` own the detail.

```
instructions/     The doctrine, one owner per fact: principles, dispatch-bootstrap
                  (Claude Code + Codex always loaded); model-selection (on dispatch);
                  git-operations, testing, issues (on demand);
                  claude-conventions (Claude only); codex-delegation
                  (read on dispatch); coding-orchestration, agent-guidance,
                  durable-worktrees, rationale (reference, not auto-loaded).
claude-root.md    Becomes ~/.claude/CLAUDE.md via symlink. Pure @imports.
SETUP.md          The wiring contract + verification checklist. No install script.
workflows/        One shared body per delivery workflow. Never linked as skills.
always/
  scripts/        Dispatch wrappers (Codex, Claude, Pi), Grok ACP runner, hook
                  guards, wiring and private-terms checkers, reap-orphan-mcp.sh (runaway reaper).
  commands/       Slash-command / prompt entry points: shared/, claude/, pi/.
  skills/         Harness-neutral skills linked into Claude, Codex, Pi, Grok
                  Build, and Antigravity: browser-test, ci-speed,
                  clearcut-review, code-simplifier, com, comall, comment-audit,
                  convex-mcp, docs, no-use-effect, retro, security-audit,
                  simplicity-audit, ui-review.
  mcp/            On-demand MCP server definitions (Playwright).
  settings.json   User-global ~/.claude/settings.json.
antigravity/      model-defaults.md (Antigravity card), rules/ (always_on
                  wrappers), hooks.json (PreToolUse guards).
claude/skills/    Claude stubs over workflows/ (also linked into Antigravity).
codex/            AGENTS.md (generated principles + dispatch bootstrap), permissions.md and
                  command-safety.rules (automatic review; unrecoverable + Doppler prd blocks); skills/:
                  stubs over workflows/ plus Codex-only skills.
grok/             model-defaults.md (Grok Build card); skills/: stubs over workflows/.
pi/               model-defaults.md (Pi card), settings, subagents, role agents,
                  extensions + tests; skills/: stubs over workflows/.
hermes/           model-defaults.md; skills/: the /longrun family stubs; scripts/.
review/base.json  Shared hosted review guidance in English and Brazilian Portuguese.
```

## Architecture at a glance

```
                        ┌─────────────────────────────────────────────┐
                        │   developer-config  (git = the only sync)   │
                        │         one canonical owner per fact        │
                        └─────────────────────────────────────────────┘
                                            │
      ┌──────────┬───────────┬─────────────┼──────────────┬──────────────┐
      ▼          ▼           ▼             ▼              ▼              ▼
┌────────────┐ ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│instructions│ │ always/ │ │claude/   │ │ codex/   │ │ pi/      │ │ grok/    │
│ DOCTRINE   │ │ SHARED  │ │skills/   │ │ skills/ +│ │ skills/ +│ │ skills/ +│
│ principles │ │ skills/ │ │ stubs    │ │ AGENTS.md│ │ model-   │ │ model-   │
│ model-sel. │ │ commands│ │ over     │ │ generated│ │ defaults │ │ defaults │
│ codex-deleg│ │ scripts │ │workflows/│ │ stubs    │ │ settings,│ │ stubs    │
│ conventions│ │settings │ │          │ │          │ │ extens.  │ │          │
│ bootstrap  │ │         │ │          │ │          │ │          │ │          │
└─────┬──────┘ └────┬────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘
      │             │           │            │            │            │
      │   repo-owned files use symlinks; machine-owned merges cover    │
      │   Codex/Grok config.toml and Pi mcp.json (see SETUP.md)          │
      ▼             ▼           ▼            ▼            ▼            ▼
┌──────────────┐ ┌──────────────┐ ┌────────────┐ ┌─────────────────────┐
│ CLAUDE CODE  │ │    CODEX     │ │     PI     │ │     GROK BUILD      │
│ shared core +│ │ principles + │ │ principles │ │ rules/*.md:         │
│ conventions  │ │ bootstrap    │ │ + pi/model-│ │  principles + git + │
│ (@imports)   │ │ (generated)  │ │ defaults   │ │  bootstrap +        │
│ codex-deleg  │ │ codex-deleg  │ │ skills:    │ │  grok/model-defaults│
│ on dispatch  │ │ on dispatch  │ │  always/+pi│ │  (model-sel./codex- │
│ skills:      │ │ skills:      │ │            │ │  deleg on dispatch) │
│  always/+    │ │  always/+    │ │            │ │ skills: always/+    │
│  claude/     │ │  codex/      │ │            │ │  grok/ (overrides   │
│              │ │              │ │            │ │  bundled execute-   │
└──────────────┘ └──────────────┘ └────────────┘ │  plan). Codex       │
                                                 │ wrappers; claude -p │
                                                 └─────────────────────┘
```

## PR review

[Review routing](workflows/longrun.md#review-routing) keeps local checks on
every path. In opt-in repos, hosted review is off by default.

```
/longrun → provisional tier before planning
    ├─ Trivial  → verify prose or cosmetics → CI
    ├─ Standard → proof + cross-family /rev → CI
    └─ Elevated → proof + cross-family /rev → final decision
          │
          What serious failure might still slip through?
          How could an independent review of this diff catch it?
          ├─ Both answers concrete → CI + one CodeRabbit review
          └─ Otherwise             → CI
```

Plain `/babysit` watches CI and existing reviews on an open PR. To request a
hosted review even on a normally skipped change, name the reviewer in your
request or pass the same option to either workflow.

```
/longrun --reviewer greptile <task>   → Greptile only
/babysit --reviewer coderabbit        → CodeRabbit only
/babysit --reviewer both --shadow     → both providers and a blind local review
```

Only an explicit request for both starts two hosted reviews. See
[hosted review](workflows/babysit.md#hosted-review) for opt-in settings
and coverage.
[`--shadow`](workflows/babysit.md#shadow-comparison) adds a private local
comparison without buying another review. For a read-only local review use
`/pr-review`. Nontrivial work without a hosted integration gets it alongside CI.

### Shared review guidance

`review/base.json` distills [principles](instructions/principles.md) and
[testing](instructions/testing.md) for both hosted reviewers. Keep the two
languages aligned and all project details in each consuming repo's
`.review.json`. Hosted reviewers read committed files in that repo.
They cannot follow symlinks into this checkout. Guidance files alone
establish neither installation nor review settings. Legacy automatic
reviews still follow [provider checks](workflows/babysit.md#hosted-review).

For initial setup, set `language` (`en` or `pt`), `all` (local rules),
`tests` (an object with a `path` glob and `instructions`) and optional
`docs` (rules for `docs/**`) in `.review.json`.
Move existing local guidance into those fields. In `.coderabbit.yaml`
place these markers under `reviews` and start with no `.greptile/rules.md`.

```yaml
reviews:
  path_instructions:
    # BEGIN shared-review
    # END shared-review
```

After changing the shared rules or generator, refresh each consuming
repo. For a local rule change, refresh just that repo. Run from the
consumer's root against a current trusted developer-config checkout.

```sh
python3 ~/Development/developer-config/always/scripts/review-guidance.py .
python3 ~/Development/developer-config/always/scripts/review-guidance.py --check .
```

Review and commit both generated outputs with any local input changes.
Before opening or updating a PR, run the second command to check for drift.

## How it all fits together

Two machines, one owner. The only sync in the system is git between clones.
Repo-owned files are pointers; the machine-owned Codex, Grok Build, and Pi
configs receive the small merges defined in `SETUP.md`:

```
                    ┌──────────────────────────────────────────┐
                    │  github.com/Valinova/developer-config    │
                    │  the ONE owner of doctrine + tooling     │
                    └───────────────┬──────────────────────────┘
                        push ▲      │      ▼ pull        ← the only "sync"
              ┌─────────────────────┴─────────────────────┐
              │                                           │
     Mac: ~/Development/developer-config        WSL: ~/Development/developer-config
              │  (repo-owned files below are symlinks →   │  (same contract,
              │   same file, zero copies)                 │   minus Hermes shim)
              ▼                                           ▼
```

Inside each machine, every live path is a symlink into this clone or a small
documented merge into a machine-owned config; the table is `SETUP.md`
"Contract". What each harness loads, and why Codex, Pi, and Grok Build load
less than Claude Code, is in `SETUP.md` (the per-harness sections and
"Instruction hierarchy"). Who orchestrates, implements, and reviews on each
harness is `instructions/model-selection.md` "Harness seats".

## New machine

```bash
git clone https://github.com/Valinova/developer-config.git ~/Development/developer-config
```

Then open Claude Code and ask it to apply `SETUP.md`. It wires the symlinks,
runs the verification checklist, and asks about the judgment-required parts
(packages, project settings). Start wiring checks mechanically with
`python3 always/scripts/check-wiring.py`, then complete the remaining
`SETUP.md` verification items. Re-ask any time — "check SETUP.md compliance" is
the standing drift audit.

## Editing doctrine

Edit the canonical owner: shared doctrine under `instructions/`, delivery
workflow bodies under `workflows/`, shared skills under `always/skills/`.
Harness stubs under `claude/skills/`, `codex/skills/`, `pi/skills/`,
`grok/skills/`, and `hermes/skills/` have identical bodies below their
frontmatter and point to `workflows/<name>.md`. Other machines receive committed changes through
`git pull`; their live paths already point at these owners. When the wiring
contract or Codex's or Grok Build's mechanical subagent defaults change, run
the `SETUP.md` compliance check on each machine as well.

Never restate an `instructions/` rule in a repo's `AGENTS.md` or in a machine's
local files: one owner per fact. A repo that needs *different* behavior states
an explicit, labeled override in its own `AGENTS.md`.

Claude and Pi write session preferences to the symlinked
`always/settings.json` and `pi/settings.json`. Ignore empty settings diffs
and stage only intentional shared settings changes. See
[Settings drift](SETUP.md#settings-drift) for the Git filter setup.

License: [MIT](LICENSE).
