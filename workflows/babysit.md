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

Pin the live PR, both repositories, branches and commit IDs. Prepare
[missing objects](#verify-the-target) as needed. Apply
[review routing](longrun.md#review-routing) to the pinned diff. With
`--shadow`, run the [blind pass](#shadow-comparison) before reading hosted
signals. Then inspect label history including removals, checks, statuses,
requests, reviews, threads and comments. Wait for CI and all due reviewers,
including other providers and late arrivals. Standalone, never initiate
paid review without explicit direction.

- **Opt-in CodeRabbit.** Confirm [policy](../coderabbit/README.md).
  In `longrun`, recover the requirement from the pinned change and user
  direction even on a lost handoff. Standalone, tier alone creates no
  request. A current or removed `coderabbit` label, request or actual
  attempt makes coverage due. Explicit skips prevail.
  - On an existing PR, coordinate a single requester. GitHub adds a
    label without checking its history. If another run may be acting,
    leave the request incomplete. Immediately before
    writing, [verify the live target](#verify-the-target) and recheck
    run and PR histories for any prior request, label or attempt.
    Add the label once only for a required, confirmed first request.
    Never reattach or retry. Verify attachment and actual coverage.
    A missing or uncertain required label, request or review stays incomplete
    unless explicitly waived.
  - Only confirmed absence of a requirement means an intentional skip,
    without CLI or substitute `pr-review`. A notice that automatic reviews
    are off or labels excluded this PR proves neither attempt nor coverage.
    Wait for pending reviews and surface failures even without a label.
- **Hosted review due.** Verify current coverage. For CodeRabbit inspect
  status details first. A confirmed review pass can be clean without a
  review object. A label or green check alone proves nothing. “Review rate
  limited” means no review ran. Follow [CodeRabbit policy](../coderabbit/README.md)
  for limits. Missing, skipped or failed required reviews stay incomplete.
  Never switch to `pr-review` on delay, skip, limit or failure.
- **No hosted reviewer configured.** Require a complete current read and
  no contrary signal. Establish absence through a trusted owner, repo or
  integration evidence, or consistent absence on recent comparable completed
  PRs. Except for trivial work, run [pr-review](pr-review.md) on those pins
  alongside CI even if no checks run. If already attempted, reuse the
  complete pinned report (including a blind pass) or stop incomplete.
- **Unknown.** Missing YAML, empty or pending checks and failed reads cannot
  establish absence or an intentional skip. Resolve uncertainty or report
  incomplete.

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
   required review. Verify the target and require local branch and HEAD to match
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
   If the push could trigger another CodeRabbit review, follow
   [second review policy](../coderabbit/README.md) before pushing.
   Wait for the new head's CI when present.

Recheck the live PR against the expected final base and head, including CI
and late reviews. On material drift recheck routing. When composed, return
unmet gates to `longrun` before declaring readiness. Never restart a completed
round. Distinguish the reviewed commit from fixes verified locally.
Report merge-ready only when the target matches, review is
settled, CI passes where present, principles §4 "Ship gate" holds and no
accepted finding remains open. Otherwise report what remains. Merge only
when the user directed "merge when ready" and named squash or merge commit.

## Shadow comparison

`--shadow` authorizes one private comparison per head, even at low risk. CI and
configured reviews run normally. Never request, retry, skip or pay for a
hosted review because of shadow. Keep comparison data out of PRs and replies.

Keep the target repo, PR and original full commit IDs after fixes. Send one JSON
object per step from a private file outside the checkout. Store only approved
summaries, never secrets, patches, raw comments or transcripts.

```sh
python3 ~/Development/developer-config/always/scripts/review-shadow.py \
  "$owner_repo" "$pr" "$base" "$head" "$step" < "$private_json"
```

Check `~/.local/state/pr-review-shadow/<owner>/<repo>/<PR>/<head>/` first
(lowercase repo path). Verify identity and both pins. Reuse immutable
`risk.json`, `local.json` and `outcome.json` in order. Resume at the first
missing step only if still blind where required and certain that step
never began. Require run history confirming the frozen risk was the
orchestrator's actual decision. Treat advisory predictions, unknown origins
and uncertain attempts as unpaired. Never repeat discovery,
overwrite a record or backfill a prediction. On contamination, isolation,
classification or recording failure, report the unpaired gap privately and
continue ordinary selection. Preserve incomplete evidence where possible.
Never invent missing records or waive a required review.

1. **risk** — Before discovery and blind to hosted findings, freeze the
   orchestrator's actual tier on the pinned diff as `{risk, reason}`.
   Use low for trivial, normal for standard and high for elevated (critical
   for severe irreversible harm). Explain the consequence in one sentence.
2. **local** — Run fresh [pr-review](pr-review.md) on the same pins with
   its challenge and coverage checks. Keep discovery blind to the tier,
   reason, request decision, author and author claims, prior reviews and
   hosted signals even on resume. Freeze `{status, report}` (complete or
   incomplete, evidence and gaps) before reading hosted signals.
   Resume normal selection. A shadow gap alone never blocks settled hosted review.
   Validate claims against the pinned source and triage once in the usual round.
3. **outcome** — After the final live recheck or on early stop, record
   `{status, note, cost_usd, findings}`. Count late reviews only for the
   original pins, excluding fix commits. Use `paired` only for complete blind
   local and independent hosted coverage verified against trusted reviewer
   identity, the same head and the same merge base. Use `unpaired` for
   absent, unknown, skipped, rate-limited, failed, partial, mismatched or
   contaminated evidence or an interrupted or ambiguous pass. Explain
   coverage and gaps in the note.
   Use actual hosted USD cost or `null` if unknown. Merge findings only when
   the same necessary fix resolves them. Record `{issue, source, impact, decision}`
   using local/hosted/both for independent discovery and minor/material for
   consequence. Use fixed only for a verified fix delivered to the live PR.
   Otherwise use accepted (agreed but outstanding), declined or unresolved.
   Use `[]` for no findings. Missing evidence never counts as clean.
