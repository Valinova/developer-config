---
name: convex-mcp
description: Harness-neutral Convex MCP policy and deployment diagnostics — official Convex MCP server, status first, never enable production deployments, machine-local MCP config, and how to read insights, logs, cost and bundle size. Use when talking to a Convex deployment via MCP or diagnosing its health, spend or push size. Code, schema, and migration guidance is the project's node_modules/convex/docs and its own AGENTS.md — not this skill.
---

# Convex MCP

Shared Convex policy across every harness (Claude Code, Codex, Pi, Grok Build,
Antigravity).

## Wiring

The official Convex MCP server (`npx -y convex@latest mcp start`) lives in
machine-local or repo-local MCP config — `~/.pi/agent/mcp.json`,
`~/.grok/config.toml` (`[mcp_servers.convex]`), `~/.gemini/config/mcp_config.json`,
or a Convex repo's `.mcp.json` — never repo-owned in `developer-config`.
Never pass `--dangerously-enable-production-deployments`. Never in a delegated
leaf: `convex dev`, `convex deploy`, `convex codegen` (codegen pushes to the
dev slot).

## MCP tools

`status` first — it discovers deployments and returns the selector the other
tools need. Then: `tables` (schemas), `data` (paginated rows), `functionSpec`
(deployed functions), `run` (execute a deployed function), `runOneoffQuery`
(sandboxed ad-hoc read-only JS query), `envList`/`envGet`/`envSet`/`envRemove`,
`logs`, `insights`. The server connects to the **dev** deployment.

## Diagnosing a deployment

- **Health:** `insights` covers the last 72 hours of read-limit and write-conflict
  events, on cloud dev and prod deployments only. Every finding cites a real event
  and the line of code that causes it; no events, no findings.
- **Logs:** `logs` takes an entry count, with no function, status or time filter.
  Fetch a bounded recent window and filter it locally.
- **Cost:** rank functions by data read per call × call volume, never either alone.
- **Bundle size:** measure with `@convex-dev/bundle-analyzer` before and after each
  fix. Never push to a shared dev deployment just to check a size.

## Code guidance lives elsewhere

Read `node_modules/convex/docs/what-to-use-when.md`, then the relevant guide beside
it: they match the installed version. Convex's agent skills are not installed: they
duplicate those docs and contradict repo rules on auth guards, deploys and
production access. A Convex repo sets `aiFiles.skills.agents` to `[]` in
`convex.json`, so `npx convex ai-files install` skips them and still maintains the
`AGENTS.md` docs pointer.
