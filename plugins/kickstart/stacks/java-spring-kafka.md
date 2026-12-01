# Stack pack: java-spring-kafka

Java and Spring microservices that communicate through Apache Kafka, with a
NoSQL or relational store per service. Everything below is a prompt for the
interview or a checklist, not a statement about the user's project. Defaults
marked "recommend" are starting points the user can overrule; always give the
reason from the project's own answers.

Version-specific names (Spring Boot property keys, Kafka client settings) change
between releases. Before writing one into a document, ask the user which
versions they run or read it from their build files.

## Detect

Brownfield signals (any two suggest this pack):
- `spring-boot-starter-parent` or the Spring Boot plugin in `pom.xml` or Gradle.
- `spring-kafka`, `kafka-clients`, `spring-cloud-stream` with a Kafka binder.
- Schema Registry client or serializer dependencies (Avro, Protobuf, JSON Schema).
- Topic names in `application*.yml` or `@KafkaListener` annotations.
- An outbox table in migrations, or Debezium connector configuration.
- AsyncAPI documents (`asyncapi*.y*ml`).

## Discover

Ask in addition to the generic questions:
- Which business events does the domain emit that other teams care about?
- Who consumes this service's events today or in the near future?

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **Delivery guarantee the business needs**: is losing an event acceptable,
   is a duplicate acceptable, is out-of-order acceptable per entity?
2. **Event retention and replay**: how long must events be replayable?
3. **Kafka platform**: self-managed, managed service, or shared enterprise
   cluster? Who owns topic creation and ACLs?
4. **Schema governance**: is there a schema registry, and who approves schema
   changes?
5. **Data store**: any mandated database (document, wide-column, relational)?
6. **Throughput and partition limits**: peak events per second per topic and any
   partition-count limits (ask for numbers; do not suggest).
7. **PII in events**: may personal data appear in event payloads?

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Service boundaries**: one bounded context per service, one owning team
   each. Recommend a first-cut split by bounded context, and recommend fewer,
   larger services when the team is small. Justify from team size in
   CONSTRAINTS.
2. **Data ownership**: each service owns its store; no shared database between
   services. Ask about any exception and record it as an ADR.
3. **Store per service** (NoSQL or relational): decide from access patterns.
   Document stores fit aggregate-shaped reads and writes; wide-column stores fit
   known, high-volume query patterns; relational fits ad hoc queries and
   multi-row transactions. Ask which transactions the service needs; the
   outbox pattern needs the business write and the outbox write to commit
   atomically in the same store.
4. **Communication style per interaction**: command or query (synchronous, API)
   versus event (asynchronous, Kafka). Events state facts that happened;
   commands ask for something.
5. **Topic design**:
   - One topic per event type or per aggregate? Per aggregate keeps ordering
     across that aggregate's events; per event type simplifies consumers.
   - Naming convention (ask for the organisation's; if none, offer
     `<domain>.<aggregate>.<event>.v<major>`).
   - Partition key: recommend the aggregate id so all events of one entity land
     in one partition and keep their order.
   - Retention versus compaction: retention for event streams, compaction for
     "latest state per key" topics.
