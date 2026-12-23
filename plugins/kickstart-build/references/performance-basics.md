# Performance and resource discipline

Shared reference for `architecture` and `implement`. Apply to keep latency,
memory and database load predictable without premature complexity.

## 1. Measure before optimising

- Never add caches, denormalised tables or complex concurrency tricks from
  intuition alone. Establish a baseline or a concrete NFR from
  `docs/context/CONSTRAINTS.md` first.
- Optimise the measured bottleneck (query plan, network round-trips, payload
  size, lock contention), not cold setup code.

## 2. Database and I/O hygiene

- **Eliminate N+1 queries**: fetch related rows in a single join or batched
  `IN (...)` query, never inside a loop over parent records.
- **Bound every query and endpoint**: paginate all lists with an explicit
  default and maximum page size; select only the columns the caller needs
  (avoid `SELECT *` on wide tables).
- **Batch and stream large work**: process bulk imports, exports and backfills
  in bounded chunks or streams rather than loading whole tables or files into
  memory.
- **Verify hot query plans**: ensure filters, joins and sort columns used on
  hot paths are backed by appropriate indexes (`references/data-modeling.md`).

## 3. Caching rules

- Add a cache only when read load or latency warrants it, and document the
  invalidation or TTL strategy alongside the staleness tolerance.
- **Prevent cache stampedes** on hot keys: coalesce concurrent refreshes
  (single-flight), use jittered TTLs, or serve stale-while-revalidate rather
  than letting hundreds of callers hit the database on expiry.
- Bound cache memory with an explicit max entry count or byte cap and eviction
  policy; never cache per-user private data under a shared key.

## 4. Network, payload and runtime discipline

- Avoid serial request waterfalls: issue independent outbound calls
  concurrently with bounded concurrency and shared deadlines.
- Keep payloads lean (avoid over-fetching, enable compression for large JSON
  responses, avoid unnecessary deep object cloning in hot loops).
- Always close streams, cursors, file handles and HTTP response bodies (use
  `try-with-resources`, `defer`, `with`, `using`) so leaks cannot accumulate
  under load.
