---
status: superseded by ADR-0006
date: 2026-03-09
deciders: Orders team
superseded-by: ADR-0006
---

# 0003. Publish events through an outbox with a polling relay

## Context and problem statement

Placing an order writes to the database and must publish an event. Doing both in
one request can lose the event if the process dies between them. Nobody on the
team has operated change data capture tooling.

## Decision drivers

1. An accepted order must never lack its event.
2. The team can run only components it already knows.

## Considered options

### Outbox table with a polling relay inside order-service
- Good: no new infrastructure; easy to reason about.
- Bad: publication delay equals the polling interval; polling load grows with volume.

### Publish directly after the commit
- Good: simplest.
- Bad: loses the event when the process crashes after the commit.

## Decision outcome

Chosen: **outbox with a polling relay**, because it cannot lose an event and uses
only components the team already runs.

## Consequences

- Easier: the order write and its event succeed or fail together.
- Harder: publication delay is bounded below by the polling interval.
- Must now be true: consumers tolerate duplicates; an alert exists on outbox backlog age.

## Links

- Replaced by `0006-outbox-relay-through-change-data-capture.md`
