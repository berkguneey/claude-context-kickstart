# Writing ADRs

## What deserves an ADR

Write one when a decision is hard to reverse, affects more than one component or
team, or a new teammate would ask "why on earth did we do it this way".

Do not write one for choices that are easy to change in a single pull request,
style preferences (those go in CLAUDE.md), or decisions with a single plausible
option.

## Shape of a good record

- **Title** states the decision, not the topic: "Use an outbox table for event
  publishing", not "Eventing".
- **Context** is forces, not history: constraints, incidents, deadlines, and
  what the team knew at the time.
- **Options** each carry an honest drawback. An option list where one choice has
  no drawback is a sign the real alternatives were not considered.
- **Outcome** gives the deciding reason in one or two sentences.
- **Consequences** name what becomes harder. A record with only upsides is not
  finished.

## Superseding, not editing

Reality changes; the record of what was decided and why does not. When a
decision changes:

1. Write a new ADR that says what changed.
2. Link both ways (`supersedes` in the new one, `superseded-by` in the old).
3. Flip only the old record's status line.

This keeps the trail of reasoning intact: a reader can see that the team chose
A for reasons R1, learned L, and moved to B.

## Status lifecycle

```text
proposed -> accepted -> superseded by ADR-NNNN
         \-> rejected
accepted -> deprecated
```

## Small worked example

```markdown
---
status: accepted
date: 2026-01-15
deciders: payments team
---
# 0007. Publish order events through an outbox table

## Context and problem statement
Order placement writes to the database and must publish an event. Writing to
both in one request can lose the event if the process dies in between.

## Considered options
- Outbox table plus relay. Con: one more component to run.
- Publish after commit in the request. Con: loses events on crash.
- Kafka transactions across DB and broker. Con: not possible; they are
  separate systems.

## Decision outcome
Outbox table plus relay, because it is the only option that cannot lose an
event when the process crashes after commit.

## Consequences
- Easier: the order write and its event succeed or fail together.
- Harder: consumers must tolerate duplicates; the relay needs monitoring.
```
