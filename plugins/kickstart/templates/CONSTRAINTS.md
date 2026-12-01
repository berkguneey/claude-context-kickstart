---
doc: constraints
status: draft
last-reviewed: {{YYYY-MM-DD}}
covers:
  - "{{CI, Dockerfile or IaC globs, if they exist}}"
---

# {{Project name}}: constraints

Hard constraints block the project if violated. Preferences only make it worse.

## Hard constraints

- {{must / must not, with the reason the user gave}}

## Preferences

- {{nice to have}}

## Non-functional requirements

| ID | Metric | Target | Measured by |
| :- | :- | :- | :- |
| NFR-1 | {{metric}} | {{target}} | {{tool or method}} |

Anything without all three columns is an Open Question below.

## Regulatory topics to check

{{Topics only, not legal advice, each ending with (see docs/research/NNN), or the jurisdiction if known, or "jurisdiction unknown".}}

## Team

{{size, roles, on-call, skills the team lacks}}

## Deployment

{{cloud or on-prem, orchestrator, environments, release cadence, who approves production}}

## Scale

{{order of magnitude for users, request rate, event rate, data volume, peak shape}}

## Data, compliance and security

{{data classes, retention, residency, regulations, authentication, secrets handling}}

## Budget and deadlines

{{ceilings and dates as the user stated them, with consequences of missing them}}

## Integrations and mandates

| System or technology | Required, banned or given | Reason |
| :- | :- | :- |
| {{name}} | {{required|banned|given}} | {{reason or "none given"}} |

## Open Questions

- [ ] {{question}} (raised in constraints, {{date}})
