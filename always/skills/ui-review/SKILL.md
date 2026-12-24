---
name: ui-review
description: Reviews a web app's UI in a real browser for usability, accessibility and craft — one screen read-only, or a full-app pass that fixes the clear-cut findings in a PR and brings the rest back as a before/after decision sheet. Use when the user explicitly invokes "ui review" or "ui-review", or asks to review, audit or polish an app's UI or UX. Not for building new UI from scratch (frontend-design does that) and not for reviewing a diff's code.
---

# UI Review

Hand-rolled from the core of pbakaus/impeccable (critique, audit, craft floor,
Operate mode, detector rules); nothing installed. `principles.md` §12 and the
repo's own UI rules win wherever they disagree with this skill.

Two modes, from the invocation argument:

- **`<screen or route>`**: review that screen read-only and report. No fixes.
- **`full`**: the whole-app pass below, delivered as a PR plus a decision sheet.

## Before anything

- Read the repo's `AGENTS.md` / `CLAUDE.md` for: the dev command and port, the
  approved dev environment and how to verify it, the agent sign-in path, UI
  vocabulary rules, and i18n rules. No agent sign-in path, or sign-in needing
  the user's hands: stop and say so (`browser-test`).
- Use the `browser-test` skill for every browser step. One dev server for the
  whole run, started and stopped by the orchestrator; never by a leaf.
- Note the page's real scroll container (often `main`, not the window) and any
  floating element that intercepts clicks; put both in every walker brief.

## Judge (Operate mode)

The test: can someone who uses this tool daily trust every control at a
glance? Familiarity is a feature; strangeness without purpose is the failure.

- **Probe:** run [probe.js](probe.js) per screen and viewport. Hits are leads,
  confirmed in a screenshot or the DOM before they become findings.
- **Cognitive load:** count failures of single focus, chunks of ≤4, grouping,
  one obvious primary element, one decision at a time, ≤4 visible options per
  decision, nothing to remember across steps, progressive disclosure.
  0–1 low, 2–3 moderate, 4+ high.
- **Heuristics, 0–4 each, honestly:** system status · real-world language ·
  control and exits · consistency · error prevention · recognition over recall
  · accelerators · minimalism · error recovery · help in context.
- **Craft floor:** text contrast ≥4.5:1 (≥3:1 large) · tabular numerals in
  money columns · every interactive state present · skeletons over mid-content
  spinners · overlays not clipped · motion only for state · one UI type family
  · accent only on primary actions, selection and state.
- **Refuse on sight:** nested cards, a coloured bar down one side of a rounded
  box, eyebrow labels over headings, hero-metric tiles standing in for a table,
  gradient text, decorative blur, emoji as icons, modal where inline would do.
- **Personas:** the daily power user (keyboard path, bulk edits) and the
  keyboard/screen-reader user (tab order, focus, announced state).

## Classify every finding

**A fix keeps the rule; changing the rule is a product call.** Before
classifying anything that changes what an input accepts or means, or what the
system does with it, find the rule's evidence: an explicit special case
(`'' → 0`), a sibling doing the same, docs, a test that pins it, the
assistant's schema. If the current behaviour is deliberate, fix only where it
breaks and bring any rule change to the user as a decision, citing that
evidence. A reviewer's suggestion is held to the same bar.

- **Clear-cut:** one right answer, fixed at its owner, no change to layout,
  behaviour or brand beyond the fix. Missing names, labels or state
  (`aria-pressed`/`-expanded`), contrast corrected on all affected backgrounds, clipped or off-screen content, raw codes shown to users, a wrong state
  colour, a message that says the wrong thing, a broken label.
- **Default-able:** a real change with one defensible default that is cheap to
  revert (a silent refusal that now says so, without changing what is
  refused; a pinned column; wrapping rows). Build it after the decision sheet unless the user objects.
- **The user's call:** moves or hides something users rely on, removes an
  element whose usage is unknown, or touches brand or product policy. Bring a
  recommendation, never build unasked.

## Full pass

1. **Plan areas.** Split the app into 4–6 areas by route (e.g. dashboard,
   main workflow, secondary workflow, detail views, analytics/admin). One
   Opus walker per area at `medium`, run in parallel against the one server,
   each with its own browser session, using [walker-brief.md](walker-brief.md).
2. **Read the reports, verify, sort.** Trace shared changes through callers with different behavior. For a numeric
   discrepancy, compare the records and units behind each figure. Merge duplicates across areas; move anything that is
   not clear-cut out of the fix list.
3. **Fix the clear-cut set.** New branch from the base. Opus implementers at
   `medium` with disjoint file allowlists, using
   [implementer-brief.md](implementer-brief.md). Translation files are shared:
   small unique edits, re-read before each.
4. **Prove.** Stop the dev server, run the repo's full pre-commit gate and unit
   suite yourself. Read shared-component diffs (tables, tokens, popovers)
   before trusting them. Recheck the changed action and its next consequence on each distinct affected
   path. Use a local fixture for a persisted consequence. Defer a fix whose
   material behavior remains unverified. Break the behavior each changed
   assertion promises, watch it fail, then restore.
5. **Deliver.** Commit independent single-file fixes separately (each can be
   reverted alone), the rest by concern. Before opening each PR, one
   cross-family review of its diff (seat and rung per `model-selection.md`;
   invoking this skill is the approval), fixes folded in and step 4 rerun.
   Open the PR with benefit, regression surfaces and proof, test proof, and a
   "Not in this PR" list.
6. **Decision sheet.** For the default-able and user's-call items, one Opus
   agent illustrates visual choices and gives input/output examples for behavior per
   [compare-brief.md](compare-brief.md); you write each item's trade-off and
   recommendation. Deliver it as a local HTML file outside the repo.
7. **Follow-up.** Quote the accepted behavior in the follow-up brief. Build it as a separate
   PR and apply step 4 to the follow-up diff.

## Hazards from real runs

- **Shared test users:** a walker that switches language, theme or any stored
  preference changes it for every other walker and for the user. Never change
  one; if a check needs it, restore it and say so.
- **Colour formats:** modern CSS reports `lab()`/`oklch()`; naive RGB parsing
  produces false contrast failures. probe.js handles it.
- **Writes:** walkers never save, submit, approve, delete, transfer or send.
  Unsaved local state is fine. Opening a draft can trigger a setup dialog;
  stop there rather than resolving it into a write.
- **Load-flaky tests:** report a full-suite timeout and an isolated pass as separate results.
  Attribute the timeout only when evidence identifies its cause.
- **Bottom padding on the page scroller can vanish:** when a page sits in a
  full-height wrapper its content overflows, the scroller's padding lands
  under the wrapper, not the content. Reserve floating-element space on the
  page's own content container and confirm with `covered-control` at full
  scroll.
- **Probe noise:** the sidebar's nav items often trip side-stripe, and `sr-only`
  spans or wrapping `<label>`s can trip naming rules. Drop confirmed false
  positives; don't tune them away silently.

Scratch (snapshots, screenshots, briefs, logs) lives outside the repo and is
deleted at the end; the decision sheet stays until the user is done with it.
