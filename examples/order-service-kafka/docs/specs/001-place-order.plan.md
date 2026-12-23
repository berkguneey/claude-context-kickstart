---
plan-for: docs/specs/001-place-order.md
status: approved
date: 2026-03-17
---

# Plan: Place order

Fictional example. What happens when the Catalog is down is still open and does not
block a slice: slice 4 rejects unknown SKUs, and the outage behaviour is decided before launch.

## Slices

### Slice 1: walking skeleton, place and read an order
- Covers: AC-1, AC-6
- Outcome: an order can be placed (SKUs trusted) and read back.
- Tasks:
  - [ ] Order aggregate and orders collection with a replica-set test container.
  - [ ] `POST /orders` and `GET /orders/{id}`.
  - [ ] Deploy to dev with the platform pipeline.
- Done when: AC-1 and AC-6 pass against a real MongoDB in a container.

### Slice 2: outbox and event
- Covers: AC-2, AC-5
- Outcome: each placed order produces an `OrderPlaced` event, including after an outage.
- Tasks:
  - [ ] Outbox entry written in the same transaction as the order.
  - [ ] Avro schema registered and AsyncAPI file added.
  - [ ] Connector configuration agreed with the platform team (ADR 0006).
  - [ ] Duplicate-delivery test for the reference consumer.
- Done when: an integration test consumes the event from a real broker and a duplicate publish has one effect.

### Slice 3: idempotent placement
- Covers: AC-3
- Outcome: retrying a request never creates a second order.
- Tasks:
  - [ ] Unique index on customer id plus idempotency key.
  - [ ] Return the existing order on conflict.
- Done when: sending the same request twice yields one order and one event.

### Slice 4: SKU validation
- Covers: AC-4
- Outcome: unknown SKUs are rejected.
- Tasks:
  - [ ] Catalog client with timeout.
  - [ ] 422 mapping.
- Done when: AC-4 passes against a Catalog stub.

## Test strategy

| Slice | AC | Level | How |
| :- | :- | :- | :- |
| 1 | AC-1, AC-6 | integration | MongoDB replica set in a container, app in process |
| 2 | AC-2, AC-5 | integration, contract | Kafka in a container; schema compatibility check in CI |
| 3 | AC-3 | integration | two identical requests |
| 4 | AC-4 | integration | Catalog stub |

## Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
| :- | :- | :- | :- | :- |
| Connector configuration lags the schedule | medium | high | spike in slice 2; raise with the platform team early | unassigned |
| Nobody on the team has operated Debezium | high | medium | pairing with platform team | tech lead |
| Catalog latency pushes placement over NFR-1 | unknown | high | measure in slice 4 | unassigned |

## Rollout and compatibility

New endpoints and a new topic only; nothing existing changes. Feature flag at the
gateway routes campaign traffic once slice 3 is done.

## Decisions needed

- Behaviour when the Catalog is down (spec Open Question, non-blocking; decide before launch).

## Open Questions

- [ ] Who is the on-call contact for the connector? (raised in plan, 2026-03-17)
