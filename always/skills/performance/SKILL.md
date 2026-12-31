---
name: performance
description: Profiles and improves runtime performance when the user invokes /performance or explicitly asks to make an application, service or workload faster or more efficient. CI and test speed belong to ci-speed.
---

# Performance

Rank journeys → measure → change one thing → verify → rank again.

Follow the user's scope and priorities. For an audit only, measure and
report without editing. Honor repo rules and approval boundaries.
Follow `~/Development/developer-config/instructions/testing.md`, including
browser proof for visible changes. When using a goal, include the original
scope and stopping criteria below in its objective.

`/performance` alone never authorizes a commit, push or PR. If the user
requests PR delivery, follow the Iterative gates in
`~/Development/developer-config/workflows/longrun.md` within the granted
authority. Use a scope note in place of phased `agentplan` and run
cross-family `rev` before opening the PR. Give that review the evidence for
stopping and ask it to challenge missed high-impact journeys alongside the diff.

## Time and check-ins

By default, start the loop immediately and work for **up to three hours**
including verification. Announce the limit and track wall time from setup.
Reserve time to verify each change. Never fill the budget for its own sake.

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

## When to stop

Stop when a narrow request is met. For broad work, **before final review,
push, PR or declaring completion**, account for each high-impact journey
with a representative measurement and outcome or a specific safety or access
blocker. Where material cost remains, measure which stage or work dominates
and probe plausible safe ways to remove it, or name what prevents that
probe. Ruling out one risky idea leaves the journey open. Code inspection,
passing tests and a ready patch cannot establish diminishing returns.

Return to step 1 while a plausible high-value lead remains safe to measure
or pursue. Stop early once none remain. If a time limit or check-in interrupts
the loop, report incomplete coverage and what remains.

Report comparable before and after figures with units, what stayed correct,
what failed to pay off and any limits on proof. Distinguish estimates from
measurements. Briefly explain why you stopped and name the strongest
remaining alternative, if any.
