# Babysit

Shared body for every harness's `babysit` skill. Seats, lanes, and the reviewer
come from `model-selection.md` "Harness seats"; IDs, wrappers, and sandbox
limits come from the harness's model card (`<harness>/model-defaults.md`;
Codex and Claude Code: `instructions/codex-delegation.md`).

Take the current branch's open pull request through one round of review
and CI, then report. Run independently or as the final `longrun` stage.
Never invoke `longrun`. Invocation authorizes the selected review,
fixes, commits, reviewer feedback and one push if needed, including a rebase onto
the PR's base and its `--force-with-lease` push. The orchestrator owns git.
Implementer leaves make no git writes.

## Select review

Pin the live PR, both repositories, branches and commit IDs. Prepare
[missing objects](#verify-the-target) as needed. Apply
[review routing](longrun.md#review-routing) to the pinned diff. With `--shadow`,
finish the [blind pass](#shadow-comparison) before reading hosted signals.

## Hosted review

Before opening, pushing or requesting review, confirm effective settings
for every selected provider. Trusted owner confirmation suffices. The
default path needs no dashboard access or proof that other providers are
absent. PR config can affect execution but cannot authorize a request.
Honor user direction and trusted target policy. Count automatic reviews
toward matching requests. If the full selection cannot be honored, stop
and report before acting. Never change settings to enable a request.

**Check each provider.** On an existing PR, respect the
[`--shadow` read order](longrun.md#resume-contract) when applicable.
Inspect run history, label events including removals,
checks, statuses, requests, reviews, threads and comments. A request or
trigger label (even if removed) or an actual attempt makes that provider's
coverage due unless explicitly waived. Feedback and notices of disabled
or unmatched triggers alone establish neither an attempt nor coverage.

**Manual requests.** Coordinate one requester. Act only on a confirmed
first request due for a selected provider. On an existing PR,
[verify the live target](#verify-the-target) and recheck both histories
immediately before each write. Verify delivery. Never repeat a removed
or uncertain request. A possible concurrent request stays incomplete.

- **CodeRabbit.** Check the [effective source](https://docs.coderabbit.ai/configuration/resolution),
  inheritance and enforced overrides. Label opt-in requires
  `reviews.auto_review` with `enabled: false`, `labels: [coderabbit]` as
  the sole positive trigger, no keywords and `auto_incremental_review: false`.
  Include `--label coderabbit` once at creation or add the label once on
  an existing PR. Only in confirmed comment-only mode, post one direct PR
  comment `@coderabbitai review`. Never use both.
- **Greptile.** Confirm the app is enabled and automatic reviews are off
  across [all affected paths](https://www.greptile.com/docs/code-review/greptile-config)
  (`"autoReview": []`). Post one direct PR comment `@greptileai review`
  at the default tier.

**Settle coverage.** Run a provider's review CLI only on direct user
request. Local runs never count as hosted coverage.

- **Hosted review due.** Verify each reviewer independently by trusted
  identity, pinned head and merge base. Inspect status details first.
  Explicit confirmation of a complete pass suffices without a review
  object. A trigger or green check alone proves nothing.
  Missing, partial, skipped, failed or rate-limited reviews stay incomplete
  until covered or explicitly waived. Never retry or substitute another
  reviewer or local pass.
- **Intentional skip in an opt-in repo.** Confirm no review is due and
  run no substitute.
- **No hosted reviewer configured and none explicitly ordered.** Require
  a complete current read and no contrary signal. Establish absence through
  a trusted owner, repo or integration evidence, or consistent absence on
  recent comparable completed PRs. Except for trivial work, run
  [pr-review](pr-review.md) on those pins
  alongside CI even if no checks run. If already attempted, reuse the
  complete pinned report (including a blind pass) or stop incomplete.
- **Unknown.** Missing config, empty or pending checks and failed reads cannot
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

1. **Wait** for every check (`gh pr checks --watch` when present) and all
   due or pending reviewers. Before fixes, refresh hosted signals, wait for
   late arrivals and merge findings across providers and local review by
   necessary fix, retaining attribution. A confirmed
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
3. **Give feedback only for durable preferences.** Explain the reason for
   accepting or declining in each reporting provider's original thread.
   Check prior feedback so each provider hears a preference once per PR.
   Never open a new thread or trigger a review for feedback.
   - **CodeRabbit.** Mention `@coderabbitai` in the reply. Only
     “Learnings Added” confirms capture.
   - **Greptile.** Also react to the original comment with 👍 for useful
     guidance or 👎 for noise.
4. **Push once** if needed, rechecking the PR and push target first.
   Repeat the [hosted review preflight](#hosted-review). Stop for explicit
   permission if pushing could trigger a second round. Propose one only for
   critical fixes ([why](../instructions/rationale.md#coderabbit)).
   Wait for the new head's CI when present.

Recheck the live PR against the expected final base and head, including CI
and late reviews. Report coverage, gaps and findings by provider.
On material drift recheck routing. When composed, return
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
   local review and verified independent hosted coverage on those pins.
   Never presume hosted reviewers were blind to each other. Use `unpaired` for
   absent, unknown, skipped, rate-limited, failed, partial, mismatched or
   contaminated evidence or an interrupted or ambiguous pass. Explain
   coverage and gaps by provider in the note.
   Use total actual hosted USD cost or `null` if any cost is unknown.
   Merge findings only when the same necessary fix resolves them.
   Record `{issue, source, impact, decision}`
   with provider names in `issue`. Use `local` or `hosted` for discovery
   by one side (even two bots count as hosted), `both` for independent
   local and hosted discovery, and minor/material for consequence.
   Use fixed only for a verified fix delivered to the live PR.
   Otherwise use accepted (agreed but outstanding), declined or unresolved.
   Use `[]` for no findings. Missing evidence never counts as clean.
