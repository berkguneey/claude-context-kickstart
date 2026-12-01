---
doc: product
status: draft
last-reviewed: 2026-04-20
covers: []
---

# Fernhill Market order-service: product brief

Fictional example. Not a real company or system.

## Problem

Fernhill Market's web shop writes orders straight into a shared database that
four other systems read. Order data changes break those systems and nobody owns
the order lifecycle. Customers occasionally see an order confirmation for an
order that fulfilment never received.

## Users

| User | Situation | Today they |
| :- | :- | :- |
| Shopper | places an order from the web shop | get a confirmation that may not reach fulfilment |
| Fulfilment team | picks and ships orders | reconcile missing orders by hand each morning |

Other stakeholders: finance (revenue reporting), customer support.

## Jobs to be done

1. Place an order and know it was accepted.
2. Look up the status of an order.
3. Let other systems react to a placed order without reading our database.

## First-release scope

- Order placement through an HTTP API, with safe retries.
- Publishing a placed-order event for fulfilment and notifications.
- Order lookup by id.

## Non-goals

- No payment handling in v1; payment is a separate service.
- No order editing or cancellation in v1.
- No migration of historical orders.
- No admin UI.

## Success metrics

| Metric | Measured by | Baseline | Target | By |
| :- | :- | :- | :- | :- |
| Orders missing in fulfilment after confirmation | morning reconciliation report | unknown | zero | end of Q3 |
| Manual reconciliation time | fulfilment team estimate | unknown | unknown | unknown |

## Riskiest assumption

Fulfilment and notification teams will consume events instead of reading the
orders database.

## Glossary

| Term | Meaning here |
| :- | :- |
| Placed | the order was accepted and stored; not paid |
| Order line | one SKU with a quantity |

## Open Questions

- [ ] Baseline for orders missing in fulfilment (raised in discover, 2026-03-02)
- [ ] Target for manual reconciliation time (raised in discover, 2026-03-02)
- [ ] Who approves the event contract for fulfilment? (raised in discover, 2026-03-02)
