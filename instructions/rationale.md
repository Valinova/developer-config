# Rationale and incident archive

Not loaded into any session. Each entry is the story behind a rule that lives
in the instruction file named by its section heading; the rule points here as
`(why: rationale.md#<heading>)`. Headings are stable anchors — rename one only
together with its pointers. Entries hold stories, dates, and
measurements; a one-clause reason that clarifies scope or failure mode stays
inline with the rule. Never move the rule itself, or an action trigger, here.

## principles.md

### attention

Every question costs a context switch, and a batch of them costs the whole
review. Agents escalate because asking feels safer than deciding, so the
questions arrive as a list of "decisions" that are each a cheap, reversible
edit with one sensible default (2026-10-14, evals longrun: lane routing, a
one-row status reset, two weak verdicts; none costly to undo). The fix is
closing the decision first (sources, then simplicity, then a cross-family
review as tie-breaker) and reserving the ask for what only I can weigh, laid
out so the answer takes one read. §4's escalation bar is the autonomous
mirror of this rule.

### simplicity

A hardcoded value masks errors and drifts silently. Left unchecked, generated
code drifts toward over-engineering, which is why the "keep it simple" rules
apply while writing rather than in a later cleanup. Splitting one hard
function into pass-through wrappers lowers the line count and the lint score
while making the code worse. A senior engineer's "overcomplicated" is the
smell test because it is the review that actually happens.

### subtract

Agents tend to add surface when deletion would solve the problem. Earlier
guidance reinforced that tendency by permitting reserved slots and
discouraging removal of pre-existing dead code. §2 now makes subtraction an
explicit decision before adding. A coding agent's default is to add; the
counterweight is a senior engineer's smallest change, where deletion is a
result.

### agent-contributor

The next contributor is an agent that sees only the files it opened and
copies the nearest example. A design where the locally right edit is also
globally right survives that reader; one that depends on knowing a distant
second copy does not.

### agent-ui-parity

A form enforces most rules through what it shows: hidden, disabled, filtered or
clamped controls. An agent calls the write path directly and never sees the
screen, so every rule that lived only in a control became a bypass. A 2026-12
sweep of a calculator assistant found about 45, several of them losing saved
data. They had survived a large refactor because its proof compared the new
assistant with the old one, never with the UI. A rule in the shared write path
holds for every caller, including one nobody wired.

### parallel-worktree-wip

The user often works in parallel in the same worktree. An agent judged
uncommitted changes that did not trace to its task as agent overreach and
reverted them; they were the user's intentional in-progress work. Hence: never
revert, restore, stash, or delete unexplained worktree changes without
asking, and snapshot provenance before dispatching anything that can touch
the tree.

### agent-proposals

Agents should keep suggesting fixes as they work, but a bare unstaged edit is
the wrong channel: the snapshot rule above reads unlabeled dirt as the user's, so
mixing proposals into the tree destroys both his and the next agent's ability
to tell them apart. Proposals go in a labeled slot — `OUT_OF_SCOPE_FINDINGS`,
or a patch file named there — and land only when the user applies them. The
blast-radius trigger keeps the loop useful; without it the slot fills with
idle-pass noise nobody reads.

### pre-commit-gate

Proven 2026-07-17: the quick lint loop passed and CI failed. Quick linters
skip the custom/architecture rules — exactly the load-bearing ones — so a
quick pass says nothing about the full gate.

Two 2026-09-06 failures added "in your own shell, reading the exit code": a
phase was committed on a leaf's *report* that the gate was green while the
branch tip failed an architecture check the leaf had never run, and a
backgrounded `pnpm gate | tail` reported the pipeline's last stage, not the
gate's, pushing a red commit. A gate result is an exit code the invoker read,
not a claim.

### fail-loud

An obvious failure surfaced at dev time is cheaper than a silent wrong answer
observed in production days later.

### idle-pass

Doing work "just to do stuff" burns tokens and review attention. Idle-pass
output is worse than no output.

### issue-bar

