# Stack pack: backend-rest-sql

Language-agnostic HTTP/REST backend services backed by a relational SQL database
(PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, SQLite), in any server language
(Java/Spring, Go, TypeScript/Node, Python/FastAPI/Django, .NET, Rust, Ruby).
Everything below is a prompt for the interview or a checklist, not a statement
about the user's project. Defaults marked "recommend" are starting points the
user can overrule; always give the reason from the project's own answers.

Framework APIs, ORM settings and SQL dialect details change between versions.
Before writing one into a document, ask which language, framework and database
versions the project runs or read them from its manifests. Also apply
`${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md` when designing relational
schemas, normalization, polymorphic variants, indexes and migrations.

## Detect

Brownfield signals (any two suggest this pack when broker signals from
`event-driven` are absent):
- An HTTP server framework in manifests or code (Spring Web/WebFlux, FastAPI,
  Django, Flask, Express, Fastify, NestJS, Go `net/http`/Gin/Chi/Echo, ASP.NET
  Core, Rails, Axum/Actix).
- A relational database driver, ORM or query layer (PostgreSQL, MySQL, MariaDB,
  SQL Server, Oracle, JPA/Hibernate, jOOQ, SQLAlchemy, Prisma, Drizzle, TypeORM,
  Knex, GORM, sqlc, Entity Framework).
- Versioned SQL migration directories or tools (Flyway, Liquibase, Alembic,
  Prisma migrations, Goose, Atlas, golang-migrate, EF Core migrations).
- OpenAPI or Swagger specifications (`openapi*.y*ml`, `swagger*.json`).

Greenfield: matches when the user describes a REST API, backend service or
microservice with a relational database (PostgreSQL, MySQL, SQL Server, Oracle,
SQLite) and does not ask for Kafka or free-tier BaaS (Supabase/Firebase).

## Discover

Ask in addition to the generic questions:
- Who calls the API (internal services, BFF, web/mobile clients, third-party
  partners), and is there a split between admin/management writes and high-read
  runtime evaluation endpoints?
- Which business invariants must still hold under concurrent requests (for
  example balances, stock counts, campaign budgets, redemption caps, unique
  codes)?

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **API compatibility window**: how long must older API versions or payloads
   keep working for existing callers?
2. **Migration and downtime rules**: must schema migrations run online with zero
   downtime (expand-then-contract), or is a maintenance window acceptable?
3. **Money, percentages and time**: which currencies, rounding rules and
   timezones apply? (Ask for rules; never invent one.)
4. **Data retention and audit**: must past prices, rules, orders or state
   changes remain auditable as immutable snapshots?
5. **Concurrency and abuse limits**: any known peak write contention on hot
   rows, or public-endpoint rate limits? (Ask for numbers; do not suggest.)
6. **PII and secrets**: which columns hold personal or financial data, and what
   encryption, masking or deletion duties apply?

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Deployable shape**: one modular monolith (separating admin/write and
   evaluation/read modules internally) or separate services? Recommend one
   deployable unless a constraint (independent scaling, separate teams,
   different runtimes) demands a split.
2. **Database ownership and schema boundaries**: each service owns its schema;
   no other service reads or writes its tables directly. Record any shared-DB
   exception as an ADR.
3. **Money, percentages and time representation**: recommend integer minor units
   (for example cents/kurus with an explicit ISO 4217 currency code) or exact
   fixed-precision `NUMERIC`/`DECIMAL` for money and rates, and UTC timestamps
   (`TIMESTAMPTZ` / ISO 8601 UTC) for instants; never binary floating point.
   Ask which representation and rounding mode the team standardizes on.
4. **Concurrency control for hot invariants**: optimistic locking (`version`
   column + `ETag`/`If-Match`), conditional atomic SQL updates (`WHERE used <
   limit`), pessimistic row locks (`SELECT ... FOR UPDATE`), or database unique
   constraints. Recommend enforcing critical invariants in the database rather
   than read-then-write in application memory.
5. **REST API conventions and error contract**: resource-oriented URLs,
   consistent HTTP status codes, and RFC 9457 Problem Details
   (`application/problem+json`) with stable machine-readable error codes. Ask
   whether the organisation already has an API style guide.
6. **Idempotency for mutating endpoints**: recommend an `Idempotency-Key` header
   backed by a unique constraint (scoped by caller + key) storing the request
   fingerprint and response, returning 409/422 if the same key is reused with a
   different payload.
7. **Pagination, filtering and sorting**: cursor-based pagination for growing
   or frequently mutated tables, offset pagination only for small bounded admin
   lists. Recommend explicit default and maximum page sizes and deterministic
   tie-breaker ordering.
8. **API versioning and contracts**: URL path (`/v1/...`) versus header
   versioning, and an OpenAPI document kept next to the code (code-first or
   contract-first) and validated in CI.
9. **Migration workflow**: recommend append-only, versioned migration files
   applied automatically in CI/CD, never editing an applied migration, and
   expand-then-contract for breaking column changes.
