# Compare brief

The capture agent gets this file, the item list (what to show before, what the
proposed after changes), sign-in and environment notes, and a
`recommendations.md` the orchestrator wrote (per item: title, trade-off,
recommendation).

## Goal

Use the comparison page for visual choices. For a behavior or data choice,
include a concrete input, what the user would see, and the value that would
be saved or counted. Label the proposed result as simulated.

## Rules

- Same read-only limits as the walker brief: no persisted writes, no stored
  preference changes, no repo edits, no git, never `rm`.
- Simulations are honest: change only what the item's AFTER describes, in the
  app's existing look (copy a sibling element's classes or colours). If the
  page re-renders and drops an edit, re-apply it as inline style. If an AFTER
  cannot be simulated faithfully, show BEFORE only and say so.
- Crop BEFORE and AFTER to the same box so the difference is legible.
- Output goes to the scratch dir given: `shots/` plus `index.html`.

## Page

Self-contained HTML (inline CSS, system font, white background, max-width
1500px), images referenced relatively. Per item: the title as a heading, two
columns "Current" and "Proposed" (click opens full size), then the item's
trade-off and recommendation copied verbatim from `recommendations.md`. One
line under any AFTER that is a simulation limit. No other prose.

## Final message (≤ 600 tokens)

Each item with its file names, anything not captured or simulated and why,
any state you changed and restored, and confirmation the session is closed.
