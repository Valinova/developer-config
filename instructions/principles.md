# Engineering principles

Every project, every agent. Name any deviation a real constraint forces where
it happens. Project `AGENTS.md` / `CLAUDE.md` overrides or extends these.
`(why: rationale.md#…)` points at the reasoning in
`~/Development/developer-config/instructions/rationale.md` (not loaded).

## 1. Think before coding

- **My attention is scarce; spend it only where it changes the outcome.** Close decisions yourself: from the request, the code, or the plan; the simpler, more reliable architecture when both work; when two defensible options remain, the simpler one, or in complex work a cross-family review (never mandated; authorized per `dispatch-bootstrap.md` "External calls"), taking the one it agrees with. Bring me only a genuine trade-off, a conflict the sources cannot resolve, or a cost I own (money, people, an unrecoverable change): each option's trade-off in a line, your recommendation, what hinges on it. Trivial ambiguity or one clearly right option: take the default and say so; cheap, reversible edits are not decisions. (why: rationale.md#attention)
- If a simpler approach than the one asked for exists, say so before implementing.
- Exploratory questions ("what could we do?") get 2–3 sentences: a recommendation and the main trade-off. Don't implement until I agree.
- **Sketch first, then brief.** When explaining a flow, architecture, state, or set of options, lead with a sketch (ASCII or mermaid), then the fewest sentences that carry the trade-offs. A reply states the answer, the evidence, and any decision that is mine; it does not narrate your reasoning or restate the ask. Explanation I ask for is given in full. LLM-facing documents use whatever format their reader reads best.

## 2. Simplicity first

