# CodeRabbit

The trusted target policy and user direction authorize the request. A
proposed config cannot grant authority. Before opening or requesting, check
[which config CodeRabbit will use](https://docs.coderabbit.ai/configuration/resolution).
Trusted same-repo PRs can use the head file. Check the configured source,
inheritance and enforced overrides against the intended route. Resolve
uncertainty or conflicts before acting, including unexpected automatic spend.

For label opt-in under `reviews.auto_review`, require
`enabled: false`, `labels: [coderabbit]` as the sole positive trigger,
no keywords and `auto_incremental_review: false`. Follow
[review routing](../workflows/longrun.md#review-routing). Elsewhere
preserve existing automatic reviews.

For a selected manual CodeRabbit request, add the `coderabbit` PR label
once in a label opt-in repo. Only in a confirmed comment-only repo, post
one PR comment `@coderabbitai review`. Never use both. Agents follow
[review selection](../workflows/babysit.md#select-review) for authority
and request history.

One round per PR (why: rationale.md#coderabbit). Propose a second only for
critical fixes and run it only on the user's yes. No routine CLI pass.
An intentional skip never triggers a fallback. A missing, failed or limited
opt-in request stays incomplete until covered or explicitly waived.
Never retry an ambiguous request.

For **rate limits on legacy automatic reviews**, use the same tiers. A
prescribed skip or completed fallback settles this round only unless the
user explicitly requires hosted coverage. Trivial gets
no retry. Standard gets one CLI pass. Elevated waits for the window, then
requests `@coderabbitai review` only with authority for that request.

For an authorized CLI fallback verify local HEAD matches the pinned head
and use the PR’s actual merge base, including for stacked branches.

```sh
coderabbit review --deep --committed --base-commit "$merge_base" --agent -c ~/Development/developer-config/coderabbit/tests.path-instructions.yaml AGENTS.md
```

Triage like PR findings. Report the reason, reviewed scope and any gaps,
including no CLI or no comparison base. A skip or local pass never counts
as hosted coverage.
