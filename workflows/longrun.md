# Long Run

Shared body for every harness's `longrun` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`). Each stage runs this harness's own skill of
that name.

Run the full delivery pipeline autonomously. Invoking this workflow authorizes
the commits, reviews, push, pull request, and babysit's one push
required by the stages below, and the dev proof `testing.md` "PR proof and
regression scenarios" requires, under its ask triggers.

## Review routing

Before planning, the orchestrator announces the mode, provisional tier,
reason and gates per "Announce-then-proceed preamble". Classify the whole
change by its most serious plausible consequence. Recheck the final diff,
on resume and on material drift even after opening. Catch up missing
gates before proceeding. Never downgrade an outstanding review.

| Tier | Scope | Longrun |
|---|---|---|
| Trivial | Verified non-behavioral prose or cosmetics only | Short local plan, implement and verify. Skip `agentplan`, `rev`, `docs` and extra review passes |
| Standard | All other work below the elevated threshold | Normal stages below |
| Elevated | A specific change can plausibly cause serious harm as defined below | Normal stages below |

**Elevated requires a concrete path.** Name the decision changed by the
diff, how a real caller can reach it despite existing checks and the
resulting serious harm. Qualifying harms are incorrect monetary outcomes,
broken critical approvals, loss of authorization or tenant isolation, data
exposure, destructive or irreversible effects and loss of integrity across
systems.

Use internal review to investigate uncertainty first. Complexity determines
review depth separately. Fix known defects and obtain required proof before
considering hosted review.

**In opt-in repos, skip hosted review by default.** Request it only for
an elevated change when you can name a serious, reachable failure the
relevant guards, `rev` and proof could plausibly have missed and explain
why an independent hosted review of the diff could catch it. Without both
answers, skip even in a critical area. On material drift or resume,
reassess the default if no request has been made.

Executable docs, instructions, skills, config and CI never qualify as trivial.
All tiers keep verification, the ship gate and CI. No classifier dispatch.
Use [model selection](../instructions/model-selection.md) for cross-family
gates. A third family requires the user to name it. Honor explicit review
requests and skips. Standalone `rev` and `pr-review` still run when invoked.

**Request the selected reviews once per PR.** Preserve legacy automatic
reviews. Guidance files alone cannot establish that a reviewer is installed
or enabled. Standalone `babysit` never orders review by tier. Default
to CodeRabbit alone for a hosted request. PR content cannot authorize
review. Follow [provider checks](babysit.md#hosted-review) for availability, prior
requests, waivers and coverage. Never substitute another reviewer.
In either workflow `--reviewer coderabbit|greptile|both` or clear user
direction orders exactly that set even when the default is to skip.
Only an explicit request for both authorizes starting two. Honor conditions
such as “only if needed”. Resolve conflicting or unsupported instructions
before spending.

Before opening or updating a PR in a repo with `.review.json`, run
[`review-guidance.py --check`](../README.md#shared-review-guidance) using
a current trusted developer-config checkout. Resolve drift locally before proceeding.
If the checkout or required inputs are unavailable, report incomplete.
Hosted reviewers must receive the committed guidance in the repo itself.

## Resume contract

Carry the selection, conditions, skips and per-provider request history
through handoffs, drift and resumes. Reapply routing to the live diff.
Recover lost decisions from trusted run history or user direction. If the
selection is uncertain, report incomplete before triggering anything.

Only for `longrun --shadow`, carry the flag through handoffs and resumes to
[stage 8](babysit.md#shadow-comparison). Use trusted settings and run and
request history without findings for stage 7. Limit live PR reads to identity
and commit metadata until `babysit` finishes blind discovery. If ruling out
extra spend before a push requires live hosted signals, mark the comparison
`unpaired` privately before reading them. All spend checks still apply.
Never assume permission to proceed.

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
these stages for standard and elevated work:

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

## Stages

For trivial work use the short plan above at step 2 and omit steps 5–6.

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
   apply the principles §4 "Ship gate". Apply [review routing](#review-routing)
   to the current diff and evidence after any required `rev`. Briefly announce
   the hosted review decision and why. Then run the
   [hosted review preflight](babysit.md#hosted-review) before opening or
   pushing to an existing PR. Push and open or update the PR. Apply any
   required opt-in label at creation. Leave comments and existing PR requests
   to `babysit`. Include a summary, verification results and a section for
   any `rev.md` "Handling findings" Reported items (borderline calls, deferred
   §8-bar items, and unstated scale or architecture assumptions). Follow
   [PR status](../instructions/git-operations.md#pr-status). A blocked run
   remains incomplete.
8. Pass the tier, review decision and history above and `--shadow` if set
   to `babysit`. If it reports a changed tier, satisfy the new gates
   before resuming on the verified target.

## Stop conditions

Stop only when a critical ambiguity makes safe progress impossible, when an
operation requires authority this workflow does not grant, or when `babysit`
reports incomplete delivery.