The 2026-10-16 comment audit filed 34 issues; triage found 7 reachable by a
user and took two hours. The verification that sorted them (one Opus pass
reading code) is cheap enough to be the filing step. Two days later, eleven
open assistant issues traced to five roots; one rooted issue with a "done
when" list is what a reader can hold, a dozen symptom issues is not.
Three days after that format rule landed, twenty more issues complied with it
and still proposed guards, lints and types for defects nobody had observed: a
rule that gates format does not gate admission. Admission is now the rule,
and `issue-bar-guard.py` stops the hand at the moment of filing,
because a principle among forty is read only when something stops the hand.
The answer lives in the command (`BAR_CHECKED=<kind>`), not the issue: a
`Bar:` line in the body taught readers nothing they needed and crowded out
the sketch and done-when lines they do (2026-10-28).
Reachable prod risks need no repro to file: the audit's useful issues were
user-reachable, while speculative guards stay out.
The bar scopes done-when lines too (2026-10-30): one root grew into restyling
look-alikes that already read their owner, and the correction overshot into
cutting copies that disagreed. One test settles both: a line is a copy of the
rule or a symptom it settles. Demand suppressed by a weak feature still
counts as likely use.
Lines became the closing criteria (2026-11-04): 27 of 43 open issues carried
unticked boxes, and triage closed nine mostly done ones held open by leftovers
such as recounts and telemetry. PR proof and loud failure catch regressions, so
a line must be objective and settled by one PR, and leftovers never hold an
issue open.

### browser-cost

The cost of a browser session is not the tool schemas (they load on demand);
it is per call — every snapshot, screenshot, or network dump is thousands of
tokens.

### run-ephemera

