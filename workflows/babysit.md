# Babysit

Shared body for every harness's `babysit` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`).

Take the current branch's open pull request through one round of review
and CI, then report. Run independently or as the final `longrun` stage.
Never invoke `longrun`. Invocation authorizes the review selected below,
fixes, commits, PR replies and one push if needed, including a rebase onto
the PR's base and its `--force-with-lease` push. The orchestrator owns git.
Implementer leaves make no git writes.

## Select review

Pin the live PR, both repositories, branches and commit IDs. Inspect all
checks, statuses, review requests, reviews, threads and comments for hosted
reviewers. Distinguish earlier results from current coverage.

- **Hosted.** Wait for all configured reviewers. Inspect CodeRabbit's
  status details first. “Review rate limited” means no review ran, even
  on a pass. Otherwise a pass with no review object is clean. Only
  [CodeRabbit policy](../coderabbit/README.md) decides fallbacks. Before a
  CLI pass, verify local HEAD matches the pinned head and the comparison
  starts at the PR's actual merge base, including for stacked branches.
  A prescribed skip settles CodeRabbit's part. Report why and what went
  unreviewed. Limits, delays, skips and failures never trigger `pr-review`.
- **No hosted reviewer.** Require a complete current read with no contrary
  signal. Establish absence through explicit confirmation from a trusted
  repo owner, trusted repo or integration evidence, or consistent absence
  across recent comparable completed PRs. Prepare the pinned objects below.
  Read and follow [pr-review](pr-review.md) on those pins alongside CI,
  even if no checks run.
- **Unknown.** Missing YAML, an empty or pending check list, or a failed
  API read cannot establish absence. Resolve uncertainty from the host or
  report incomplete.

## Verify the target

Babysit alone fetches missing objects from the verified PR source and
target as needed for the pinned review and integration checks. Re-read
the live PR before acting and again before pushing. Stop if it closed or
its identity, either repository or branch, or the remote head changed.

If the base tip moved, stop unless you can prove a fast-forward from the
last observed tip and the same unique merge base with the original head.
Keep the review on its original pins. Check upstream effects separately
through the integration step below, including any further advance before
push. Never repeat local review.

## One round

1. **Wait** for every check (`gh pr checks --watch` when present) and the
   selected review. Before fixes, refresh hosted signals, wait for any new
   reviewers and merge late findings with local results by cause. A confirmed
   CI failure goes to the fix pass. Stop on an unknown result or incomplete
   review. Verify the target and require the local branch and HEAD to match
   the reviewed head before edits. Protect
   [parallel WIP](../instructions/git-operations.md#parallel-wip).
2. **Integrate and fix.** If behind or conflicting, inspect upstream effects
   on affected contracts, rebase onto the current base and compare the
   resulting PR diff with the reviewed change. Stop on material differences
   beyond accepted fixes. Fix red checks and confirmed findings admitted by
   [Handling findings](rev.md#handling-findings) in one pass on the harness's
   implement lane. Return reported findings to the user. Verify locally,
   re-prove only affected paths per
   [PR proof](../instructions/testing.md#pr-proof-and-regression-scenarios)
   and commit.
3. **Teach CodeRabbit only.** Where an accept or decline reflects a durable
   preference, reply on its thread mentioning `@coderabbitai` with the reason.
   It confirms with "Learnings Added". Resolving threads and reactions
   teach it nothing.
4. **Push once** if needed, rechecking the PR and push target first.
   If CodeRabbit is active and `.coderabbit.yaml`
   lacks `reviews.auto_review.auto_incremental_review: false`, warn that the
   push will spend a second review. A second review needs the user's yes
   (`coderabbit/README.md`). Wait for the new head's CI when present.

Recheck the live PR against the expected final base and head, including CI
and late reviews. Distinguish the reviewed commit from fixes verified
locally. Report merge-ready only when the target matches, review is
settled, CI passes where present, principles §4 "Ship gate" holds and no
accepted finding remains open. Otherwise report what remains. Merge only
when the user directed "merge when ready" and named squash or merge commit.
