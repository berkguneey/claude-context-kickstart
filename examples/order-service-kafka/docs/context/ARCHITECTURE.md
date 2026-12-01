---
doc: architecture
status: draft
last-reviewed: 2026-04-20
covers:
  - "src/main/**"
  - "pom.xml"
  - "deploy/**"
  - "docs/asyncapi/**"
---

# Fernhill Market order-service: architecture

Fictional example. Decisions and reasons live in `docs/adr/`.

## System context

```mermaid
flowchart LR
  shopper([Shopper]) -->|HTTPS| web[Web shop]
  web -->|HTTPS/JSON| os[order-service]
  os -->|HTTPS/JSON| cat[Catalog service]
  os -.->|Kafka: order.order.placed.v1| ful[Fulfilment]
  os -.->|Kafka: order.order.placed.v1| not[Notifications]
```

## Containers

| Container | Responsibility | Tech | Owns data store |
| :- | :- | :- | :- |
| order-service | accepts orders, owns order lifecycle | Java 21, Spring Boot 3 | orders-db |
| orders-db | orders, outbox, processed messages | MongoDB replica set | (is the store) |
| outbox-connector | streams the outbox collection to Kafka | Debezium on Kafka Connect | none |

```mermaid
flowchart LR
  os[order-service] --> db[(orders-db)]
  db --> conn[outbox-connector]
  conn -.->|Kafka| bus([Kafka])
  os -->|HTTPS| cat[Catalog service]
```

## Bounded contexts

### Ordering
- Owns: order lifecycle, order lines, price snapshot taken at placement.
- Never owns: SKU data and current prices (Catalog), payment status.
- Hosted by: order-service.

## Data stores

| Store | Type | Owner (context) | Main access patterns | Consistency |
| :- | :- | :- | :- | :- |
| orders-db | document | Ordering | read and write one order by id; find by customer and idempotency key | strong within one order document |

## Integrations

| System | Direction | Protocol | Contract | On failure |
| :- | :- | :- | :- | :- |
| Catalog service | out | HTTPS/JSON | Catalog's OpenAPI | order rejected with a retryable error |
| Fulfilment, Notifications | out | Kafka | `docs/asyncapi/order-service.yaml` | events wait in the outbox until the connector recovers |

## Key flows

### Place order
1. Client sends `POST /orders` with an idempotency key.
2. order-service validates SKUs against Catalog.
3. In one transaction it writes the order and an outbox entry to orders-db.
4. The connector publishes the outbox entry to `order.order.placed.v1`, keyed by order id.
5. Consumers process the event; each de-duplicates on `eventId`.

## Cross-cutting

- Auth: bearer tokens validated at the gateway (platform-provided).
- Configuration and secrets: environment config; secrets from the secret manager.
- Observability: trace context in Kafka headers, correlation id in logs, alerts on outbox lag and consumer lag.
- Deployment topology: one deployment per environment, three replicas in production.

## Messaging contracts

| Topic | Key | Producer | Consumers | Schema | Retention |
| :- | :- | :- | :- | :- | :- |
| `order.order.placed.v1` | orderId | order-service | Fulfilment, Notifications | Avro, `OrderPlaced` | 7 days |

## Reliability model

- Delivery: at-least-once from the outbox; consumers are idempotent (ADR 0004).
- Retry and dead-letter: consumers retry with backoff, then dead-letter topic `order.order.placed.v1.dlt` watched by the owning team.
- Schema governance: Avro with Schema Registry, backward compatibility, breaking change means a new topic version (ADR 0005).

## Decisions

| ADR | Decision | Status |
| :- | :- | :- |
| 0001 | One service per bounded context, database per service | accepted |
| 0002 | MongoDB as the order store | accepted |
| 0003 | Outbox with polling relay | superseded by 0006 |
| 0004 | Idempotent consumers with a processed-messages collection | accepted |
| 0005 | Avro, Schema Registry, backward compatibility | accepted |
| 0006 | Outbox relay through change data capture | accepted |

## Open Questions

- [ ] Who operates Kafka Connect in production, platform team or Orders team? (raised in architecture, 2026-03-09)
- [ ] Is a second consumer-visible event (order cancelled) needed in v1? (raised in architecture, 2026-03-09)
