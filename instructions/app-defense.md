# App defense

How we protect live apps, under the posture in [security.md](security.md). Attackers now
run agents: they scan constantly, change IPs, try everything they find and keep going after
a refusal.

```mermaid
flowchart TD
  A[Agent attacker] --> P[1 Perimeter]
  P -->|rotates IPs| I[2 Sign-in]
  I -->|has a valid login| O[3 Operation]
  O -->|explores inside| C[4 Canary]
  C -->|avoids the traps| D[5 Data leaving]
  P -.-> P1[Ban, log quietly]
  I -.-> I1[Lock account, page]
  O -.-> O1[Refuse the call]
  C -.-> C1[Block, end sessions, page]
  D -.-> D1[Combine signals, page]
```

## 1. Perimeter

**Intent:** drop known junk before it costs anything, without touching real users.

- Ban on what no user does: probing for secret files, admin panels or software we don't run.
  A scanner caught on one app is banned on all of them.
- Block networks run by criminals from a maintained list (Spamhaus DROP and ASN-DROP),
  synced automatically and kept apart from manual bans. Never blanket-ban home or mobile
  networks, hosting providers or VPNs.
- Rotating IPs: group requests by client fingerprint (JA4) plus bad behavior, such as
  repeated missing routes. Real users share fingerprints, so throttle that behavior and
  never ban the fingerprint.
- Replay a new rule against past traffic before enforcing it. Our own monitors, webhooks
  and API clients look like bots too.
- A new hostname is found within hours. Restrict it before publishing DNS.
- Attackers skip the edge when they can. "Our stack" below names the ways around it.

## 2. Sign-in

**Intent:** guessing never works, and a stolen password is not enough.

- Always limit failed sign-ins to a handful, counted per account because IPs rotate. Then
  lock the account until the owner releases it, and page.
- Turn on a permanent lock only once its page is proven to arrive.
- Guesses often go straight to the identity provider, where our firewall sees nothing. The
  limit lives there, and changing provider means rebuilding the lock and the page.
- Watch for slow guessing spread across many accounts; it stays under every single limit.
- Check new devices, never reveal whether an account exists, and give a login no access
  until the app has a record for that person.

## 3. Operation

**Intent:** a valid login can do only what that person may do.

- Check permission inside every operation, the same for UI, API and MCP. The refusal is the
  protection; a block is the response, so data stays safe if the block fails.
- Limit costly operations per person or key. Count across all servers, not per instance.
- Refuse and log what someone could do by mistake, like opening an old link. Block what no
  legitimate user could do.
- Blocking a person also stops their API keys and MCP connections.

## 4. Canary

**Intent:** a trap no legitimate user ever reaches, so one touch is proof.

- A signed-in touch blocks the account, ends its sessions and pages at once. Code decides,
  with no model or review in between.
- No link, preview or prefetch may trigger it, or anyone could get a colleague blocked.
- The caller learns nothing about why it was refused.
- Public decoys only log. Harmless crawlers and AI assistants touch them too.

## 5. Data leaving

**Intent:** notice a valid account being used to drain sensitive data.

- Volume alone is not proof; a large analysis can be legitimate.
- Page when unusual access to sensitive data meets a second signal, such as a new client or
  repeated refusals.

## Our stack

Vercel guards the web app and Cloudflare guards the backend, side by side:

```mermaid
flowchart LR
  U[Visitor] --> V[Vercel firewall]
  V --> W[Web app]
  U --> C[Cloudflare]
  C --> B[Backend domain]
  U -.->|way around| X[Provider default URL]
  X -.-> B
```

- **Vercel** sees the visitor directly, so IP and fingerprint rules work best here. Putting
  Cloudflare in front can hide the visitor's IP and weaken bot detection. Limits count per
  region, so a spread-out scan stays under them. Preview and default URLs need their own
  protection.
- **Cloudflare** covers what Vercel never sees: backend domains the browser or a script
  calls directly. It protects only traffic sent through it, so a ban goes in both places.
- **Convex** functions are open to anyone unless marked internal, so each public one checks
  the caller and its arguments. Cloudflare sees a WebSocket open and nothing after, so
  limits belong inside the functions. The default Convex URLs go around Cloudflare; retire
  them once every client and file link has moved.
- **Supabase** has two doors. Network restrictions close only Postgres and its pooler. The
  HTTPS APIs stay public, so every exposed table needs row-level security, and the Data API
  is switched off when unused. The secret key skips row-level security: server only.

## Blocks and pages

- Only the owner releases a block, from outside the app, so a compromised admin cannot.
- Page through Pushover when someone may be inside, a block fails or monitoring goes
  silent. Scans stay in the logs.
- Retry a page until it is accepted, then stay quiet about the same incident. Monitoring
  runs in the cloud, never on a laptop.

## Keeping it current

New behavior seen → replay on real traffic → enforce → watch for blocked users → refine here.
Add only what helps more than one repo, and remove what stops working.
