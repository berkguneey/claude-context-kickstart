# C4-lite conventions

Based on the C4 model's first two levels, plus a short "internals" section only
where it earns its place. Component-level and code-level diagrams are out of
scope: they rot fastest and the code is the better source.

## Levels

| Level | Question it answers | Diagram |
| :- | :- | :- |
| 1. System context | Who uses the system, what does it depend on? | one flowchart |
| 2. Containers | What is deployed, what stores data, how do they talk? | one flowchart |
| 3. Internals (optional) | How is one hard container organised? | a bullet list, not a diagram |

## Mermaid conventions

- Use `flowchart LR` for levels 1 and 2, `sequenceDiagram` for flows.
- Node text: `Name<br/>responsibility in four words`.
- Edge text: protocol and direction of data, for example `HTTPS/JSON` or
  `Kafka: order.placed`.
- Sync calls use solid arrows `-->`; async messaging uses dotted `-.->`.
- Data stores use cylinder shapes: `db[(Orders DB)]`.
- Maximum ten nodes per diagram. If you need more, the diagram is hiding a
  missing boundary; split by bounded context.

```mermaid
flowchart LR
  user([Customer]) -->|HTTPS| api[Order API<br/>accepts orders]
  api --> db[(Orders DB)]
  api -.->|Kafka: order.placed| bus([Event bus])
  bus -.-> ship[Shipping<br/>external system]
```

## Bounded context entry

```markdown
### Ordering
- Owns: order lifecycle, order lines, pricing snapshot.
- Never owns: stock levels, payment status.
- Hosted by: order-service.
- Language: "order", "line", "placement" (see glossary in PRODUCT.md).
```

## Flow entry

Name the flow, then list steps as numbered lines with who acts and what is
persisted or published. Put ordering and idempotency requirements on the step
that needs them.

## Brownfield rules

- Draw only what the code or config shows, then ask the user to confirm.
- Anything the code suggests but cannot prove (a service that is "probably
  deprecated") is an Open Question, not a diagram element.
- Prefer the names used in code and config over invented names.