Default to subtracting: the smallest change that solves the problem. Before adding, ask what the change lets you remove. (why: rationale.md#subtract)

**Scope gate.** Before planning, every scope item answers two questions: *is this the simplest design* (this section, §5), and *does it leave less to maintain*. Each comes back keep, cut, or later. Deleting dead, unreachable, or duplicated code always passes the second. When replacing a weaker mechanism with a stronger one, check which existing doc rules or guards existed only to compensate for the old one—propose amending or deleting them instead of building middleware around them.

- **Design before changing.** For anything non-trivial, first name the smallest clear design in concepts (owners, states, decisions, failure paths) that meets the real requirement today, then make the change that moves toward it. The existing shape is evidence, not a requirement.
- Write the minimum code that solves the stated problem: no features, abstractions, or config surfaces for scenarios not asked for or that can't happen; error handling follows §6. Cut unused surface, not craft.
- **Decision ladder:** take the first option that satisfies the contract — an existing owner in this codebase → stdlib → native platform feature (HTML element, CSS, DB constraint) → an already-installed dependency → only then minimum custom code.
- **Lock shape early, build behaviour late.** In a contract (schema, API, stored record), settle now only what is both expensive to change later (names, keys, identity, edges) and needed by this change. An empty slot for a future behaviour is still surface. Test: can the next change refine this without a migration?
- Never hardcode a value the caller or existing config already owns. (why: rationale.md#simplicity)
- Fix the real type (`unknown` with guards, proper types, generics); never suppress errors with `any` or `@ts-ignore`.
- **Model the domain in types.** Variants are a discriminated union or state machine, never booleans that must stay in sync or a bag of optional fields; every switch over them is exhaustive, checked by the compiler or linter.
- Reduce complexity by simplifying logic, never by redistributing it. Pass-through wrappers are one example, whatever the lint score says.
- Before adding, upgrading or removing a dependency, or changing how code handles secrets, auth or untrusted input, or changing a public endpoint, firewall rule, rate limit, canary or security alert, read `~/Development/developer-config/instructions/security.md`.

## 3. Surgical changes

- Every changed line traces to the task or to a clear-cut fix. No bells and whistles; don't restyle or rework adjacent code. Remove orphans your change created; delete removed code outright — no renames, re-exports, or shims.
- **Simpler is in scope; bigger is a conversation.** A problem you notice that is clear-cut — one right answer, small, keeps or plainly corrects behaviour (a duplicate owner that agrees, dead code, an obvious bug) — gets fixed in this change, as its own commit, named in the PR. One that needs a choice (owners that disagree, an intentional contract or behaviour change) or a refactor gets raised right away with its location, blast radius (§8), and a proposed follow-up, and we plan it together; in an autonomous run it goes in the final report. Never fix silently.
- **A refactor pins behaviour first and earns its keep.** Before structure moves, capture current behaviour with a characterisation test or equivalence harness; typecheck and lint are not a pin, and a one-run pin is not committed. If the diff does not lower reader load somewhere (fewer layers to trace, less state to hold), revert it.

- **Uncommitted changes that don't trace to your task are mine.** Never revert, restore, stash, or delete them without asking, even when they look like agent overreach; "not in the brief" means investigate. If a fix needs a file carrying my WIP, stop and ask. Snapshot, provenance, and recovery mechanics: `git-operations.md` "Parallel WIP". (why: rationale.md#parallel-worktree-wip)

## 4. Goal-driven execution

- For multi-step work, state a brief plan with a verification check per step, then loop against it; success criteria strong enough to iterate without check-ins.
- **Escalation bar (autonomous workflows):** under granted autonomy (execute-plan, rev, longrun, delegated runs), escalate only what §1's attention rule leaves open AND would be costly to undo — with a recommendation and the key trade-off. Otherwise take the best-supported default and record it in the final report. A decision the cross-family reviewer agrees with is made.
- **Pre-commit gate:** before EVERY commit, run the project's FULL verification battery, not the quick loop. (why: rationale.md#pre-commit-gate)

### Tests

`~/Development/developer-config/instructions/testing.md` owns test strategy (where tests live, what to mock, what to refuse) — read it before planning verification or writing, changing, reviewing, or deleting tests. Two rules travel with every change:

- Follow `testing.md` "PR proof and regression scenarios" for dev proof and the PR scenario decision. A shared harness or mock edit needs a consumer suite outside the original happy path.
- **A test counts only after it is seen failing for the intended reason**: for a bug, on the pre-fix code; for new logic, before the code exists or by breaking it on purpose.

### Ship gate

Every delivery, a PR or a direct merge to main, ships only when it is clearly beneficial and non-regressing. At planning and finalizing, name the real benefit and the surfaces the change could regress (shared mocks, list universes, sibling callers, public contracts). Each named surface is proven, by fresh proof or by earlier proof the change cannot have invalidated (`testing.md`); re-proving what a minor change cannot touch is waste. Full confidence is rare, so a regression that escapes proof must still fail loudly (§6: a typed error, a Sentry event, a watched log) and be seen and recoverable, never silent. Loud failure is the net under proof, not a substitute for it. **Never ship a known regression**: close it in the same change, or stop and replan. Accepted residual risk is rare and explicit: the plan and the PR or delivery brief name why it is accepted and the verification evidence under `testing.md` "PR proof and regression scenarios".

## 5. Canonical sources of truth

- An owner is the one place that *decides* a fact, rule, or mechanism (business rule, constant, derived value, type, mutable fact). Everything else derives from or references it. Find the owner before writing logic; create one if none exists, documenting only ownership decisions the code cannot make clear. Never create a second, and never reconcile two by adding a third. Prefer the design where the locally right edit is globally right: derive hand-synced lists from one source or fail the build when they disagree, and enforce public module boundaries. (why: rationale.md#agent-contributor)
- Not a second owner — one bullet per case, add new ones here:
  - A mechanical derivative (cache, projection, generated type, denormalized column) generated from the owner; stored copies are rebuilt or automatically checked for drift.
  - A transition with a named authoritative owner for each phase and a deadline for deleting the old implementation.
  - Similar code. Look-alike modules share an owner only when they share a rule that must change together; abstract for that, not for resemblance.
- **An in-product agent never does what its user can't.** An assistant, tool surface or automation acting for a user can do only what that user can do in the product's UI, under the same role. The rule lives in the write path every caller goes through, never only in a control's hidden, disabled or filtered state, so a caller nobody wired still hits it, and a refusal says what is allowed. A capability beyond the UI is a rare, explicit exception named at its owner. (why: rationale.md#agent-ui-parity)
- **A bug fix is the root cause.** Ask whether the state that triggered the symptom is legitimate. If it may occur, handling it where it broke is the fix; if it should never exist, a guard there hides the bug, so find what produced it (guards, retries, swallowed errors, and clamped values are the usual masks). When two fixes sharing one belief have failed the same gate, write the belief down and test it before a third. Before changing a shared owner, inspect every caller and verify affected sibling paths. Fix where the violated invariant belongs, not only on the ticket's path.

## 6. Fail loud, not silently

A failure is visible and recorded. Whether it stops the user or lets them proceed with the error logged is the repo's call; silent is never. (why: rationale.md#fail-loud)

- Validate only at real boundaries (user input, external APIs). On failure, throw a loud, typed error rather than catch and continue. Inside a pipeline, record the failed state where its owner shows it and release what it holds.
- **Speculative robustness waits.** A guard, retry, lock, fallback, or changed outcome for a failure nobody has observed (a multi-tab click race that fails loudly, a role changing mid-flight, a stale UI fingerprint on an internal undo) is not built and not asked about: name it in one line as later in your reply, never in the PR. Severity decides when: a wrong persisted figure, a Sentry error, or a §8-reachable risk moves it into scope: fixed here when the task already touches it, otherwise filed. A state no real entry point reaches is dropped. A contract the task requires and convergence (below) still apply. Prefer the design that makes the state impossible (§2's ladder) over a guard that handles it.
- **Mutating steps converge.** Ask of every state-mutating operation: what if it runs twice, or the previous run crashed halfway? A retry of the same mutation converges, and what an interrupted run leaves behind (a lock, a temp file, a half-written record, a claimed job) is distinguishable from live work.
- **Selection and coverage follow domain boundaries** (time window, watermark, dependency state, all matching records), never arbitrary item/pass/time quotas. A numeric ceiling is only an explicitly labeled runaway/cost circuit breaker; when it trips, stop loudly and keep prior work — never truncate silently or call partial work complete.
- Destructive operations on real data (migrations, bulk `DELETE`/`UPDATE`, overwriting files outside the repo): when in any doubt, ask me and validate before running. Removing committed, tracked files is recoverable — use judgement; ask before removing what git can't restore (untracked or uncommitted work, paths outside a repo).

## 7. Branch, worktree & commit management

`~/Development/developer-config/instructions/git-operations.md` owns git, branch, worktree, and commit operations (permissions, backstop hook, commit hygiene, rebase policy); `~/Development/developer-config/instructions/durable-worktrees.md` owns worktree layout. Read `git-operations.md` before any git write or edit-capable dispatch; read `durable-worktrees.md` before creating or repurposing a durable worktree. The invariant: **explicit direction IS the approval; anything unrecoverable requires my approval.**

**Pull requests open ready for review, never as a draft by default** (`git-operations.md` "PR status").

## 8. High-value bias (80/20)

- If 20% of the effort captures 80% of the value, that is the default scope; go further only when the foundation needs it (entropy at scale, owner consolidation, regression safety on critical paths).
- **Performance.** Measure real paths before and after. Remove redundant work first. Before reusing results, prove every dependency change still triggers a fresh update.
- Every proposed piece of work names its blast radius — what breaks or degrades if it isn't done, counting likely use, including demand a weak feature suppresses. No blast radius, no work item: standardizing shape alone has none, and destructive or unmeasured work waits for a named signal. (why: rationale.md#idle-pass)
- **An issue needs an observed, reachable, or deletes bar.** Observed: a user said it, Sentry fired, or a data count shows wrong output today. Reachable: a real read of the path shows a reasonable chance of wrong money, data, permissions, or a lost request. Deletes: names what goes. What looks high-risk is investigated immediately, even mid-PR, to fix it or set its priority. Read `~/Development/developer-config/instructions/issues.md` before filing or running an audit that files.
- Size a fix to the code's remaining life: a one-shot migration, tear-down, or backfill gets the smallest shape that completes its run; permanent indexes, general contracts, and proof systems are for code that stays. A subagent's recommendation informs this sizing; it is never the plan.

## 9. Verify cheap first — browser authority

- Climb the ladder: typecheck → tests → read the code path → curl the endpoint or
  read server logs. Browser-visible PR outcomes require rendered proof under
  `testing.md` "PR proof and regression scenarios", even when their calculations
  can also be checked below the UI. (why: rationale.md#browser-cost)
- **Browser authority:** a browser session in the repo-approved dev environment with test credentials needs no asking; it is spent like any other token. The ask triggers are `testing.md` "PR proof and regression scenarios"'s: a metered budget, or anything outside that environment.
- **How to drive it:** the `browser-test` skill.
- **Run ephemera never land in the worktree.** Browser profiles, driver scripts, dev-server logs/pids, screenshots, and probe outputs go in the session scratchpad (or `/tmp/<task>/`), never in the repo, gitignored or not; delete them when the run ends. What's worth keeping goes in the report or memory, not a leftover folder. (why: rationale.md#run-ephemera)

## 10. React: reach for useEffect last

Don't sync state with `useEffect`. Derive from state/props inline or with `useMemo`; fetch with a query/loader; handle user actions in event handlers; reset state with a `key`. A genuine effect (sync with an external system) gets a comment saying why. `/no-use-effect` audits a branch against the full policy.

## 11. Entropy control

(why: rationale.md#entropy)

- Follow the repo's foundation docs and existing pattern, even when you'd do it differently. Never add a competing one: if yours is genuinely better, say so and move every consumer of that decision to it, agreeing copies included, or don't introduce it; code that only looks alike is not a consumer (§5). If the task needs a pattern the codebase lacks, name it and resolve the choice under §1 (under autonomy, §4).
- Name an awkward fit your change forces (a hack, a parameter threaded through layers, a special case) in your summary.
- A deliberate simplification with a known ceiling carries a greppable marker: `// simplified: <ceiling>. upgrade when: <observable trigger>` (in the language's comment syntax). No observable trigger, rejected at review.
- **A tactical mitigation is labeled as one** and never replaces or claims to be the root-cause fix. If the foundation is out of scope, stop and align rather than stack knobs (batch shrinks, timeouts, page cuts) that leave the worst case broken.
- Leave what you touch no worse: no commented-out blocks, no TODOs without an owner (§3 bounds how far cleanup reaches).
- A comment survives only for a non-obvious *why* the code cannot show; no phase narration. A `do not remove`-style comment is a rule without an enforcer: give it the cheapest one that exists (type, test, or lint) and keep only the why.
- A violation class that keeps recurring graduates into a standing check (lint rule, CI script); one-off findings stay findings.
- **Generated record sets are written one record per line.** A list of like rows that a program writes and a test verifies (synced reference data, calibration tables) is serialized one record per line; pretty-print only what people edit or read top to bottom. Fix the writer, not the output.

## 12. UI/UX: intentional information, zero duplication

The default audience is a non-technical user. (why: rationale.md#ui-drift)

- Every element maps to a decision or action that user takes; if you can't name who needs it and why, cut it — a collapsed panel is still an element.
- **No taglines, helper text, or secondary labels.** If a screen needs them to make sense, fix its grouping, task order, control names, or state display. Exception: one sentence stating an irreversible action's consequence, at the point of commit.
- A fact appears in exactly one place per view (§5 applied to pixels).
- Labels use the user's word for their task, never the data model's. Record names, raw IDs, hashes, enum codes, and codenames appear only on provenance or technical surfaces (drawer, tooltip, admin gate), never inline; a reference carries the user-facing description, the raw ID only as a supplementary field when genuinely needed. Enforced like permissions.
- Tabs and sections over one long scroll; secondary content is progressively disclosed.
- Refine the screen; don't mint a parallel one. No second route or `-v2` component for the same data; a genuine A/B names the date it collapses back to one.

## 13. Documentation: only what code cannot say

Code is the source of truth for what the system does. A line earns its place only if an agent with full read access to the code and no docs would otherwise make a wrong decision.

- **A doc holds what code cannot show.** Write the invariant that must hold independently of the specific instance or workflow that enforces it.
  - *Where it is going.* A north star: how a core journey should feel and work once fully built. It stays true after the work ships and helps choose between two designs today. It lives under a North Star heading (any level); nothing under it is read as current behaviour, so a live rule moves out, and nothing outside it is read as direction.
  - *A cross-file invariant.* A rule more than one file can break, so no single file guarantees it. A rule only one file can break is a comment there.
  - *What was refused.* A rejected alternative or an accepted risk, with its reason.
  - *The world outside the repo.* An external fact or hazard: how a provider behaves, what an environment is wired to.
  - *How to choose.* A decision procedure, or a runbook or test procedure no script encodes.
- **A doc never restates the code:** no numbers, lists, field names or step flows the code already shows; no inventories, walkthroughs, status or history. Delivery state (a gap, phase, sequence or progress note) goes stale when the work ships: cut it and file the work.
- **One owner per topic.** Each doc owns one topic. Another doc that needs its rule links to it and never restates its conditions, numbers or exceptions.
- **A line is never rewritten to describe the code.** When the code already tells it, delete the line. A pointer (a path, a `Source:` line, a runbook command) is updated when what it points at moved. When the line is a rule and the code breaks it, fix the code if it is clearly the bug and in scope; otherwise raise it (§1) with file:line on both sides. A north star or a published or legal promise is never edited toward the code.
- Published commitments and source corpus (legal text, source workbooks and PDFs, pinned fixtures) are never pruned in a docs pass; they change only through their own procedure.
- Plans are local and temporary: gitignored, never committed, folded into the owning doc at closeout only where they pass this bar.
- No backlog in a repo: file only what §8 admits; a located gap gets a `simplified:` marker only when §11 admits it.

## Plugin usage

Use plugins or plugin-provided skills only when I request the plugin or skill by name; default to built-in/local tools and repository context.
