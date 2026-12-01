# Stack pack: event-driven

Event-driven services and microservices communicating through a message broker
(Apache Kafka, RabbitMQ, AWS SQS/SNS, NATS, Apache Pulsar, Redis Streams), in
any language (Java/Spring, Go, TypeScript/Node, Python, .NET, Rust), with a
relational or NoSQL store per service. Everything below is a prompt for the
interview or a checklist, not a statement about the user's project. Defaults
marked "recommend" are starting points the user can overrule; always give the
reason from the project's own answers.

When a service uses a relational SQL store, also apply
`${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`. Version-specific broker
and framework settings change between releases; read them from manifests or ask.

## Detect

Brownfield signals (any two suggest this pack, taking priority over
`backend-rest-sql` when a broker is present):
- Broker client dependencies (`spring-kafka`, `kafka-clients`, `spring-amqp`,
  `kafkajs`, `confluent-kafka`, `sarama`, `amqplib`, `pika`, AWS SQS/SNS SDK,
  `nats`).
- Schema Registry client or serializer dependencies (Avro, Protobuf, JSON
  Schema).
- Topic/queue names in configuration or consumer annotations (`@KafkaListener`,
  `@RabbitListener`, queue handlers).
- An outbox table in migrations or Debezium/CDC connector configuration.
- AsyncAPI documents (`asyncapi*.y*ml`).

Greenfield: matches when the user describes event-driven microservices, Kafka,
RabbitMQ, SQS/SNS, NATS, Pulsar, outbox, or asynchronous event streaming.

## Discover

Ask in addition to the base questions:
- Which business events does the domain emit that other teams care about?
- Who consumes this service's events today or in the near future?

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **Delivery guarantee the business needs**: is losing an event acceptable,
   is a duplicate acceptable, is out-of-order acceptable per entity?
2. **Event retention and replay**: how long must events be replayable?
3. **Broker platform**: self-managed, managed service, or shared enterprise
   cluster? Who owns topic/queue creation and ACLs?
4. **Schema governance**: is there a schema registry, and who approves schema
   changes?
5. **Data store**: any mandated database (relational, document, wide-column)?
6. **Throughput and partition limits**: peak events per second per topic and any
   partition-count limits (ask for numbers; do not suggest).
7. **PII in events**: may personal data appear in event payloads?

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Service boundaries**: one bounded context per service, one owning team
   each. Recommend fewer, larger services when the team is small; justify every
   split from CONSTRAINTS.
2. **Data ownership**: each service owns its store; no shared database between
   services. Record any exception as an ADR.
3. **Store per service** (relational or NoSQL): decide from access patterns.
   The transactional outbox requires the business write and the outbox write to
   commit atomically in the same store.
4. **Communication style per interaction**: synchronous command/query (HTTP/gRPC)
   versus asynchronous event (broker). Events state facts that happened;
   commands ask for something.
5. **Topic/queue design**:
   - One topic per event type or per aggregate? Per aggregate preserves ordering
     across an entity's events; per event type simplifies consumers.
   - Naming convention (ask for the organisation's; if none, offer
     `<domain>.<aggregate>.<event>.v<major>`).
   - Partition key: recommend the aggregate id so one entity's events stay
     ordered in one partition.
   - Retention versus compaction: retention for event streams, compaction for
     latest-state-per-key topics.
6. **Publishing reliability**: recommend the transactional outbox. Choose the
   relay: change data capture (for example Debezium) or a polling publisher.
7. **Consumer reliability**: recommend at-least-once delivery plus idempotent
   consumers (natural upsert by key/version, or a processed-messages table with
   a unique constraint written in the same transaction as the side effect).
8. **Ordering and concurrency**: which consumers need per-entity ordering?
   Consumer concurrency cannot usefully exceed partition count.
9. **Failure handling**: retry policy, backoff, dead-letter topic/queue, who
   monitors it, and operational replay. Prefer non-blocking retries when
   ordering does not matter and blocking retries when it does.
10. **Schema format and evolution**: Avro, Protobuf or JSON Schema with a
    registry. Recommend backward compatibility by default and a new topic
    version for breaking changes.
11. **Contracts**: recommend an AsyncAPI document per service describing
    channels and messages, linted in CI; OpenAPI/gRPC specs for sync APIs.
12. **Sagas**: choreography for two or three steps, orchestration beyond that;
    name who owns compensation.
13. **Observability**: trace context propagated in message headers, correlation
    id in logs, consumer lag, outbox backlog age, dead-letter volume.
14. **Security**: broker auth, per-service ACLs, TLS in transit, PII handling.
15. **Testing approach**: real broker and store containers in integration tests,
    contract tests for schemas, duplicate and out-of-order delivery tests.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Service split and data ownership.
- Store choice per service.
- Event publishing through a transactional outbox and the relay choice.
- Idempotent consumer strategy.
- Topic/queue naming, partition key and retention policy.
- Schema format, registry and compatibility mode.
- Retry and dead-letter policy.
- Saga style (orchestration or choreography) for named flows.
- Contract documentation (AsyncAPI and OpenAPI) and CI enforcement.

## Architecture sections

Add to ARCHITECTURE.md:

- **Messaging contracts**: table of topics/queues (name, key, producer,
  consumers, schema, retention or compaction) and pointer to AsyncAPI files.
- **Event flows**: sequence diagrams showing outbox write, publication, and
  each consumer's side effect.
- **Reliability model**: delivery guarantee, idempotency mechanism per
  consumer, retry and dead-letter policy.
- **Schema governance**: format, registry, compatibility mode, approvers.

## Spec prompts

Edge cases to walk through for features in this stack:

- The same event delivered twice.
- Events for one entity arriving out of order or late.
- A consumer down longer than topic retention.
- Poison message that always fails.
- Producer crashes after DB commit and before publishing.
- Schema change: does the new field break existing consumers?
- Replay of old events: does the consumer trigger side effects twice (charges,
  emails)?
- Partition rebalance during processing.
- Slow or unavailable downstream dependency blocking the partition.
- Read-your-own-write expectations after an asynchronous step.

For each criterion involving an event, name the topic/queue, key and event type,
or record an Open Question.

## Verify

What integration tests need in this stack:

- A real broker in a container and the service's real store in a container;
  avoid in-memory fakes for broker semantics.
- Assertion on published events by consuming from the real topic/queue.
- Duplicate-delivery tests: publish twice and assert one effect.
- Schema compatibility check and AsyncAPI lint in CI.

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or removed topic/queue names in config or annotations: update messaging
  contracts and AsyncAPI.
- Changed schema files or event classes: check compatibility rules.
- New migration creating or altering an outbox or processed-messages table.
- Changed retry, backoff, dead-letter, partition key or concurrency settings
  (partition key change is a `decision` finding).
- AsyncAPI document and code disagree on channels.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to run the full test suite, a single test, and start local broker
  and store containers.
- Where event schemas and AsyncAPI files live, and the validation command.
- Rule: schema changes must pass compatibility checks before merge.
- Rule: every consumer is idempotent with a duplicate-delivery test.
- Rule: never publish directly from a request transaction; use the outbox.
- Rule: migrations are append-only after merge.