A 2026-09-17 charter walk left `.claude-walk/` in a worktree: 8 Chromium
persistent profiles (one per retry) plus scripts and logs — 5.7k untracked
files, 263 MB, flooding source control for a week. Gitignoring it would only
hide the growth. The stated reason for in-repo placement ("scripts must live
in the repo to resolve modules") was false: a script can import a package by
absolute path from anywhere, which is what `playwright-walk.mjs` now does with
the machine's global install.

### entropy

Entropy is the accumulation of small "fine for now" compromises. Every change
either fights it or feeds it. Two patterns for one job is how rot starts. A
named compromise is manageable debt; a silent one is entropy.

### ui-drift

LLM-generated UI drifts toward putting everything on screen; that is a
defect, not thoroughness. Prose doctrine alone does not survive generated UI,
which is why a repeatedly violated UI rule graduates into a mechanical check
(§11). `<details>` is not where unjustifiable content hides. A raw UUID means
nothing to a user. A second route or `-v2` component rendering the same data
is a fork that rots both halves.

## testing.md

### test-strategy

A few complete user workflows with exact outcomes catch integration failures
that layers of mirrored unit tests miss. Flexible agent navigation can tolerate
UI movement without weakening those outcomes; it does not prove every path.
Useful reruns need maintained scenarios and honest evidence, not a mandatory
framework or CI job. Distinct numerical, permission and rollback edges still need
focused protection. The "seen failing" and "failure modes first" gates distinguish
that protection from tests that merely restate the code.

### test-shapes

A 2026-08-20 whole-suite audit (1,189 files) found ~15% of files violating one
of the six refused test shapes. Each shape is therefore a named finding class
with real instances, not theory. What each shape costs: a test that must
change whenever the implementation changes passes forever and catches
nothing; a mirrored literal makes the test a second owner of a production
fact and forces a test edit per production edit; a hand-rolled shim or
in-test reimplementation of a production rule passes while production drifts;
self-referential assertions let consistent-but-wrong pass; near-identical
`it()`s inflate count and wall-clock without signal; source-text assertions
pass broken code and break on reformat. A test that would never catch a
regression is just more code to maintain. A 2026-09-30 branch review still
found one behaviour tested 3–6x across files, pinned defaults, and a
wall-clock race guard: the doctrine existed, but no review step read past
"Shapes to refuse".

### test-proof

A 2026-11-29 whole-suite audit rewrote 742 tests under the full doctrine. An
opposite-family read found 146 of them (1 in 5) weaker, hollow or lost, and
breaking the code on purpose found 11 that could not fail; the authors' own
checks had passed every one. The usual defect was an expected value that still
came from the code under test, and a fixture role no role type contained
(98 uses) that read as "no role" and let permission tests pass for the wrong
reason. The seen-failing rule already existed, with its evidence allowed in
any commit message, and the audited repo's line-count ratchet accepted growth
on a free-text commit trailer: 252 of 845 commits carried one while 440
commits added 92,931 test lines in nine weeks. A rule that asks for a reason
gets a reason. `test-proof-guard.py` stops the hand at PR creation, the one
moment every branch passes, and puts the evidence where the reviewer reads.
It checks that the section exists, never what it says: content is the
reviewer's, and a hook that parsed it would be gamed or noisy.

## git-operations.md

### branch-switches

The user works across branches and worktrees in parallel. An agent switched
branch without asking and changed the directory under the user's feet mid-work.
The first rule asked before every switch, which also taxed the common case
where the user had directed a PR or a longrun and the branch was implied.
Hence: a directed deliverable authorizes the branch it needs; any branch or
worktree the agent chose on its own is asked for, and a worktree is created
only on the user's direction.

### worktree-identity

Worktrees share the main repo's `.git/config`. An agent ran
`git config user.*` inside a throwaway worktree and silently clobbered the
real identity for every checkout of that repo. Hence per-invocation `-c`
scoping only, and a `git config user.email` check after removing a scratch
worktree.

### remote-ops

Remotes may be authenticated, so a remote write will actually go through;
there is no sandbox catching a wrong push.

### rebase-over-merge

We are a small team with minimal conflicts, so rebasing carries little
resolution cost and keeps history linear and free of update-merge bubbles.

## model-selection.md

### effort

Knees (vendor benchmarks): Opus 5.5 at `medium` on
repo code and `high` on long agentic/terminal work; Sol at `high`; Astra
gains on every benchmark from `medium` to `high` and nothing past it; Fable
gains little past `high`. No family shows a notable `xhigh` gain — at best
≈+2 on agentic evals for 1.4–1.9x, and lower on merge-readiness evals,
where out-of-scope changes grow with effort. Sol above `high` is cheap and
gains a little (max ≈ Astra `medium` on FrontierCode Extended, 3.5 below it
on DeepSWE). These measurements are Sol 6; Sol 6.1 replaced it as the
Codex default on 2026-09-29, and Astra's margin shows only on deeply complex
work. Claude models stay capped at `high` because `xhigh` worsened results
in the user's use, even on complex implementations. Codex models may run
to `xhigh`: Sol is cheap and the user's experience favours `high`–`xhigh`;
Codex reviews run `high`–`xhigh`.

### session-effort

The user changes the interactive effort constantly with `/effort` depending on
the work at hand, and Claude Code saves each change as the default for new
sessions. So the value in `always/settings.json`
(`modelSettings.*.effortLevel`) and whatever a session happens to be running
at are transient TUI state, never the intended baseline.

### cross-family-review

Genuine cross-family review catches what same-family review misses: a
Claude pass over Fable-orchestrated code reliably finds nothing. So
Claude-authored work (Opus implements under Fable) goes to Sol 6.1 at the
gates (Astra when complex or cross-cutting), and Codex-authored work to Opus or, when complex, Fable.

### adversarial-bloat

Sep 11 – Dec 10, 2026, three repos, 834 PRs: bloat pushback rose 2.5× per
interactive session from mid-November. Six of the seven largest closed or
reverted PRs were over-scoped at the plan and redone 5–28× smaller
(pricing#1487→#1489, #1047→#1051); #823 passed an Astra review and two
CodeRabbit rounds at +3,027 lines before a 121-line commit replaced it, so a
diff review does not undo a plan's scope. A review's first pass was often
net-negative (pricing#1445 −549, MO#121 −52); later passes grew the diff
(MO#121 rounds 2–5 +1,865; proc#963 +1,056 overlapping filed follow-ups;
proc#967 three plan and five diff passes to +10.8K, replaced by proc#969 at
+4.6K under the same gates), with 41–59% of review-fix lines in tests. Two
causes sat here: about a third of review briefs carried the lens "what is
missing", which an over-building reviewer reads as "what to add"; and each
fix delta went back for a fresh review, so fixes drew findings and findings
drew guards.

### coderabbit

Every PR review spends the author's rolling allowance, which past its top
band refills one review an hour; the local CLI spends none. So a PR gets one
review, on the opening push, which sees the whole diff: a later delta is
small, sits on code that review covered, and re-reviewing it stalled rounds
for an hour. The CLI (`--deep`) caught about half of what the PR review did
on a PR-sized sample, so only a complex PR is worth waiting out a rate limit
for, and a simple one stands on its gate.

A review settles on CodeRabbit's status check, not on a review object: it
posts a review only when it has findings. On 2026-09-09 an agent polling for
a review object waited indefinitely on an already-clean PR.

### opus-browser-walks

Opus quota is normally available, so there is no reason to drop below it
for a browser walk.

### context-degradation

Cached tokens are cheap enough that re-sending a large prefix is never the
deciding cost. Context degradation is: a model's reasoning quality falls as
the window fills, regardless of how cheaply that window is billed (lost in
the middle; NoLiMa; Chroma's context-rot study; Anthropic's context
engineering guidance — verify citations before quoting). The two axes are
independent, and with Fable 5.1's cache pricing only the degradation axis
should drive the fresh-window decision. A `claude -p` process pays a fixed
cold-start floor of roughly 40K tokens (harness prompt + instruction
imports), which is why it never pays off for minute-scale tasks.

### native-agent-lane

Until 2026-10 a native `Agent` inherited the session's rung and window, so
delegating at a different effort meant a `claude -p` process. The `Agent`
tool now takes `model` and `effort`, and a non-fork agent starts from a fresh
window, which covers everything the `claude -p` lane was chosen for inside a
session. What the wrapper still has that the tool does not: a registry,
`--resume`, and a run that survives the session ending. That is the residual
in-session case; every other reason to use it from Claude Code is gone.

### grok-briefing

When the user names Grok (observed on 4.6), its own briefing habits apply; Claude-side
briefing and effort habits copied onto it degrade results.

## dispatch-bootstrap.md

### just-in-time-loading

Until 2026-09-06 every Claude Code session, subagent, and `claude -p` leaf
force-imported model-selection.md and codex-delegation.md (~4.1K words) though
most never dispatch. They became read-on-dispatch, matching how Codex and
Hermes already loaded them; the always-loaded bootstrap block keeps only the
triggers and the read rule so the rule can bootstrap itself (Codex review
condition). Grok Build's rules directory was relinked the same way.

### pipeline-proportionality

Agents were running `rev` on trivial PRs because "two gates, never skipped"
read as unconditional. The first fix scaled the rev gate's depth with the
change, but a scaled-down pass still dispatched a reviewer on every rev, so
adversarial review kept firing on near-every prompt. The gate therefore
moved from depth to need: decide first whether independent judgment adds
evidence (plan, pre-PR, or an unresolved critical issue), then its model and
scope. Simple testable work uses local checks; workflow names and fix loops
do not create review gates, and every pass reports whether it changed
anything. On 2026-09-07 the gate briefly moved inside `rev` (a local
self-review, with an external Validate step gated behind "External calls");
that made the orchestrator review its own diff and then triage a second
opinion of it, which was the noise source. Final decision: `rev` is one
independent cross-family review; the whether lives at the caller (`longrun`
always, otherwise the user's invocation); proportionality is the reviewer's
weight and rung, never skipping the review.

### heavy-verification-serialization

2026-09-06, three worktrees with two Codex implementers, one Claude reviewer,
one gate and one browser walk: the low-memory guard fired seven times in
ninety minutes, taking the waiters (`#waiter-orphaning`) and twice a running
gate with it.

The measurements were one machine's and are not reproduced here; their
portable shape is the ratio. A leaf in its verification phase, a full gate's
typecheck fan-out, and a dev server behind a walk are each *multi-gigabyte*,
within the same order as the editor's resident language servers — which stand
there all day, one set per open checkout. Two of those three at once is the
peak that trips the guard; the guard trips on the peak, with headroom still
showing on a sustained read, so no amount of apparent free memory licenses
overlapping them. Whether it reads available memory, cgroup pressure, or the
harness's own footprint is unknown; knowing the threshold would turn this
rule into arithmetic instead of a ban.

Capping the fan-out inside the repo (vitest workers, turbo concurrency)
helped and did not stop the kills, and serializing by hand still died once —
overlapped by a *reviewer* running its own suite, which no brief had
forbidden. That is why the bound is written into the brief
(`codex-delegation.md` §4) rather than left to the orchestrator's intentions.

## codex-delegation.md

### codex-stdin

Without `</dev/null`, `codex exec` blocks on stdin reading "Reading
additional input from stdin..." even when the prompt is passed as an
argument. In background / cron / subprocess contexts this hangs until a
timeout kills it. Passing the brief as a file via `$(cat ...)` keeps the
invocation readable and avoids shell-escaping bugs.

### dispatch-shell

Two incident classes: (1) a foreground timeout SIGTERMs the whole process
group (2026-07-16: killed a freshly dispatched run ~1min in; symptom: frozen
log, registry start event with no close); (2) a *background* task that is
stopped kills its process group too — if the dispatching shell is still
alive because a wait is chained after the dispatch, the detached worker dies
as that group's descendant (2026-07-27: a stopped
`codex-exec.sh && codex-wait.sh` background task killed a Pass-mid run ~18min
in). Codex workers now detach via `setsid`. The earlier `set -m`
own-process-group attempt killed the job and hung the wrapper on first field
use (2026-07-16) and was reverted. The PreToolUse hook
`always/scripts/foreground-dispatch-guard.py` (added 2026-07-22, extended
2026-07-27) enforces dispatch shape deterministically in every permission mode
including bypass.

### leaf-side-effects

2026-09-06: a phase 2 implementer pushed a half-built schema to a shared dev
slot with a codegen command no brief had forbidden. A leaf that is not told
which commands deploy, migrate, or write a shared environment discovers the
side effect by causing it — hence the brief's Do NOT list names them, sourced
from the repo's own environment docs.

### pattern-kill

2026-07-14: a `pkill -f "codex exec"` took down an unrelated session's task.
Parallel sessions' runs are indistinguishable by command line, so any
pattern kill has shared blast radius. A stalled task whose log is frozen
usually has no live process at all.

### parallel-limit

Max parallel Codex runs was raised from 2 to 3 on 2026-07-06 to
progressively test wrapper management at that scale. Provisional: revert to 2
if health checks start flagging `stalled` runs or wall-clock degrades.

### leaf-gates

On this machine the Codex sandbox fails the web build on port binding and the
repo's source-acquisition validation on spawning git, so those runs only burn
memory — four wasted gate attempts on 2026-09-05, each a memory peak. Hence a
brief never asks the leaf for a build or gate that needs network, port
binding, or git subprocesses.

### waiter-orphaning

2026-07-28: the `codex-wait.sh` background task is a child of the Claude Code
session, so a session restart killed the waiter while the detached codex run
continued unaffected and closed into a registry nobody was watching. Symptom:
a "stopped / no completion record" task notification for the wait call, then
silence. The harness's low-memory guard kills background waiters the same way
(2026-09-05: twice during a leaf's typecheck + build, on top of the editor's
language servers; 2026-09-06: seven times in ninety minutes —
`#heavy-verification-serialization`, where `ScheduleWakeup` polling per
"Waiter recovery" was the working fallback, at a turn every five minutes and
no instant notification). In every case the detached run is unaffected; a dead
waiter costs only the notification. `xhigh` reasoning stretches can go quiet
past the stall threshold, which is why STALE means "look at the log tail",
not "kill it".

### claude-exec-simplicity

`claude-exec.sh` is deliberately simpler than the Codex wrappers: `claude -p`
has no stdin hang, no sandbox, and can write `.git/`, so the wrapper needs no
stdin redirect and no sandbox flag — only the same git policy by brief.

## coding-orchestration.md

### dispatch-loop

2026-07-29: a Hermes session re-issued an identical background
`claude -p --resume` dispatch ~440 times over 59m43s (one every 6–10s, all
resuming the same Fable session) instead of waiting for the first run, which
had written its answer to disk in 7 minutes — each new spawn truncated that
output. Cost: ~3.4M output tokens plus ~275M cached input tokens, 4 spawns
hitting the monthly spend limit, concurrent resumes clobbering one session's
context, and an hour of user silence. A `/steer` was delivered and ignored;
only the user's `/stop` ended it. A behavioral note alone would not have
stopped it, which is why enforcement is a mechanical `pre_tool_call` hook.
`approvals.deny` cannot serve as a backstop: its fnmatch globs on the full
command string cannot distinguish background from foreground (verified
against `hermes-agent/tools/approval.py` + `terminal_tool.py`, 2026-07-29 and
2026-07-30).

## claude-conventions.md

### artifacts

The Artifact tool is biased to fire whenever something "could be visual";
left alone it wraps ordinary answers in rendered pages nobody asked for.

### prompt-cache-heartbeat

The Anthropic prompt cache on Claude Code sessions has a one-hour TTL
measured from the last request. A cache read costs about a tenth of an
uncached read, so one cold rebuild of the session prefix costs roughly ten
warm pings — for any wait shorter than about seven hours a heartbeat is
cheaper than letting the cache lapse (settled 2026-09-03). Fifty minutes, not
fifty-nine: the wake fires after the delay, then queues and runs, and the TTL
clock does not wait for that.

### tracked-file-edits

The safety prompt is Claude Code's own dangerous-removal check, which bypass
does not skip: it asks whenever it cannot parse a command the way the shell
will, `rm` or not (quote-, backtick- and `$`-heavy heredocs), and when an `rm`
target is the current directory. On 2026-10-09 an hour was lost when a
subagent's seen-red break, done with `sed -i` plus `cp` restores, stalled
silently on a prompt until a human noticed. Since 2026-11-23
`bypass-bash-approve.py` answers it and the rm guard decides what may be
deleted.

### plain-shell-commands

Claude Code's docs list a Bash command it cannot fully parse among the
actions no mode auto-approves, bypass included: a removal could sit in the
unread part, so no allow rule, PreToolUse allow or sandbox setting clears it.
A `PermissionRequest` hook does (seen 2026-11-23), so in bypass
`bypass-bash-approve.py` answers it; the rule stays for sessions and machines
where that hook is not running, where the prompt denies itself after two
minutes. `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS=1` also lets
`rm -rf ~` run unasked, so it stays unset (owner decision, 2026-11-22). The
docs do not say which constructs trigger the check, so the list is
conservative. The deny rules and the hook never read a script's contents; only
the rm guard sees an `rm` inside one. On 2026-11-22 a browser walker
stalled on a sign-in one-liner with a nested substitution and a subshell
fallback.

## SETUP.md

### mcp-on-demand

Deferred tool schemas hide only the schema text; Claude Code still spawns
every configured stdio MCP server at session start. Playwright's server
launches a Chromium of 10–15 OS processes per session that navigates, so the
cost scales with open sessions: on 2026-09-08 seven concurrent sessions with
Playwright at user scope tripped WSL's memory ceiling and stalled the WSLg
compositor. That is why heavy servers are a per-session `--mcp-config` opt-in.
