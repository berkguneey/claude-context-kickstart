# Stack pack: expo-supabase

React Native apps built with Expo, using Supabase (Postgres, Auth, Storage,
Realtime, Edge Functions) as the backend. Also fits admin web panels that share
the same Supabase project. Everything below is a prompt for the interview or a
checklist, not a statement about the user's project. Defaults marked "recommend"
are starting points the user can overrule; always give the reason from the
project's own answers.

Names of settings, CLI commands and library APIs change between releases. Before
writing one into a document, ask which versions the project uses or read them
from its files.

## Detect

Brownfield signals (any two suggest this pack):
- `expo` in `package.json`, an `app.json` or `app.config.*` with an `expo` key,
  `eas.json`, or `expo-router`.
- `@supabase/supabase-js` or `@supabase/ssr` in dependencies.
- A `supabase/` directory with `config.toml`, `migrations/` or `functions/`.
- Environment variables named `EXPO_PUBLIC_SUPABASE_URL` or similar.
- Generated database types (`database.types.ts` or similar).

Greenfield: matches when the user says Expo, React Native, or Supabase.

## Discover

Ask in addition to the generic questions:
- Is it a native mobile app, a web or admin panel, or several clients?
- Which distinct roles exist (end user, staff, admin, service account)? Roles
  drive the authorization model, so list them early.

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **Supabase environments**: which projects exist (development, staging,
   production)? Is there a branch or staging project, or are schema changes made
   directly in production? Record what is true; do not judge it.
2. **Shared project**: is the same Supabase project used by other apps (a mobile
   app, an admin panel, other clients)? Which ones? A schema or policy change
   affects all of them.
3. **Installed app versions**: how long do old app binaries stay in use, and can
   the team force an update? App store review time matters for fixes.
4. **Over-the-air updates**: is EAS Update or another OTA mechanism used, and
   which kinds of change may ship that way?
5. **Platforms**: iOS, Android, web.
6. **Offline use**: must the app work without a connection, and what happens to
   edits made offline?
7. **Production data changes**: who may run migrations in production, how is it
   reviewed, and what backup or point-in-time recovery exists?
8. **Region and data**: where must the Supabase project and storage live?
9. **Push notifications**: needed or not, and through which service.

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Where trusted logic lives**: in the client calling tables under row level
   security, in Postgres functions called as RPC, or in Edge Functions.
   Recommend simple reads and writes from the client under RLS, and anything
   that must be trusted (money, pricing, permissions, multi-row invariants) in a
   Postgres function or Edge Function, because client code can be modified by
   whoever holds the device.
2. **Authorization model**: ask for the role matrix (table, role, allowed
   operations) before the schema. Recommend row level security enabled on every
   table in an exposed schema, default deny, with policies written in the same
   migration that creates the table.
3. **Authentication**: methods (email and password, one-time codes, social
   sign-in, anonymous) and how the session is persisted on the device. Ask how
   sensitive the data is before choosing storage for tokens.
4. **Schema design**: start from the access patterns, not the screens. Ask about
   key type, timestamps, soft delete, and how money and percentages are
   represented (recommend integer minor units or an exact numeric type, never
   floating point, and ask which the team uses). Constraints and foreign keys
   belong in the database, not only in the app.
5. **Indexes for policies**: columns used in RLS policies and in frequent
   filters need indexes. Ask which queries are hot; do not invent volumes.
6. **Migration workflow**: ask how schema changes reach production. Offer: versioned
   migration files applied through a staging environment first, versioned files
   applied directly to production with a backup, or not decided. Recommend
   versioned files, never editing an applied one, and expand-then-contract
   changes so released app versions keep working.
7. **Compatibility with released apps**: store binaries cannot be forced to
   update. Recommend additive changes to tables, RPC signatures and Edge
   Function contracts, and a minimum-supported-version check if a breaking
   change is ever needed. Ask what the team will do for a breaking change.
8. **Shared project coordination**: if other clients use the same project, ask
   how a schema or policy change is checked against each of them before it
   ships.
9. **Realtime**: which screens need live updates, and which can poll or refresh.
   Realtime respects RLS; ask the expected number of concurrent clients and do
   not suggest one.
10. **Storage**: buckets public or private, who may upload and read, size limits,
    image handling. Storage access is governed by policies too.
11. **Edge Functions**: webhooks, third-party API calls, anything needing a
    secret, and privileged operations. Secrets live in function configuration.
