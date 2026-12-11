# Product analytics in our apps: the north star

A reference to open when adding or changing product analytics (events or session recording) in one of our
apps. Nothing loads it automatically. Each app's own doc holds what is specific to that app and its stack.

## The idea

After the fact, we can read back what a person went through in an app well enough to talk with them about
it, without the analytics tool becoming a second copy of the business data.

```
 person ─► app ─► analytics   what they did and what the app told them    events: long-lived, no values
                              a recording of the same session             expires in 30 days
           app ─► database    what was saved                              the truth
           app ─► errors      what broke
                     └── joined at read time by opaque IDs; names are looked up in our database
```

## The core

- **Three stores, one job each.** The database is the truth, the analytics tool holds the journey, the error
  tracker holds errors. An app keeps no telemetry table of its own.
- **One module per app sends everything**, through a fixed list of allowed fields per event. The SDK's
  automatic capture stays off.
- **Every event says which app and which environment** (`app`, `app_env`, the same names in every app),
  and identifies the person by an opaque ID.
- **Events carry no values and no free text**: IDs the server gave us, and names from fixed sets (screen,
  step, field, reason).
- **Three kinds of event.** A view for every screen a signed-in person can reach. An outcome, recorded once
  where the write succeeds, so every caller is covered (a screen or the in-app agent) and the event says
  which one. What the app told the person (an error, a confirmation, a blocked attempt), recorded at the one
  place that shows it.
- **Nothing fires because a component appeared**, and nothing is an outcome unless something was written.
  A start with no write behind it is read from the views and the recording.
- **An outcome belongs to the moment the person acted**: it counts once, against the screen and person it
  started from, however late the result arrives. Nothing is delivered under the next person.
- **Detail lives only in what expires — and only with explicit consent/DPA.** Session recording is off by
  default on apps handling regulated PII, KYC, financial, or screening data unless the PostHog project has
  explicit legal/DPA coverage for that data class, is restricted exclusively to staff authorized to view the
  underlying database, and expires recordings in 30 days. Never rely on client-side DOM/CSSOM wireframe masking
  as a compliance boundary: when recording is authorized, mask only secrets, credentials, and raw file
  previews; when it is not, ship opaque-ID structured events only and troubleshoot via database lookup.
- **Development sends nothing unless a run opts in**, enforced in code, never by a missing key.
- **Analytics never changes what its caller does.** Silence therefore looks like health, so proof is part
  of the work.

## Proof

- An event counts only after it is seen leaving a real browser on dev against a local collector, for each
  caller of the write, including a slow response.
- A recording counts only after it is played back, and its uploads are searched for values planted in the
  walk.
- The first production deploy is read back: `always/scripts/posthog-query.sh health <app>`.

## The shared project

Project settings are shared by every app in the project (sampling, IP storage, retention): they have one
owner, and code does not override them. Keep unwanted records out by construction; a clear-cut test
identity is deleted, the rest is filtered at read time.

## Stack notes

Next.js:

- A public env value is baked in at build time: setting one needs a redeploy. Only the deploy build knows
  its environment name, so a production build started on a laptop is still development.
- Load the SDK lazily, bundled with the app (no scripts fetched from the vendor), and queue what happens
  before it is ready. Initialise once; development mounts twice.
- A view takes a fixed name per route from one table, never the URL. A page that shows a record or a tab
  reports what it loaded; the address only requests it.
- Keep identity in memory, not cookies or storage. Each page load is then its own session: join a journey
  by person and time.
- The module loads on every route, so its fixed sets live in small leaf files, never imported from a
  feature's store or engine.
- Recording (only where explicitly authorized above): let the stylesheets through or the replay is blank,
  and mask secrets, passwords, tokens, and document previews with standard SDK options rather than
  maintaining custom CSSOM parsers or per-element allowlist markup.
- The SDK silently drops a browser it takes for a bot: an automated walk presents as a normal one and sends
  a known event first.

Backends:

- Any backend: the write returns the record's ID and whether anything changed; the browser reports from
  that receipt. A write with no browser (a chat integration, an API client) reports nothing: the database
  holds it.
- Postgres: an older telemetry table is retired by letting its retention run out, with new analysis
  pointed at the analytics tool.
- Convex: a success can reach the browser twice, as a response and as a live update. Report on the first
  sight of either.

Working references: kushkiPricingV5 `docs/core/USAGE-TELEMETRY.md`, kushki-procurement-cvx
`docs/architecture/product-analytics.md`.
