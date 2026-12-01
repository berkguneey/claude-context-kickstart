---
status: accepted
date: 2026-03-09
deciders: Orders team
---

# 0001. One service per bounded context, database per service

## Context and problem statement

Four systems read the shared orders database today, so any schema change needs
four teams to agree. The Orders team owns one bounded context (Ordering) and has
five engineers.

## Decision drivers

1. Other systems must stop depending on our storage layout.
2. A five-person team cannot run many services.

## Considered options

### Keep the shared database
- Good: no new infrastructure.
- Bad: the coupling that caused the problem stays.

### One service owning its database, others integrate through events and APIs
- Good: the schema becomes private; the contract is explicit.
- Bad: other teams must change how they read order data.

### Several fine-grained services
- Good: independent scaling per capability.
- Bad: more to operate than the team can support for one context.

## Decision outcome

Chosen: **one service, order-service, owning its database**, because it removes
the shared-schema coupling without more services than the team can run.

## Consequences

- Easier: schema changes need no cross-team agreement.
- Harder: fulfilment and notifications must consume events.
- Must now be true: an event contract exists before the shared tables are closed.

## Links

- `docs/context/PRODUCT.md` (riskiest assumption)
