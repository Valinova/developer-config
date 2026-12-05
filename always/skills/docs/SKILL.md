---
name: docs
description: Reviews documentation created or modified on the current branch, consolidates one-time material into canonical documentation, and updates affected core docs. Use when the user explicitly invokes "docs" for a branch documentation pass.
---

# Documentation Review

Review all documentation created or modified on the current branch.

**Seat.** When this stage is farmed out (a delegated lane, or the docs stage
inside `longrun`), seat and rung come from `instructions/model-selection.md`
"Harness seats" (the "Work" row). The orchestrator's own pass over the resulting diff is the
judgment step.

- Judge each document against the bar in `instructions/principles.md` §13. Fold what passes into its one owner: a doc, or, when the rule can only be broken in one file, a comment there that passes the `comment-audit` rubric; delete the rest, including the branch's local plan.
- Update any other documentation the branch made wrong, toward the code; a doc stating intent is raised instead, per §13.
- Check every claim in each doc you review against the implementation, lines you keep included: passing the bar says a line belongs, not that it is still true. A negative claim (rejected, never, do not reintroduce, only) is checked by searching for what it names; finding it is drift.
- A citation is true only when the cited owner does what the line says; a name that still exists proves nothing. A line phrased as a requirement ("the only", "the correct order", "never") states intent even without an owner-decision label.
- Diagram nodes, numbered citations ("rule 8") and runbook commands are claims too. Check a command against the guards and environment it runs under; for a cited migration or SQL object, look for a later one that redefines it.
- Before moving or deleting a doc, search code, tests, scripts, lint rules and agent commands for its path; change the consumer in the same edit.
- A diagram stays only when the flow crosses ownership boundaries and the order is itself a rule; it carries a `Source:` line.

Leave the resulting edits for the user's review. Do not commit or push unless explicitly requested.
