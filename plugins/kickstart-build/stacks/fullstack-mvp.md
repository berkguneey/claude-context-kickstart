# Stack pack: fullstack-mvp

A full-stack MVP built to launch fast and cheap on free-tier / BaaS platforms
(Next.js, Remix, SvelteKit, Astro on Vercel, Cloudflare, Netlify, Render or
Railway; paired with Supabase, Firebase, Neon, Convex or Upstash) **without**
trading away security, performance or the ability to grow. Everything below is
a prompt for the interview or a checklist, not a statement about the user's
project.

When using a relational SQL database (Supabase Postgres, Neon, etc.), also
apply `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`. **Free-tier terms
change often:** limits, pricing, pausing rules and commercial-use clauses come
from live research of each provider's current pages, read in full and dated.
Never write a limit from memory.

## Detect

Brownfield signals (any two suggest this pack):
- Full-stack web framework (`next`, `@sveltejs/kit`, `@remix-run/*`, `astro`)
  with hosting config (`vercel.json`, `wrangler.toml`, `netlify.toml`).
- BaaS / serverless DB SDK (`@supabase/supabase-js`, `@supabase/ssr`,
  `firebase`, `@neondatabase/serverless`, `convex`) or a `supabase/` directory.
- Public client env vars (`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_FIREBASE_*`).

Greenfield: matches when the user says MVP, startup, prototype, "free tier",
"fast and cheap", or names Supabase, Vercel, Cloudflare, Netlify, Firebase,
Neon, Convex, Upstash, Render or Railway.

## Discover

Ask in addition to the base questions:
- Who is the very first user, and what is the one thing they must do end to end?
- Will paying customers use it from the start? (Decides whether free plans are
  legally permitted.)
- Which data is personal or sensitive (accounts, payments, health, children)?

## Constraints add-ons

The free-tier guardrails. Answer each from live research, with its date, and
record unknowns:

1. **Commercial use**: does each provider's free plan allow a commercial
   product? Read the terms; some free plans restrict commercial use.
2. **Inactivity**: do free projects pause or sleep, after how long, and how are
   they woken?
3. **First limits an MVP hits**: database size, bandwidth, monthly active users,
   storage, function duration/invocations, build minutes, connections, email
   sending.
4. **What the free plan lacks**: backups/PITR, uptime SLA, support, seats, log
   retention, custom SMTP. What is the export/backup plan?
5. **Region**: keep compute functions and the database in the same region.
6. **Spend safety**: can usage silently spill into a bill? What caps/alerts exist?
7. **Upgrade path**: cheapest next paid tier per service and its trigger.
8. **Data protection**: jurisdiction and personal-data obligations.

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Where privileged work runs**: put trusted data access and mutations on the
   server with the user's session; client components handle interaction only.
2. **Authentication**: methods, server-readable session cookies, redirect URLs
   for local/preview/production, email confirmation (free-plan default email
   senders are heavily rate-limited; plan custom SMTP before launch).
3. **Authorization**: row level security (or equivalent BaaS rules) enabled on
   every exposed table, default deny, policies written in the same migration as
   the table, verified with two-user tests. Service-role/admin keys stay server
   only.
4. **Schema and migrations**: apply `data-modeling.md` (exact types, DB
   constraints, indexes behind every policy and filter, versioned migration
   files from day one so dashboard edits are never lost).
5. **Serverless database connections**: use pooled connection strings or
   HTTP/edge drivers for short-lived functions; avoid long transactions.
6. **Rendering and caching**: static/ISR for public pages, CDN cache headers,
   no fetch waterfalls, paginate every list, select only needed columns.
7. **Files and storage**: private buckets by default with policies, size/MIME
   validation, restrict what is publicly served.
8. **Realtime and background jobs**: use realtime only where truly needed
   (connection limits apply); keep scheduled jobs idempotent within duration
   caps.
9. **Abuse and rate limiting**: rate-limit signup, password reset, uploads and
   public endpoints; bot protection; no account enumeration; verify webhook
   signatures.
10. **Environments and secrets**: local stack, preview deploys, production;
    separate keys per environment (never production keys in previews); secrets
    only in host settings and git-ignored local files.
11. **Observability on a budget**: free-tier log retention is short; add error
    tracking, an uptime check and usage alerts.
12. **Web security basics**: security headers, CORS, server-side validation,
    CSRF protection, dependency audit.
13. **Testing and CI**: type check, unit tests, per-role policy tests, smoke
    test of the main user journey, CI within free build minutes.

## ADR seeds

Offer these once the user has settled them:

- Where privileged work happens (server versus client).
- Authentication method and session handling.
- Authorization model and row level security / BaaS rules.
- Migration workflow and schema ownership.
- Connection pooling for serverless compute.
- Caching and rendering strategy for public pages.
- Environments, preview setup and key separation.
- Upgrade triggers and spend caps per free-tier service.

## Architecture sections

Add to ARCHITECTURE.md:

- **Free-tier budget**: table of service, critical limit, current value + date,
  upgrade trigger, status (comfortable, watch, upgrade soon).
- **Security baseline**: role-by-table authorization matrix, key placement,
  headers, rate limits.
- **Environments and secrets**: table of variable name, public or secret, where
  it is set (never values).
- **Performance baseline**: indexes, pagination, caching, region, connection
  pooling.

## Spec prompts

Edge cases to walk through for features in this stack:

- Signed-in user A tries to read or mutate user B's row (two-user test).
- Signed-out visitor requests a protected page or endpoint.
- Session expires mid-action.
- Same form submitted twice (idempotency).
- Large list: pagination and deterministic ordering.
- Cold start or slow network on first request.
- Oversized or disallowed file upload.
- Confirmation/reset link opened on another device or after expiry.
- Free-tier limit reached or paused DB project: graceful error state.
- Burst of signups or requests from one IP/account.

## Verify

What tests and checks need in this stack:

- Provider's local stack with migrations applied from scratch.
- Policy tests as signed-out, user A, user B and admin asserting allowed and
  denied outcomes.
- Generated DB types in sync with migrations; provider security/performance
  advisors run before launch.
- Secret scan and `git check-ignore` confirming local env files are ignored.
- Core Web Vitals / Lighthouse smoke check of the main page.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New/changed migrations or RLS/BaaS policies: update security baseline.
- New table without RLS in an exposed schema: high-confidence finding.
- New public env var (`NEXT_PUBLIC_*`, `PUBLIC_*`): verify it is not a secret.
- Service-role/admin key referenced from client code: high-confidence finding.
- `.env.example` or `.gitignore` out of step with variables read by code.
- Host config changes (`vercel.json`, `wrangler.toml`, `netlify.toml`), new
  paid SDKs, changed auth redirect URLs, or unthrottled public endpoints.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to run the app, type check, test, and start the local DB/BaaS stack.
- Rule: every new table enables RLS and ships its policies in the same
  migration.
- Rule: service-role/admin keys stay server-only, never public-prefixed.
- Rule: no secrets in git; every new env var is added to `.env.example` by name.
- Rule: paginate lists, select only needed columns, index policy/filter columns.
- Rule: note any newly touched free-tier limit in `ARCHITECTURE.md`.
- Rule: schema changes happen only via append-only migrations + regenerated types.
