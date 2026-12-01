---
status: accepted
date: 2026-04-20
deciders: Orders team, platform team
supersedes: ADR-0003
---

# 0006. Relay the outbox through change data capture

## Context and problem statement

ADR 0003 chose a polling relay because the team had no experience with change
data capture. In staging load tests the polling interval dominated the time from
commit to event, and the polling queries added load to orders-db. The platform
team has since offered to operate Kafka Connect.

## Decision drivers

1. NFR-2: event on the topic within the target after commit.
2. The Orders team must not operate new infrastructure alone.

## Considered options

### Debezium MongoDB connector with its outbox event router
- Good: events are read from the change stream, so no polling load and low delay.
- Bad: a new component; the connector configuration becomes part of the contract.

### Keep polling and shorten the interval
- Good: no new component.
- Bad: delay and load trade off against each other; neither improves for free.

## Decision outcome

Chosen: **change data capture through the platform-operated connector**,
because it meets NFR-2 without extra load, and the platform team operates it.

## Consequences

- Easier: lower publication delay; no relay code in order-service.
- Harder: connector upgrades and configuration need coordination with the platform team.
- Must now be true: the outbox document shape is a contract with the connector; alert on connector lag instead of polling backlog.

## Links

- Supersedes `0003-outbox-with-polling-relay.md`
- `docs/context/CONSTRAINTS.md` (NFR-2)