10. **Schema design and indexing**: constraints (primary keys, foreign keys,
    `NOT NULL`, `CHECK`, unique indexes) belong in the database, not only in
    application validation. Decide ID strategy (UUIDv7/ULID vs database
    sequence), soft delete vs hard delete/archive, and composite indexes matched
    to actual query predicates.
11. **Transactional boundaries and external calls**: keep database transactions
    short and local. Never hold an open database transaction or row lock across
    an outbound HTTP call; use retries with timeouts, circuit breakers, or an
    outbox when reliability across systems is needed.
12. **Read/write isolation and caching**: whether read-heavy runtime endpoints
    (such as active campaign evaluation) read directly from indexed tables, a
    read replica, or a short-TTL cache with explicit invalidation.
13. **Authentication and authorization**: JWT/OAuth2, API keys, or service-to-
    service mTLS; role or scope enforcement at the boundary and per-resource
    ownership checks.
14. **Observability**: structured JSON logs with request/correlation ID, HTTP
    latency and error-rate metrics, slow-query logging, and OpenTelemetry trace
    propagation.
15. **Testing approach**: fast unit tests for pure domain logic (pricing,
    eligibility, rounding), integration tests against a real relational database
    in a container with migrations run from scratch, and contract tests against
    OpenAPI.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Deployable shape (modular monolith versus service split) and schema ownership.
- Primary database choice and ID strategy.
- Money, percentage, rounding and timezone representation.
- Concurrency control strategy for shared limits and mutable resources.
- REST error contract (RFC 9457), versioning and pagination style.
- Idempotency key handling for mutating endpoints.
- Schema migration workflow and zero-downtime policy.
- OpenAPI workflow (contract-first versus code-first) and CI validation.
- Authentication and authorization mechanism.

## Architecture sections

Add to ARCHITECTURE.md:

- **API surface**: base paths, versioning strategy, error format, idempotency
  rule, and pointer to the OpenAPI file or feature contracts.
- **Database and migrations**: owning schema, migration tool and directory,
  concurrency control rules, money/time standards.
- **Transactional boundaries**: what commits atomically in SQL and how external
  calls are isolated from open transactions.

## Spec prompts

Edge cases to walk through for features in this stack:

- The same mutating request is sent twice with the same `Idempotency-Key`
  (identical payload returns original result; different payload returns 409/422).
- Two concurrent requests race for the last unit of a shared limit, quota,
  budget or usage cap.
- Rounding boundaries, zero/negative totals, currency mismatch, or discount
  caps exceeding the cart or line subtotal.
- Overlapping, inverted, boundary-second or timezone-crossing active time
  windows (`start_at >= end_at`, DST transitions, clock skew).
- Stale concurrent update to the same resource (`ETag`/`If-Match` or version
  conflict returns 409/412).
- Empty, oversized, duplicate or malformed request payloads and query filters.
- Large result sets: pagination stability while rows are inserted or deleted.
- Unauthorized or cross-tenant access (401 versus 403 versus 404 policy).
- Outbound dependency slow or unavailable: timeout, retry safety, no leaked DB
  transaction.
- Records created before the feature: backfill, default values, and snapshot
  immutability for historical transactions.

For each criterion that touches an HTTP endpoint or a table, reference the
endpoint/status code or link `docs/specs/NNN-slug.contract.md`.

## Verify

What integration tests need in this stack:

- A real instance of the project's relational database in a container (never an
  in-memory SQL substitute from a different engine when dialect, locking or
  constraints matter), with migrations applied from scratch.
- Concurrency tests that issue parallel requests against shared limits or
  versioned rows and assert the invariant holds.
- Idempotency replay and payload-mismatch tests on every mutating endpoint that
  declares an idempotency key.
- Unit tests on domain math and boundary cases (rounding, caps, time windows,
  stacking order).
- OpenAPI contract validation or schema lint in CI when an OpenAPI file exists.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or altered migration files: check `ARCHITECTURE.md` database section and
  matching `docs/specs/*.contract.md` data models.
- New, removed or modified HTTP routes, controllers or OpenAPI paths: check the
  API surface section and feature contracts.
- Changed error response structure, status codes or API version prefixes: flag
  as a `decision` finding if it reverses an ADR.
- New tables missing primary keys, foreign keys, `CHECK` constraints or indexes
  for documented hot queries.
- Changed locking annotations, transaction scopes or `Idempotency-Key` handling.
- Float or double types introduced for monetary or percentage columns/fields.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to build, run all tests, run a single test, lint/format, and start
  the local database container.
- Where SQL migrations live and how to create or apply them locally.
- Where OpenAPI or feature contract files live and the command that validates
  them.
- Rule: migrations are append-only after merge; never edit an applied file.
- Rule: never use floating-point types for money or percentages; store instants
  in UTC.
- Rule: never make outbound network calls inside an open database transaction.
- Rule: enforce critical invariants (uniqueness, caps, concurrency) in the
  database and cover them with real-DB integration tests.
- Rule: update the OpenAPI spec or `docs/specs/*.contract.md` in the same PR as
  any endpoint or schema change.
