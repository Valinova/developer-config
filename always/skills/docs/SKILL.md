---
name: docs
description: Reviews documentation created or modified on the current branch, consolidates one-time material into canonical documentation, and updates affected core docs. Use when the user explicitly invokes "docs" for a branch documentation pass.
---

# Documentation Review

Review the documentation for the subject the current branch works on: every doc
the branch created or changed, the owner doc of each topic its code changed, and
any doc citing a path or command it changed, whether or not the branch touched
that doc. The whole repository is `full-docs`.

**Seat.** When this stage is farmed out (a delegated lane, or the docs stage
inside `longrun`), seat and rung come from `instructions/model-selection.md`
"Harness seats" (the "Work" row). The orchestrator's own pass over the resulting diff is the
judgment step.

- Judge each line against the bar in `instructions/principles.md` §13. What passes goes to its topic's one owner, found by searching the docs before keeping a new statement: a doc, or, when only one file can break the rule, a comment there that passes the `comment-audit` rubric. Every other doc links, from a sentence that survives: no link-only paragraph, and no link to an owner that itself dropped the rule as code-shown (link the code, or drop the link). Delete the rest, including the branch's local plan.
- Check every claim outside a North Star heading against the implementation, lines you keep included: passing the bar says a line belongs, not that it is still true. What the code contradicts follows §13: delete, repoint, fix or raise, never rewrite to describe the code. A negative claim (rejected, never, do not reintroduce, only) is checked by searching for what it names; finding it is drift.
- A citation is true only when the cited owner does what the line says; a name that still exists proves nothing. A kept line phrased as a requirement ("the only", "the correct order", "never") is a rule: when the code breaks it, fix or raise, not delete.
- Diagram nodes, numbered citations ("rule 8") and runbook commands are claims too. Check a command against the guards and environment it runs under; for a cited migration or SQL object, look for a later one that redefines it.
- Before moving or deleting a doc, search code, tests, scripts, lint rules and agent commands for its path; change the consumer in the same edit.
- A diagram stays only when the flow crosses ownership boundaries and the order is itself a rule; it carries a `Source:` line.

Leave the resulting edits for the user's review. Do not commit or push unless explicitly requested.
