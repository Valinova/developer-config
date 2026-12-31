---
name: performance
description: Profiles and improves runtime performance when the user invokes /performance or explicitly asks to make an application, service or workload faster or more efficient. CI and test speed belong to ci-speed.
---

# Performance

Invoking `/performance` directs an autonomous **Iterative** run of
`~/Development/developer-config/workflows/longrun.md` through a ready-for-review
PR and `babysit`. This authorizes the required branch, reviews, commits and
pushes. Never merge. Honor the user's scope, priorities and any requested
pause. If asked to audit first and stop, measure and report without editing
or publishing.

Create or resume one persistent goal. Include the original scope, deadline,
stopping criteria and requested delivery in its objective. Where persistent
goals are unavailable, carry that objective in the scope note.

Use Longrun's scope note and scope review in place of phased `agentplan`.
Run the loop below autonomously for its implementation and proof stages.
Follow `~/Development/developer-config/instructions/testing.md`, including
browser proof for visible changes.

## Time and check-ins

By default, start the loop immediately and work for **up to three hours**
including verification. Announce the limit and track wall time from setup.
Reserve time for verification, review and delivery. Never fill the budget
for its own sake.

User timing overrides the default. A plain duration like “3 hours” sets a
check-in. At that point, start nothing new, finish and verify the current
change, then report and pause. “Up to” sets a hard stop including verification.
“At least” sets a minimum for active exploration. Honor explicit check-ins
and hard stops. If blocked or out of useful work, explain any shortfall.

## Improvement loop

For broad work, **before the first edit**, rank high-impact journeys by
frequency and cost in the existing working or scope note. Start from the
user's priorities and available, already authorized usage and timing data.
Where evidence is missing, state which core workflows you inferred from the
product. Briefly justify any important exclusions. No telemetry setup is needed.

1. **Measure the strongest open lead.** Trace independent paths in parallel
   with subagents where useful. Profile realistic data sizes from entry to
   usable result, including everyday repeat actions and the next step.
   Weigh savings in time, bytes or calls against risk and maintenance cost.
2. **Pin behavior before editing.** Capture outputs and side effects at the
   changed owner's boundary and its affected callers. Prefer deleting needless
   work at the source. Before narrowing a subscription or caching a result,
   trace every dependency and pin the updates a caller could silently miss.
   Report proposals that change behavior, such as losing a selection or
   draft, without implementing them.
3. **Replay and compare.** Match workload, build settings, environment and
   cache state. Repeat enough to distinguish a gain from noise. Check the
   whole path for costs shifted to the next action. Exercise real edits,
   refreshes with changed data under the same ID, invalidation and sibling
   paths as applicable. Verify updates appear without forcing a reload.
4. **Rank again after every attempt, including failures.** Drop changes
   that regress behavior, lack a measurable benefit or leave freshness
   unproven. Keep measurements and outcomes in the same short note. Carry
   every open lead forward and rank it alongside new ones.

## Stopping and delivery

For narrow work, take the requested outcome to review once verified. For
broad work, **before final review**, account for each high-impact journey
with a representative measurement and outcome or a specific safety or access
blocker. Where material cost remains, measure which stage or work dominates
and probe plausible safe ways to remove it, or name what prevents that
probe. Ruling out one risky idea leaves the journey open. Code inspection,
passing tests and a ready patch cannot establish diminishing returns.

Return to step 1 while a plausible high-value lead remains safe to measure
or pursue. When ready to stop, give the scope note and evidence to Longrun's
cross-family `rev`. Ask the reviewer to challenge the diff and decide whether
the clear-cut, high-value opportunities in scope are reasonably exhausted.
Require a verdict even if no change survived. If the reviewer identifies a
credible missed opportunity, resume the loop and return to the same reviewer
with the new evidence and any changes.

Once the reviewer agrees, finish Longrun through PR checks. With no beneficial
diff, report the evidence and skip publication. If blocked or interrupted by
a limit or check-in, report incomplete work and where to resume. Never publish
unverified changes.

Report comparable before and after figures with units, what stayed correct,
what failed to pay off and any limits on proof. Distinguish estimates from
measurements. Briefly explain why you stopped and name the strongest
remaining alternative, if any.
