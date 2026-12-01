# Relational data modeling and normalization

Shared reference for `architecture`, `spec` (when drafting `.contract.md`) and
any stack pack that uses a relational SQL database. Apply these checks before
finalising tables, constraints, indexes or migrations.

## 1. Normalization first, intentional denormalization second

- Default to **3NF**: every non-key column depends on the key, the whole key,
  and nothing but the key. Repeating groups, comma-separated lists and
  duplicated mutable attributes belong in child or lookup tables.
- **Denormalize only for a named reason**, and record the consistency rule in
  `ARCHITECTURE.md` or `.contract.md`:
  - **Immutable historical snapshots**: copy values that must never change when
    the source row is edited later (for example the campaign rule, rate or
    product price captured on a placed order or redemption).
  - **Atomic counters**: a dedicated `campaign_usage` or `customer_usage`
    counter row updated atomically (`UPDATE ... WHERE used < limit`) instead of
    counting millions of rows under concurrency.
  - **Read-heavy summaries**: materialized views or cached totals with an
    explicit refresh or invalidation trigger.

## 2. Polymorphic data (variants of one domain concept)

When an entity has distinct subtypes (for example percentage vs fixed-amount
campaigns, or card vs bank-transfer payments), pick one strategy deliberately:

| Strategy | Use when | Guardrail |
| :- | :- | :- |
| **Single table** (nullable variant columns) | Few variants with mostly shared fields | Add a `CHECK` constraint per `type` so invalid null/non-null combinations are impossible in SQL. |
| **Joined tables** (parent + child table per subtype) | Variants have many distinct columns or distinct foreign keys | Enforce subtype FK on parent PK; keep joins shallow. |
| **Structured JSONB** (`config_json`) | Frequently evolving rule trees or dynamic predicates | Keep query/filter/limit columns (status, window, type, cap) as typed SQL columns, never buried in JSON. |

## 3. Keys, types and database-enforced invariants

- **Primary keys**: prefer surrogate keys (`UUIDv7`/`ULID` or `BIGINT`
  generated identity) for internal joins and external immutability; enforce
  natural keys (email, external order id, campaign code) with `UNIQUE`
  constraints.
- **Constraints belong in SQL**, not only in application validators:
  `NOT NULL`, `FOREIGN KEY`, `UNIQUE`, `CHECK (start_at < end_at)`,
  `CHECK (amount >= 0)`.
- **Exact types**: store money as `BIGINT` minor units (with explicit ISO 4217
  currency code) or fixed-precision `NUMERIC`/`DECIMAL`; percentages as integer
  basis points or exact `NUMERIC`; instants as `TIMESTAMPTZ` in UTC. Never use
  binary floating point (`FLOAT`, `DOUBLE`).

## 4. Versioning, temporal windows and deletion

- **Audit and version history**: when past rules or prices must be explainable,
  store an append-only history table (for example `campaign_version`) and
  reference the immutable version id from transactions.
- **Time windows**: store half-open intervals `[start_at, end_at)` in UTC so
  adjacent windows never overlap on a boundary instant; enforce `start_at <
  end_at` with a `CHECK` constraint (and exclusion constraints where overlap is
  forbidden).
- **Soft delete**: if rows use `deleted_at`, remember a plain `UNIQUE (code)`
  blocks reusing deleted codes. Use a partial unique index
  (`WHERE deleted_at IS NULL`) when reuse is allowed, and verify every query
  filters deleted rows.

## 5. Indexes and lock-safe migrations

- **Match indexes to real queries**: in composite indexes, put equality columns
  first and range/sort columns (`start_at`, `created_at`) after. Always index
  foreign keys used in joins or parent deletes, and columns used in RLS or
  tenant filters.
- **Partial indexes**: use `WHERE status = 'ACTIVE'` (or similar) to keep hot
  indexes small when most rows are historical.
- **Lock-safe migrations**: migration files are append-only after merge. Avoid
  table-rewriting DDL on live tables; use concurrent index creation
  (`CREATE INDEX CONCURRENTLY` where supported) and expand-then-contract
  (add nullable column -> backfill -> validate constraint `NOT VALID` ->
  `VALIDATE CONSTRAINT` -> drop old column in a later release).
