# Adversarial Review

Shared body for every harness's `rev` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`).

Review the committed branch. This workflow IS the diff review
(`dispatch-bootstrap.md` "External calls"), independently runnable and also the
review stage composed by `longrun`; it never invokes `longrun` itself.
Invoking it authorizes the review at the chosen depth and the commits required
for the agreed fixes.

## Depth

Pick the lightest matching row of the rev-depth table in `workflows/longrun.md`
"Delivery pipeline modes" and announce it, with the reviewer seat and rung,
per "Announce-then-proceed preamble". The table owns what each row runs. The
chosen depth and scope travel in the reviewer's brief.

The principles audit reviews the implementation against the engineering
principles and the repo's `AGENTS.md`/`CLAUDE.md` guidance, in this order: what
the diff can delete or unify, then unproven claims, correctness, regressions,
and canonical ownership. Net code or surface growth out of proportion to the
goal is a smell to trace, never a cutoff: lines that earn their place stay.
Scope settled at the plan gate or by the user stays settled unless the
implementation diverged into a worse shape.

Check PR proof and its scenario decision against `testing.md` "PR proof and
regression scenarios". When tests, shared test harnesses, or mocks change,
read `testing.md` in full and judge the changes against it: a finding names
the concrete failure missed or the stronger test already covering it, and the
review checks the recorded seen-failing evidence and a shared harness's
sibling consumers. It reviews the diff, not the unchanged suite.

## External-review-only mode

When a caller invokes this skill as its already-selected cross-family reviewer
(today: Claude through `claude -p` from Codex or Hermes), run the
review at the depth and scope the caller's brief names, apply the clear-cut
fixes, return the findings that need a choice, and stop. Do not dispatch another
reviewer, stage, or commit. Discovery nesting follows `model-selection.md` "Subagent fan-out";
omission does not forbid it.

## Sequence

For a normal invocation, verify the branch against the user's direction
(`git-operations.md` "Direction and approval") before modifying files.

1. **Review.** Dispatch one cross-family reviewer at the harness's reviewer
   seat, rung per `model-selection.md` "Harness seats", at the
   chosen depth over the committed diff. It applies the clear-cut fixes itself
   (principles §3: one right answer), with no git writes, and returns the
   findings that need a choice. The orchestrator never reviews its own diff.
2. **Validate.** The orchestrator reads the fix diff and the open findings
   once, and notes each edit it rejects and each finding it would take under
   "Handling findings", with its reasoning.
3. **Align.** Resume the reviewer with those notes. The resume settles these
   findings and reads the fixes they produced; it does not review the diff
   again. What the two agree on gets the clear-cut default, and the reviewer
   applies it, reverting rejected edits. What they cannot agree on is reported
   or dropped under "Handling findings".
4. **Verify and commit.** The orchestrator runs the full check battery,
   stages exact files, and creates coherent descriptive commits. It does not
   push or open a PR.

## Handling findings

Reuse valid findings. Fixes are verified locally and by the reviewer's resume;
they never open a fresh review, at any depth. Another review runs only when a
separate gate requires it or the design under review was replaced.

A fix is admitted like any scope item, by consequence and reachability and
never by the reviewer's severity label: principles §6 "Speculative robustness
waits" decides whether it is built and §2's decision ladder how. A fix heavier
than what it protects, or one that draws a finding of its own, is the wrong
size: cut it back to a loud refusal or its follow-up, never guard it
(why: rationale.md#adversarial-bloat). A review finding alone does not justify
a test: `testing.md` "Authoring gate" decides.

Each finding ends one of three ways, so the PR stays an audit log worth
reading:

- **Applied:** clear-cut and clearly valuable. The commit is its record; a fix
  outside the task is also named as principles §3 requires.
- **Dropped:** a nit, or hardening that §6 makes wait, when it falls below
  principles §8's "observed, reachable, or deletes" bar. It stays out of the
  PR.
- **Reported:** a borderline call, an item whose right call depends on unstated
  scale or long-term architecture direction, or a deferred item that clears
  that bar (linked to its owning issue when one exists): in its own PR section
  under `longrun` — naming the default taken and what would flip it — otherwise
  in the final report.

The final report states what each pass changed; a pass that changed nothing is
reported as such, never hidden — that is the signal to lower the default next
time (why: rationale.md#cross-family-review).
