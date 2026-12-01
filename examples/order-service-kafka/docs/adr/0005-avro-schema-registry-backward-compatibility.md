---
status: accepted
date: 2026-03-09
deciders: Orders team, platform team
---

# 0005. Avro with Schema Registry and backward compatibility

## Context and problem statement

Fulfilment and Notifications deploy on their own schedules. Event schemas will
change, and a change must not break a consumer that has not yet been updated.

## Decision drivers

1. Producers and consumers deploy independently.
2. The platform already runs a Schema Registry.

## Considered options

### Avro with the registry set to backward compatibility
- Good: the registry rejects incompatible changes at publish time.
- Bad: tooling and code generation to learn.

### JSON without a schema registry
- Good: easy to read and produce.
- Bad: nothing prevents a breaking change.

## Decision outcome

Chosen: **Avro, registry enforcing backward compatibility**. A change that
cannot be made compatibly gets a new topic version (`.v2`) and a migration
period with both topics.

## Consequences

- Easier: incompatible changes fail before they reach a consumer.
- Harder: consumers must be upgraded before producers when fields are removed.
- Must now be true: the AsyncAPI file and the registry subject are updated in the same pull request.

## Links

- `docs/asyncapi/order-service.yaml`
