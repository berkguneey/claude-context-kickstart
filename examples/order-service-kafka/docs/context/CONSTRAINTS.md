---
doc: constraints
status: draft
last-reviewed: 2026-04-20
covers:
  - ".github/workflows/**"
  - "Dockerfile"
  - "deploy/**"
---

# Fernhill Market order-service: constraints

Fictional example. Numbers below were invented for the example.

## Hard constraints

- Runs on the company's Kubernetes platform (platform team mandate).
- Uses the shared managed Kafka cluster; topics are created by the platform team.
- No shared database with other services (decision ADR 0001).
- Personal data in events limited to customer id (privacy office rule).

## Preferences

- Same language and framework as the other Orders-team services.

## Non-functional requirements

| ID | Metric | Target | Measured by |
| :- | :- | :- | :- |
| NFR-1 | p99 latency of `POST /orders` | under 400 ms | APM dashboard, rolling 5 minutes |
| NFR-2 | Time from order commit to event on the topic | under 5 seconds at p99 | outbox lag metric |
| NFR-3 | Placed orders lost after a 201 response | zero | daily reconciliation job |

## Team

Five engineers, one on call per week. Two have run Kafka consumers in
production; nobody has operated Debezium.

## Deployment

Kubernetes, three environments (dev, staging, production), weekly release,
production changes approved by the tech lead.

## Scale

Hundreds of orders per minute at the daily peak; bursts during campaigns.
Order volume per year in the millions.

## Data, compliance and security

Customer id and delivery references are personal data. GDPR applies. Secrets in
the platform's secret manager.

## Budget and deadlines

Go live before the autumn campaign; slipping means campaign orders go through
the old path and reconciliation continues.

## Integrations and mandates

| System or technology | Required, banned or given | Reason |
| :- | :- | :- |
| Catalog service (REST) | given | owns SKUs and prices |
| Managed Kafka and Schema Registry | required | platform standard |
| Java 21, Spring Boot 3 | required | team standard |

## Open Questions

- [ ] Availability target for order placement (raised in constraints, 2026-03-02)
- [ ] Data residency for order data (raised in constraints, 2026-03-02)
- [ ] Retention period for placed orders (raised in constraints, 2026-03-02)
