# Agent Plan

Shared body for every harness's `agentplan` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`).

Produce a phased implementation plan from the agreed direction. Do not
implement it. This workflow's gate is the plan/scope review
(`dispatch-bootstrap.md` "External calls"); invoking it is the approval.

## Preamble

Follow `model-selection.md` "Announce-then-proceed preamble" for the plan
review: its complexity read, seat, and rung.

In **Discover** mode, run steps 1, 4, and 5 over the scope, persist the scope
section with the open questions and what must be probed to close them, and
stop before phases. A later `agentplan` invocation resumes at phases via the
existing plan artifact.

## Steps

1. Run principles §2 "Scope gate" over the scope unless `simplicity-audit`
   scope mode already did; plan only what it keeps. Restate the relevant
   project guidance and the engineering-principles constraints that bind
   this plan, naming the sections it leans on — the ambient principles
   doctrine is canonical; do not plan from a remembered subset. Apply the
   principles §4 "Ship gate" at plan time: name the change's benefit and
   the surfaces it could regress.
2. Divide implementation into bounded agent passes that avoid context
   degradation (roughly 250K tokens as a guide, not a figure to compute).
3. Give each phase observable success criteria and lightweight orchestrator
   checks for correctness, simplicity, and adherence to any user-supplied
   North Star. Each phase also names:
   - its **rung**, from the `model-selection.md` "Harness seats" range by the
     phase's complexity; a **seat** only when a user
     override applies (the harness's implement default otherwise);
   - whether a **courier** runs and what it reads back — only when the success
     criterion is observable solely on a deployment;
   - whether the implementer may fan out the mechanical tail
     (`codex-delegation.md` "Nested delegation");
   - its minimal test set per `testing.md` "Plan-time rule".
4. Run the plan review: one cross-family reviewer at the harness's reviewer
   seat, weight and rung per "Harness seats" — a full adversarial plan review
   in Full mode, scope-only in Discover (`workflows/longrun.md` "Delivery
   pipeline modes"). Its first output is its own principles §2 "Scope gate"
   over the plan, one row per scope item (`keep`, `cut`, `later`), from
   reading the code each item touches. It presses toward the simplest sound
   foundation that still delivers the goal and its UX, never toward added
   guards: an item that patches around a broken owner is a finding to fix
   that owner (§5 "A bug fix is the root cause", §11 "tactical mitigation"),
   and future-proofing nobody asked for is `later` or raised with the user,
   never bundled. It reviews phases, failure paths, and tests only for what
   it keeps.
5. Resolve findings before returning the plan: incorporate the mutually agreed
   conclusions; escalate only unresolved critical choices under principles §4.
   Findings are handled as in `rev.md` "Handling findings".
6. Return the revised plan.

Persist the plan as a local markdown file, never committed (principles §13):
update the existing plan artifact if one exists, otherwise write it to the
repo's gitignored plan location (default `docs/plans/<date>-<slug>.md`; if the
location is not ignored, say so rather than committing). After delivery,
`longrun`'s docs stage folds what passes the §13 bar into canonical
documentation and deletes it.