6. **Publishing reliability**: recommend the transactional outbox. Decide the
   relay: change data capture (for example Debezium's outbox event router) or a
   polling publisher. CDC gives lower latency and no polling load but adds
   infrastructure; polling is simple but adds delay and load. Ask which the team
   can operate.
7. **Consumer reliability**: recommend at-least-once delivery plus idempotent
   consumers. Ask how each consumer achieves idempotency: natural idempotency
   (upsert by key and version), or a processed-messages table whose unique
   constraint on the message id is written in the same transaction as the side
   effect.
8. **Ordering and concurrency**: which consumers need per-entity ordering?
   Concurrency cannot usefully exceed the partition count.
9. **Failure handling**: retry policy, backoff, dead-letter topic, who watches
   the dead-letter topic, and what "replay" means operationally. Prefer
   non-blocking retries (retry topics) when ordering does not matter and
   blocking retries when it does.
10. **Schema format and evolution**: Avro, Protobuf or JSON Schema, with a schema
    registry. Recommend a backward-compatible default so new consumers can
    read old data, and a rule that breaking changes get a new topic version.
    Ask which compatibility mode the registry enforces.
11. **Contracts**: recommend an AsyncAPI document per service describing
    channels, messages and which operations the service sends or receives, kept
    next to the code and linted in CI; OpenAPI for synchronous endpoints.
12. **Sagas**: for flows spanning services, orchestration (one coordinator) or
    choreography (services react to events)? Recommend choreography for two or
    three steps and orchestration beyond that, and ask who owns compensation.
13. **Observability**: trace context propagated in Kafka headers, correlation id
    in logs, consumer lag, outbox backlog age, dead-letter volume. Ask which
    tracing and metrics stack exists.
14. **Security**: authentication to the broker, per-service ACLs, encryption in
    transit, PII handling in payloads.
15. **Testing approach**: containers for Kafka and the store in integration
    tests, contract tests for event schemas, and how duplicates and
    out-of-order delivery are tested.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Service split and data ownership.
- Store choice per service.
- Event publishing through a transactional outbox, and the relay choice.
- Idempotent consumer strategy.
- Topic naming, partitioning key and retention policy.
- Schema format, registry and compatibility mode.
- Retry and dead-letter policy.
- Saga style (orchestration or choreography) for named flows.
- Contract documentation (AsyncAPI and OpenAPI) and where it is enforced.

## Architecture sections

Add to ARCHITECTURE.md:

- **Messaging contracts**: table of topics (name, key, producer, consumers,
  schema, retention or compaction) and a pointer to the AsyncAPI files.
- **Event flows**: sequence diagrams for the flows from the interview, showing
  outbox write, publication, and each consumer's side effect.
- **Reliability model**: delivery guarantee, idempotency mechanism per
  consumer, retry and dead-letter policy.
- **Schema governance**: format, registry, compatibility mode, who approves
  changes.

## Spec prompts

Edge cases to walk through for features in this stack:

- The same event delivered twice.
- Events for one entity arriving out of order, or a late event after a newer
  one.
- A consumer down for longer than topic retention.
- Poison message that always fails.
- Producer crashes after the database commit and before publishing.
- A schema change: does the new field break existing consumers?
- A replay of old events: does the consumer cause side effects twice
  (emails, charges)?
- Partition rebalance during processing.
- A downstream system slow or unavailable: does the consumer block the
  partition?
- Reading your own write: does the caller expect to see the result immediately
  after an asynchronous step?

For each criterion that involves an event, name the topic, the key and the
event type, or record an Open Question.

## Verify

What integration tests need in this stack:

- A real Kafka broker in a container and the service's real store in a
  container; avoid in-memory fakes for broker behaviour such as rebalancing.
- A way to assert on published events (consume from the topic in the test).
- Duplicate-delivery tests: publish the same message twice and assert one
  effect.
- Schema compatibility check in CI against the registry or the schema files.
- AsyncAPI document validation or lint in CI.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or removed topic names in configuration or annotations: update the
  messaging contracts table and the AsyncAPI file.
- Changed `value.schema` files or generated event classes: check the
  compatibility rule and the schema-governance section.
- A new migration creating or altering an outbox or processed-messages table.
- Changed retry, backoff, or dead-letter configuration: update the reliability
  model.
- Changed partition key in producer code: this is a `decision` finding.
- New consumer group ids or changed concurrency settings.
- Changed serializer or deserializer classes.
- AsyncAPI document and code disagree on channels.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Command to run the full test suite and to run a single test class.
- How to start the local broker and store for integration tests.
- Where event schemas and AsyncAPI files live, and the command that validates
  them.
- Rule: schema changes must pass the compatibility check before merge.
- Rule: every new consumer is idempotent and has a duplicate-delivery test.
- Rule: never publish to Kafka directly from a request transaction; go through
  the outbox.
- Rule: migrations are append-only after merge.
