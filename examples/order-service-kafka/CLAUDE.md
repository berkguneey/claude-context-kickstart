# Fernhill Market order-service (fictional example)

Accepts orders over HTTP, stores them in MongoDB, and publishes `OrderPlaced`
events to Kafka through a transactional outbox.

@docs/context/PRODUCT.md
@docs/context/CONSTRAINTS.md

## Commands

- Build and unit tests: `./mvnw verify`
- Single test class: `./mvnw -Dtest=PlaceOrderIT test` (unverified)
- Start broker and database for integration tests: `docker compose -f deploy/local/compose.yml up -d` (unverified)
- Validate event contract: `npx @asyncapi/cli validate docs/asyncapi/order-service.yaml` (unverified)

## Conventions

- Events are published only through the outbox, never from a request thread:
  a crash between commit and publish would lose the event (ADR 0006).
- Every consumer is idempotent and has a duplicate-delivery test (ADR 0004).
- Event schema changes must pass the registry compatibility check before merge;
  a breaking change gets a new topic version (ADR 0005).
- Update `docs/asyncapi/order-service.yaml` in the same pull request as any schema change.
- Topic names follow `<domain>.<aggregate>.<event>.v<major>`.

## Do

- Write an acceptance test per `AC-n` in the spec you are implementing.
- Use real MongoDB (replica set) and Kafka containers in integration tests.
- Put the order id in log lines and propagate trace headers on Kafka records.

## Don't

- Don't read or write another service's database; consume its events or API.
- Don't edit an accepted ADR; supersede it with `/kickstart:adr`.
- Don't add payment logic; payment is a separate service (non-goal in PRODUCT.md).
- Don't edit migrations or schema files after merge.

## Context map (read when relevant, not imported)

- `docs/context/ARCHITECTURE.md`: before changing boundaries, stores or integrations.
- `docs/adr/`: before reversing a past decision.
- `docs/specs/`: the spec and plan for the feature at hand.

## Keeping docs current

Run `/kickstart:context-sync` at the end of every feature.
