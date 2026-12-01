# Architecture decision records

Fictional example. ADRs are never edited after acceptance; a changed decision is
a new ADR that supersedes the old one.

- [0001](0001-one-service-per-bounded-context.md): One service per bounded context, database per service (accepted)
- [0002](0002-mongodb-as-order-store.md): Use MongoDB as the order store (accepted)
- [0003](0003-outbox-with-polling-relay.md): Outbox with a polling relay (superseded by 0006)
- [0004](0004-idempotent-consumers.md): Idempotent consumers with a processed-messages collection (accepted)
- [0005](0005-avro-schema-registry-backward-compatibility.md): Avro, Schema Registry, backward compatibility (accepted)
- [0006](0006-outbox-relay-through-change-data-capture.md): Outbox relay through change data capture (accepted, supersedes 0003)
