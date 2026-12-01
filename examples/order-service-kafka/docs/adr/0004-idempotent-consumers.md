---
status: accepted
date: 2026-03-09
deciders: Orders team
---

# 0004. Make consumers idempotent with a processed-messages collection

## Context and problem statement

The outbox gives at-least-once delivery, so a consumer can see the same event
twice. Redelivery also happens after a consumer restarts mid-batch.

## Decision drivers

1. A duplicate must never cause a second side effect.
2. The check and the side effect must not drift apart.

## Considered options

### Processed-messages collection with a unique index on event id
- Good: works for any side effect in the same store; simple to test.
- Bad: the collection grows and needs a retention job.

### Natural idempotency (upsert by key and version)
- Good: no extra storage.
- Bad: only works when the side effect is a state overwrite.

## Decision outcome

Chosen: **processed-messages collection** where the side effect is not a pure
upsert, and natural idempotency where it is. The decision is per consumer and
recorded in its spec.

## Consequences

- Easier: every consumer has the same duplicate test.
- Harder: retention job for the collection.
- Must now be true: the event id is a header on every event (see the AsyncAPI file).

## Links

- `docs/asyncapi/order-service.yaml`