12. **Configuration and secrets**: variables prefixed `EXPO_PUBLIC_` are embedded
    in the app bundle and readable by anyone. Only the project URL and the
    publishable (anon) key belong there; a service-role key must never be in a
    client or in a public variable. Ask where each secret lives.
13. **Build and release**: EAS Build profiles, update channels, how the runtime
    version is managed, and which changes may ship over the air (JavaScript
    changes compatible with the installed native runtime) versus needing a new
    store build.
14. **Client data layer**: how server state is fetched, cached and invalidated,
    and whether generated database types are committed and regenerated after
    each migration. Ask what the team already uses.
15. **Observability**: crash reporting, Supabase logs and advisor checks,
    product analytics, and who looks at each.
16. **Testing approach**: unit tests for pure logic, a local Supabase stack for
    integration tests, tests that run policies as each role and assert allowed
    and denied access, and end-to-end tests if wanted. Ask what exists.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Where trusted logic lives: client, Postgres functions, or Edge Functions.
- The role model and the row level security approach.
- Authentication methods and session storage.
- Migration workflow and the production change policy.
- Backward-compatibility policy for released app versions.
- How a shared Supabase project is coordinated across clients.
- Representation of money, percentages and time.
- OTA update policy and the runtime version strategy.
- Realtime versus polling per feature.

## Architecture sections

Add to ARCHITECTURE.md:

- **Clients of the Supabase project**: table of every app that uses it, its role,
  and who owns it.
- **Authorization matrix**: table by role and table with allowed operations.
- **Schema and migrations**: where migrations live, how they reach each
  environment, the compatibility rule for released apps.
- **Release channels**: build profiles, update channels, runtime version policy,
  minimum supported app version.
- **Secrets and configuration**: what is public in the bundle, what is a server
  secret, where each lives.

## Spec prompts

Edge cases to walk through for features in this stack:

- A user without permission tries to read or change a row: what is denied, and
  what does the app show?
- An older app version calls the feature: does it keep working, or is it blocked
  with a clear message?
- The app is offline, then reconnects: what happens to edits, and which side
  wins on conflict?
- The session expires halfway through an action.
- The same action is submitted twice (a double tap, or a retry after a timeout).
- A list grows large: pagination and ordering.
- A realtime update arrives while the user is editing the same record.
- A deep link opens the app while the user is signed out.
- Notification permission is denied.
- A migration touches a table with many rows: does it lock writes?
- Records that existed before the feature: is a backfill needed?
- Money or percentage values at rounding boundaries.

For each criterion that involves a role, name the role, or record an Open
Question.

## Verify

What integration tests need in this stack:

- A local Supabase stack, with migrations applied from scratch on each run.
- Policy tests that run queries as each role (signed out, signed in as one user,
  signed in as another, staff, admin) and assert allowed and denied outcomes.
- A check that generated database types match the migrations.
- Advisor or lint checks on the database, run in CI if available.
- Type checking and unit tests for the app code; end-to-end tests if the project
  has them.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or changed files under `supabase/migrations/`: update the schema section
  and the authorization matrix.
- Any `create policy`, `alter policy`, `drop policy` or `enable row level
  security` in a migration: update the authorization matrix.
- A new table without row level security in an exposed schema: report as high
  confidence.
- A new directory under `supabase/functions/`: update the Edge Functions and
  integrations sections.
- Changes to `eas.json`, `app.json` or `app.config.*` (profiles, channels,
  runtime version, app version): update the release channels section.
- A new `EXPO_PUBLIC_` variable: check that it is not a secret, and report as
  high confidence if it looks like one.
- Changed authentication providers in `supabase/config.toml` or in sign-in code:
  this is a `decision` finding.
- New storage buckets or storage policies.
- Regenerated database types with no matching migration, or the reverse.
- A new client of the shared project (a new app using the same URL).

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to start the app, type check, test, and start the local Supabase
  stack.
- Rule: every new table enables row level security and ships its policies in the
  same migration.
- Rule: never put a service-role key in code, in the repository, or in an
  `EXPO_PUBLIC_` variable.
- Rule: change the schema only with a new migration file; never edit an applied
  one.
- Rule: regenerate database types after each migration.
- Rule: tables and function signatures used by released app versions change only
  additively.
- Rule: if the Supabase project is shared, check every other client before
  changing a policy or column.
