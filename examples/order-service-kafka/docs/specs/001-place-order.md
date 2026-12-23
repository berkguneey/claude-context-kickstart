---
spec: 001
title: Place order
status: approved
date: 2026-03-16
---

# 001. Place order

Fictional example.

## Goal

As a shopper, I want to place an order and know it was accepted, so that I do
not have to wonder whether fulfilment received it.

## Scope

In:
- `POST /orders` with an idempotency key.
- Validation of SKUs against the Catalog service.
- Publishing a placed-order event.
- `GET /orders/{id}`.

Out (see non-goals in `docs/context/PRODUCT.md`):
- Payment, editing and cancelling orders.

## Acceptance criteria

### AC-1
Given a customer submits an order whose SKUs all exist in the Catalog
When the order is placed
Then the response is 201 with the order id and the order is stored with status PLACED

### AC-2
Given an order has been stored with status PLACED
When the order has been committed
Then an `OrderPlaced` event for that order id is published to `order.order.placed.v1`, keyed by order id

### AC-3
Given an order was already placed with idempotency key K by customer C
When the same customer submits another request with key K
Then the response returns the existing order and no second order or event is created

### AC-4
Given an order contains a SKU the Catalog does not know
When the order is submitted
Then the response is 422 and no order and no event are created

### AC-5
Given an order was committed while the event pipeline was unavailable
When the pipeline recovers
Then the event is published, and a consumer that sees it twice has the same result as seeing it once

### AC-6
Given an order exists
When a client requests it by id
Then the response contains its status and lines

## Edge cases and failures

| Case | Handled by | Decision |
| :- | :- | :- |
| Same request sent twice | AC-3 | idempotency key per customer |
| Catalog slow or down | deferred | Open Question below |
| Event delivered twice | AC-5 | consumers de-duplicate on event id (ADR 0004) |
| Producer crash after commit | AC-5 | outbox, see ADR 0006 |
| Event schema change | deferred | covered by ADR 0005 when it happens |

## Contract changes

- New endpoint `POST /orders`, header `Idempotency-Key`; new `GET /orders/{id}`.
- New topic `order.order.placed.v1`, key order id, message `OrderPlaced`
  (see `docs/asyncapi/order-service.yaml`). Additive only; no existing consumer.

## Non-functional impact

NFR-1 (placement latency), NFR-2 (event delay), NFR-3 (no lost orders).

## Dependencies

- ADR 0006 (relay), platform team for topic creation.

## Open Questions

- [ ] Behaviour when the Catalog is down: reject, or accept and validate later? non-blocking (raised in spec, 2026-03-16)
- [ ] Maximum number of lines per order non-blocking (raised in spec, 2026-03-16)
