# Reconnaissance and abuse

**Goal** — Make discovery costly for scanners, keep rejection cheap and page
only when someone can act.

```text
Caller → edge → authorized operation → data
       ↳ direct origin or provider URL → verify separately
```

| Surface | First check |
| --- | --- |
| Vercel, Cloudflare or AWS WAF | Map each hostname to its actual firewall. Reject known junk before compute. Close verified bypasses. |
| Supabase | Allowlist fixed app egress and approved admin IPs for Postgres and its pooler. Check HTTPS services separately. Disable unused Data API access. |
| Convex | Authorize every public function. Check API, HTTP and default hosts. Cloudflare WAF inspects only the WebSocket handshake. |
| AWS with MongoDB | Prefer private networking. Restrict ingress to workload security groups or use Atlas private endpoints. Verify public access is closed. |

- **Reconnaissance** — Track distinct misses and rapid variations across short
  windows. IPs and user agents change. Log routine scans quietly.
- **Containment** — Measure normal bursts, VPNs, retries and integrations before
  enforcing. Limit costly operations per verified caller. Scope blocks narrowly,
  expire them and test rollback.
- **Canaries** — Keep inert decoys outside normal flows. Page on exact hits.
  Check test activity and identity before acting. Use bounded static diversions
  only if crawlers follow links.
- **Extraction** — Share access checks across UI, API and MCP. Measure successful
  reads, distinct records and bytes per caller against role norms. Investigate
  anomalies and revoke confirmed compromised sessions or keys.
