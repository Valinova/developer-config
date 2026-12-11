---
name: retro
description: Runs a read-only retroactive architecture review over a repository subsystem or recent PR/commit window, leading with first-principles architectural breakthroughs while surfacing compounding band-aids, micro-hardening, and guidance contradictions. Use only when the user explicitly invokes "retro" or asks for a retroactive architecture review over a named area or time window. Not for pre-merge branch reviews (rev), single-target subtraction audits (simplicity-audit), or applying fixes (clearcut-review).
---

# Retroactive Architecture Review

Read-only review; change nothing until the user approves a slice. If the user
did not name a target area, subsystem, or time window (e.g. "last 14 days of
merged PRs"), ask for it in one line before starting.

1. **Lead with the "aha" moment.** Ignore how the target evolved
   incrementally. Push aggressively for a fundamentally better way to build it
   that we didn't think of — noticeably better UX or performance, much less
   code, and far simpler to maintain. If the foundation is already the right
   one, say so plainly and stick to high-payback improvements; never invent a
   rewrite for style points.
2. **Check history and entropy.** Use `simplicity-audit`, `developer-config`
   engineering principles, and this repo's `AGENTS.md` / `docs/` as the
   baseline — not as sacred truth. Inspect git history (including review-fix
   commits) for:
   - band-aids layered over a broken owner across PRs;
   - micro-hardening on unobserved, loud-and-recoverable paths;
   - unused future-proofing (checked against the repo's stated scale target
     and North Star);
   - test bloat duplicating contract coverage.
   Explicitly protect real hardening (`keep`: money, permissions/auth,
   external boundaries, persisted integrity, stated scale).
3. **Challenge the doctrine.** Call out any rule in this repo's guidance or
   `developer-config` that got in the way, forced a band-aid, or contradicts
   another rule — with `file:line` on both sides and the minimal proposed fix.
