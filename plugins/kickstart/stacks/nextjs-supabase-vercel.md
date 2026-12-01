# Stack pack: nextjs-supabase-vercel

A web MVP built to run on free tiers: Next.js (or a similar framework) on Vercel, with
Supabase for Postgres, Auth, Storage and Realtime. Aimed at founders and small teams who want
to launch fast and cheap **without** trading away security, performance or the ability to
grow. Everything below is a prompt for the interview or a checklist, not a statement about
the user's project.

**Free-tier terms change often.** Limits, prices, pausing rules and licence terms come from
the research step: the vendor's current pricing, limits and terms pages, read in full and
dated. Never write a limit from memory. Property names, settings and CLI commands also change
between releases; read them from the project or the current documentation.

## Detect

Brownfield signals (any two suggest this pack):
- `next` in `package.json`; `vercel.json` or a `.vercel/` folder.
- `@supabase/supabase-js` or `@supabase/ssr` in dependencies; a `supabase/` directory with
  `config.toml`, `migrations/` or `functions/`.
- Variable names such as `NEXT_PUBLIC_SUPABASE_URL` in `.env.example` or the code.

Greenfield: matches when the user says Next.js, Vercel or Supabase, or says MVP, startup,
prototype, "free tier", or "fast and cheap". For a neighbouring provider (Netlify, Cloudflare
Pages or Workers, Firebase, Neon, Upstash, Render, Railway), use these questions as a template
and research that provider's limits and terms the same way.

## Discover

Ask in addition to the generic questions:
- Who is the very first user, and what is the one thing they must be able to do end to end?
- Will paying customers use it from the start? (This decides whether free plans are allowed.)
- Which data is personal or sensitive (accounts, payments, health, children)?

## Constraints add-ons

The free-tier guardrails. Answer each from the research, with its date, and record unknowns:

1. **Commercial use**: does each service's free plan allow a commercial product? Read the
   terms; several providers restrict free plans to personal or non-commercial use.
2. **Inactivity**: do free projects pause or sleep, after how long, and how are they woken?
3. **The first limits an MVP hits**: database size, bandwidth, monthly active users,
   storage, function duration and invocations, build minutes, connections, email sending. Which
   will a typical MVP reach first?
4. **What the free plan lacks**: backups and point-in-time recovery, uptime guarantees,
   support, team seats, log retention, custom SMTP defaults. What is the export and backup
   plan?
5. **Region**: where are the users? Keep the functions and the database in the same region.
6. **Spend safety**: can usage run past a free plan into a bill? Which caps and alerts exist?
7. **Upgrade path**: the cheapest next step per service, and the trigger that makes it
   necessary.
8. **Data protection**: personal data brings regulation topics and data-residency questions;
   record the jurisdiction.

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the proposal; ask at
most the three with the highest cost of reversal.

1. **Where privileged work happens**: recommend data access on the server, with the user's
   session, for anything beyond trivial reads, because client code can be inspected and
   modified. Client components handle interaction only.
2. **Authentication**: methods, where the session lives (server-readable cookies through the
   framework's SSR helper), redirect URLs for local, preview and production, email
   confirmation. The default email sender of a free plan is usually rate limited and meant
   for testing; plan a custom SMTP provider before launch and check the current rule.
3. **Authorization**: row level security enabled on every table in an exposed schema, default
   deny, policies in the same migration that creates the table, tested with two different
   users. The `service_role` (secret) key is server only. Check the current guidance on
   views, functions and row level security, because they can bypass policies.
4. **Schema**: start from access patterns; uuid keys; timestamps; constraints in the
   database; **indexes on every column used by a policy or a frequent filter**; migrations as
   files from day one, even on a free plan, so a change made in the dashboard is never lost.
5. **Connections from serverless functions**: many short-lived functions open many short
   connections. Use the pooled connection string for server-side database access and avoid
   long transactions. Ask what the database library needs.
6. **Rendering and caching**: static or incrementally regenerated pages for public content,
   cache headers for the CDN, no fetch waterfalls, pagination on every list, select only the
   columns needed, images through the framework's image handling (check the current free
   limits).
