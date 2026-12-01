---
doc: architecture
status: draft
last-reviewed: {{YYYY-MM-DD}}
covers:
  - "{{source roots}}"
  - "{{manifests, Dockerfiles, IaC, AsyncAPI and OpenAPI files}}"
---

# {{Project name}}: architecture

Decisions and their reasons live in `docs/adr/`. This file describes the
current shape.

## System context

```mermaid
flowchart LR
  {{actors and external systems around the system, at most ten nodes}}
```

## Containers

| Container | Responsibility | Tech | Owns data store |
| :- | :- | :- | :- |
| {{name}} | {{one line}} | {{language/framework}} | {{store or "none"}} |

```mermaid
flowchart LR
  {{containers, stores and their connections}}
```

## Bounded contexts

### {{Context name}}
- Owns: {{what}}
- Never owns: {{what}}
- Hosted by: {{container}}

## Data stores

| Store | Type | Owner (context) | Main access patterns | Consistency |
| :- | :- | :- | :- | :- |
| {{name}} | {{type}} | {{context}} | {{queries}} | {{expectation}} |

## Integrations

| System | Direction | Protocol | Contract | On failure |
| :- | :- | :- | :- | :- |
| {{name}} | {{in/out}} | {{protocol}} | {{where defined}} | {{behaviour}} |

## Key flows

### {{Flow name}}
1. {{who acts, what is persisted or published}}

## Cross-cutting

- Auth: {{decided mechanism or "see Open Questions"}}
- Configuration and secrets: {{decided approach}}
- Observability: {{decided approach}}
- Deployment topology: {{decided approach}}

## Stack pack sections

{{Sections the chosen stack pack adds, for example messaging contracts or outbox.}}

## Alternatives considered

| Option | Seen in | Trade-off | Source |
| :- | :- | :- | :- |
| {{option}} | {{products or patterns}} | {{trade-off}} | {{docs/research/NNN}} |

## Proposed extensions

- {{proposal ending with (see docs/research/NNN); needs a spec or an ADR}}

## Decisions

| ADR | Decision | Status |
| :- | :- | :- |
| {{0001}} | {{title}} | {{status}} |

## Open Questions

- [ ] {{question}} (raised in architecture, {{date}})
