---
name: performance
description: Profiles and improves runtime performance when the user invokes /performance or explicitly asks to make an application, service or workload faster or more efficient. CI and test speed belong to ci-speed.
---

# Performance

Trace → measure → change one thing → verify → profile again.

Follow the user's scope and priorities. For an audit only, measure and
report without editing. Honor repo rules and approval boundaries.
Follow `~/Development/developer-config/instructions/testing.md`, including
browser proof for visible changes.

`/performance` alone never authorizes a commit, push or PR. If the user
requests PR delivery, follow the Iterative gates in
`~/Development/developer-config/workflows/longrun.md` within the granted
authority. Use a scope note in place of phased `agentplan` and run
cross-family `rev` before opening the PR.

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

1. **Find the hot paths.** Within the user's priorities, rank journeys by
   frequency and cost using available, already authorized usage and timing
   data. Where evidence is missing, infer key journeys from the app and say
   what you inferred. No telemetry setup is needed. Trace independent paths
   in parallel with subagents where useful. Profile realistic actions and
   data sizes from entry to usable result. Weigh likely savings in time,
   bytes or calls against regression risk and maintenance cost.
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
4. **Re-profile after every attempt.** Use each result, including a failed
   hypothesis, to find the next bottleneck. Drop changes that regress behavior,
   lack a measurable benefit or leave freshness unproven.

Stop when a narrow request is met. For broader work, check the next most
important journey in scope before concluding that no meaningful low-risk
gains remain.

Report comparable before and after numbers with units, what stayed correct,
what failed to pay off, and the evidence for stopping or any limits on proof.
Distinguish estimates from measurements.