7. **Files**: storage buckets private by default with policies; size and type limits on
   upload; scan or restrict what is publicly served.
8. **Realtime**: only where a screen truly needs live updates; connection limits apply.
9. **Background work and schedules**: what the free tier offers (scheduled functions, database
   cron); idempotent jobs; limits on duration.
10. **Abuse and rate limiting**: signup, password reset, uploads, public endpoints, and any
    endpoint that validates a code. Per-IP and per-account limits, a challenge for bots,
    no account enumeration, webhook signature verification.
11. **Environments**: local (the provider's local stack), preview deployments, production.
    Separate keys and, where the plan allows, a separate project for previews. Never reuse
    production keys in previews. Environment variables are set by the user in the host's
    settings.
12. **Observability on a budget**: log retention on free plans is short; add free-tier error
    tracking and an uptime check, and set usage alerts.
13. **Web security basics**: security headers, CORS, input validation on the server, CSRF
    handling for server actions as the framework documents it, dependency audit.
14. **Testing and CI**: type check, unit tests, policy tests that run queries as each role, a
    smoke test of the main user journey, and CI within the free build minutes.

## ADR seeds

Offer these once the user has settled them:

- Where privileged work happens (server versus client).
- Authentication method and session handling.
- The authorization model and the row level security approach.
- Migration workflow and how production changes are made.
- Connection pooling approach for serverless.
- Caching and rendering strategy for public pages.
- Environments, preview setup and key separation.
- What happens at each free-tier limit, and the upgrade path.

## Architecture sections

Add to ARCHITECTURE.md:

- **Free-tier budget**: table of service, the limit that matters, the current value and its
  date, the upgrade trigger, and the status (comfortable, watch, upgrade soon).
- **Security baseline**: the row level security matrix (role by table), where each key lives,
  headers, rate limits.
- **Environments and secrets**: table of variable name, public or secret, and where it is set;
  never a value.
- **Performance baseline**: indexes, pagination, caching, region, connection approach.

## Spec prompts

Edge cases to walk through for features in this stack:

- A signed-in user tries to read or change another user's row (two-user test).
- A signed-out visitor requests a protected page or API.
- The session expires during a server action.
- The same form is submitted twice.
- A list grows large: pagination and ordering.
- A slow network or a cold start on the first request.
- An upload that is too large or the wrong type.
- A confirmation link opened on another device or after it expired.
- A free-tier limit is reached: what does the user see, and does the app degrade gracefully?
- The database project is paused or unavailable: what is the error state?
- A burst of signups or requests from one source.

## Verify

What tests and checks need in this stack:

- The provider's local stack, with migrations applied from scratch.
- Policy tests as signed-out, user A, user B and admin, asserting allowed and denied outcomes.
- Generated database types in sync with the migrations.
- The provider's security and performance advisors run before launch, and their findings
  handled.
- A scan for secrets, and `git check-ignore` confirming the local env file is ignored.
- A Web Vitals or Lighthouse check of the main page, and a small load check of the main
  journey with whatever tool the project already uses.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or changed migrations, and any policy created, altered or dropped: update the security
  baseline.
- A new table without row level security in an exposed schema: report as high confidence.
- A new `NEXT_PUBLIC_` variable: check that it is not a secret.
- The service role key referenced from client code or a client component: high confidence.
- `.env.example` out of step with the variables the code reads.
- `.gitignore` missing the env entries.
- `vercel.json` changes (regions, function settings) and framework config changes.
- A new SDK for a paid service.
- Authentication settings or redirect URLs changed.
- A new public endpoint without a rate limit.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to run the app, type check, test, and start the local database stack.
- Rule: every new table enables row level security and ships its policies in the same migration.
- Rule: the service role key is used in server code only and is never prefixed as public.
- Rule: no secret in the repository; every new variable is added to `.env.example` by name.
- Rule: lists are paginated and queries select only the columns they need.
- Rule: a feature that touches a service with a free-tier limit notes the limit in
  ARCHITECTURE.md.
- Rule: change the schema only with a new migration file and regenerate the types.
