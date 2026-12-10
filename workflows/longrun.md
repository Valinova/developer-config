# Long Run

Shared body for every harness's `longrun` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`). Each stage runs this harness's own skill of
that name.

Run the full delivery pipeline autonomously. Invoking this workflow authorizes
the commits, reviews, push, pull request, and babysit's one push
required by the stages below, and the dev proof `testing.md` "PR proof and
regression scenarios" requires, under its ask triggers. Its gates are the plan review, the final `rev`,
and an interim review only where the approved plan names one (`dispatch-bootstrap.md`
"External calls").

## Preamble

Per "Announce-then-proceed preamble": the mode ("Delivery pipeline modes"),
then the plan review's complexity read, seat, and rung — judged from the work,
never set by this workflow's name.

## Resume contract

Before running a stage, inspect the branch, its history, artifacts, and
verification evidence. A stage already completed for the current objective is
satisfied: resume at the first incomplete one (a still-valid reviewed plan
resumes at stage 3). Never replay a completed stage merely because `longrun`
was invoked, the orchestrator changed, or the base advanced; repeat only the
smallest portion a material change to the request or code demonstrably
invalidated, stating that invalidation first.

## Delivery pipeline modes

These modes describe an invoked delivery workflow, not every task.
`agentplan`, `execute-plan`, `rev`, `docs`, `babysit`, and `longrun` compose
these stages:

```
Full       agentplan(scope + phases) → execute-plan → rev → docs → PR → babysit
Discover   agentplan(scope only) → probe → agentplan(phases) → execute-plan → rev → docs → PR → babysit
Iterative  scope note → implement with the user → rev → docs → PR → babysit
```

- **Two gates, split by role.** The plan gate (a full adversarial plan review
  in Full, scope-only in Discover and Iterative) challenges scope and shape
  while they are cheap to change; the final `rev` reviews the implementation
  of that scope. `agentplan.md` step 4 and `rev.md` "Depth" own each role.
- **Interim reviews are agreed, never default.** One runs only for a genuinely
  complex boundary (typically later phases deleting or re-keying what earlier
  ones built) that the plan names and the user agreed to at the plan gate; the
  final `rev` then covers what it did not see. Phases never each get one.
- **Discover** is chosen when the plan would have to guess at facts only a
  probe can settle (database shape, a spike, a failing test).
- **Iterative** is chosen when the work's shape is not known up front and the
  user is steering live; there is no phased plan artifact.
- The orchestrator picks the mode and states it in the preamble. Default is
  Full.

**Review depth scales with the change.** Depth follows risk and affected
contracts, never diff size or the fact that a workflow was invoked (why:
rationale.md#pipeline-proportionality):

| Change | Rev depth |
|---|---|
| Complex or cross-cutting | Full rev: one cross-family reviewer runs `code-simplifier`, then the principles audit; lenses only per `model-selection.md` "Subagent fan-out" |
| Contained, well-specified | One cross-family pass of the principles audit; no simplifier or lenses |
| Mini PR, or new work on an already-reviewed branch | A light cross-family validation of that work and its verification evidence; no simplifier or lenses |

The light row never replaces a branch's outstanding full review. The full row
is the fallback when unsure, not a ritual.

**PR status at delivery.** A completed `longrun` opens a ready-for-review
(non-draft) PR so CI and automated reviewers can run. Draft is reserved for
an explicit user request or an unresolved critical blocker that makes ready
status inaccurate; name the exception in the final report. A blocker is not
completed delivery.

## Stages

1. Verify branch authority per `git-operations.md` "Direction and approval":
   ask whether to create or switch only when not already authorized, and name
   the branch yourself.
2. Planning, by mode. Full: if no still-valid reviewed plan exists, run
   `agentplan`; the plan file stays local and uncommitted (principles §13).
   Discover: `agentplan` scope-only, probe with the user, then `agentplan`
   again for phases. Iterative: write a short scope note;
   its cross-family scope review is this workflow's plan gate.
3. Run `execute-plan` through every phase (Iterative: implement with the user
   in bounded passes) and commit.
4. Run the dev proof the plan named (`testing.md` "PR proof and regression
   scenarios") against the branch running in the approved dev environment,
   fix what it finds, and commit; its record goes in the pull request body.
   In Iterative mode the passes with the user may already have been that
   proof; the agent judges whether they covered the named surfaces and
   records what they did not. A gap the ask triggers leave open is recorded
   as incomplete, never called verified.
5. Run `rev` and commit its reviewed fixes.
6. Run `docs` to consolidate the branch's documentation — folding what
   passes the principles §13 bar from the local plan into canonical docs and
   deleting that plan file — then commit (this workflow authorizes it).
7. Verify the complete branch and the intended remote/branch target, and
   apply the principles §4 "Ship gate". Then push and open a pull request with
   a descriptive summary, verification results, and a dedicated section for
   any `rev.md` "Handling findings" Reported items (borderline calls, deferred
   §8-bar items, and unstated scale or architecture assumptions), per "PR
   status at delivery" above.
8. Run `babysit` on the opened pull request.

## Stop conditions

Stop only when a critical ambiguity makes safe progress impossible, when an
operation requires authority this workflow does not grant, or when `babysit`
reports incomplete delivery.
