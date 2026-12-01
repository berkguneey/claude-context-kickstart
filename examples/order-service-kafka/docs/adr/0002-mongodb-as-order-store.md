---
status: accepted
date: 2026-03-09
deciders: Orders team
---

# 0002. Use MongoDB as the order store

## Context and problem statement

Orders are read and written as a whole aggregate (order plus lines) by id. The
only secondary lookup is customer plus idempotency key. The platform offers
managed MongoDB and managed PostgreSQL.

## Decision drivers

1. Access patterns are aggregate-shaped.
2. The business write and the outbox write must commit atomically.
3. The team already operates MongoDB for another service.

## Considered options

### MongoDB replica set
- Good: an order is one document; multi-document transactions cover the outbox write.
- Bad: ad hoc reporting queries are harder; transactions need a replica set.

### PostgreSQL
- Good: strong ad hoc querying and mature outbox tooling.
- Bad: mapping the aggregate to tables adds work; the team has less operating experience here.

## Decision outcome

Chosen: **MongoDB replica set**, because the access patterns are aggregate-shaped
and the team already operates it.

## Consequences

- Easier: reading and writing an order is one document operation.
- Harder: reporting needs a separate path; finance gets events, not queries.
- Must now be true: orders-db runs as a replica set in every environment so transactions work.

## Links

- `docs/context/ARCHITECTURE.md` (data stores)
