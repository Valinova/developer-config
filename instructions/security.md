# Security posture

Read before adding, upgrading or removing a dependency, or changing how code handles
secrets, auth or untrusted input; `principles.md` §2 points here. Core principles, not
procedure: apply judgment.

For public endpoints, backend exposure, rate limits, canaries or abuse alerts,
use the [edge security guide](edge-security.md) to map the deployed paths first.

## Supply chain

- Fewest packages wins: every dependency is code we run and trust, at install, import and
  runtime. Ask before adding one. Own a thin slice of a big package or a small utility
  (prefer ~30 lines of owned code); keep maintained dependencies for crypto, auth, TLS and
  complex formats.
- pnpm or bun, never npm. Install scripts stay blocked (an implicit `binding.gyp`
  build counts); allowlisting one is a decision: read what it runs first, and run
  it in a sandbox when unsure. In bun that takes `trustedDependencies: []`; absent,
  bun runs scripts for its built-in trusted list.
- Apps pin exact versions, commit the lockfile, and install frozen in CI.
- Cooldown: no version younger than 48 hours, enforced by the package manager's minimum
  release age; exceptions are named exact versions. A security release for an
  internet-facing runtime package is taken the day it ships, as a named cooldown
  exception; read the upstream notice, since audit databases lag by weeks.
- Registry only, direct or transitive: no git, URL or tarball dependencies. Refuse trust
  downgrades where supported; exceptions are exact versions with the publisher verified.
  bun refuses neither, so a bun repo fails its gate and root `postinstall` on any
  non-registry `bun.lock` entry, and the cooldown is its only trust-downgrade cover.
- `outdated` sees only direct dependencies; `audit` is the view of transitive ones.
  Overrides are floors, removed when nothing needs them; accepted findings say why.
- Parsers of untrusted input stay minimal, bounded and fail closed.
- CI and agent tooling are supply chain too: Actions pinned by commit SHA, least-privilege
  tokens, branch protection enforced on bot accounts, MCP servers and skill scripts
  pinned like app dependencies.

## Remote code

- **An agent never runs code it just fetched, and never installs a skill or plugin.** A
  skill is instructions the agent obeys with the user's permissions; marketplace rank,
  install counts and "safe" badges are forgeable. The user installs one, from the author's
  own repository, after reading what it runs. This covers a download run in any number of
  steps, a one-off registry package, and a skill found by searching for one.
- `always/scripts/remote-code-guard.py` denies the usual one-command routes and owns the
  package allowlist; the rule covers every other route. Extending the allowlist is the
  user's decision. A denial goes to the user, never around the guard.

## Third-party skills

Before recommending that the user install one:

- Prefer the vendor's own docs, or a server that hands out the skill on demand; an
  installed skill's description loads in every session.
- Read every file, scripts included. Look for commands it runs, content it fetches,
  secrets it handles, and deploys or production writes. A scanner rating is a prompt to
  read, not a verdict.
- Refuse one that contradicts repo rules or brings its own version of something the repo
  owns. If only a few lines are worth having, write those into the owning doc instead.

## Secret values

- **A secret's value never reaches output.** Tool output is stored in transcripts and sent
  to the model provider. Never run a command that can print one: a process listing with
  arguments (`ps aux`, `pgrep -fl`; a process that rewrote its title spills its environment
  there), an environment dump (`env`, `printenv`, bare `set` or `export`), an env file, or a
  secrets manager's values. Check that a variable is set, list names only, and pass it by
  name (`"$VAR"`). For processes, match on arguments with `pgrep -f` (PIDs only) and print
  `pid,comm`. `always/scripts/secret-output-guard.py` denies the reflex commands; the rule
  covers every other route.

## Local dev servers

- A development server listens on loopback only (`127.0.0.1`); a dev-only auth bypass
  plus a non-loopback bind is an open admin session. Enforce this in each repo's dev
  script.

## Browser runtimes

Browser engine CVEs are frequent and severe; a page that exploits a stale engine
runs with the agent's host permissions.

- A browser that reaches anything beyond localhost drives the system Google Chrome
  (Playwright `channel: 'chrome'`, Hermes `AGENT_BROWSER_EXECUTABLE_PATH`), which
  its updater keeps patched (on Linux, unattended-upgrades with the Google origin
  allowed; see SETUP.md). Never point it at a bundled Chromium.
- A bundled Chromium is for localhost tests only; it follows the project's
  Playwright version, bumped under the cooldown above.
- A stale copy is dangerous only when launched: `playwright uninstall` (global
  install) removes every Playwright browser no installed project still references.
- Audit on a Playwright bump or new machine: confirm each external-facing launcher
  resolves to system Chrome (`agent-browser doctor` with no fallback listed, Playwright
  MCP default, walk `channel: 'chrome'`, Hermes `AGENT_BROWSER_EXECUTABLE_PATH` where
  installed) and that Chrome's updater is current; delete stray Chromium outside
  Playwright's store (`~/.cache/puppeteer`, `~/.hermes/tools/chromium-*`, snap/apt
  `chromium`); then `playwright uninstall`.
