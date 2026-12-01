---
contract-for: {{docs/specs/NNN-slug.md}}
status: {{draft|approved}}
date: {{YYYY-MM-DD}}
---

# Contract: {{Feature title}}

Companion to `{{docs/specs/NNN-slug.md}}`. Captures the HTTP API surface and
relational data model so endpoints, constraints and migrations are agreed before
implementation. Keep within 200 lines; link an OpenAPI file when one exists.

## Endpoints

| Method | Path | Auth | Idempotency | Success | Errors | OpenAPI |
| :- | :- | :- | :- | :- | :- | :- |
| {{POST}} | {{/v1/resource}} | {{role or scope}} | {{Idempotency-Key or natural}} | {{201}} | {{400, 409, 422}} | {{path or "inline"}} |

Error format: {{RFC 9457 application/problem+json or project standard}}.

## Request and response shapes

### {{METHOD /path}}

Request:
| Field | Type | Required | Constraints |
| :- | :- | :- | :- |
| {{field}} | {{type (exact units for money/rates)}} | {{yes|no}} | {{validation rule}} |

Response (`{{status}}`):
| Field | Type | Notes |
| :- | :- | :- |
| {{field}} | {{type}} | {{meaning or format}} |

Error codes: `{{ERROR_CODE}}` (`{{HTTP status}}`, {{when returned}}).

## Data model

### Table `{{table_name}}`
- Purpose: {{one line}}
- Primary key: {{column and strategy (UUIDv7, BIGINT sequence, etc.)}}
- Columns:
  | Column | SQL type | Nullable | Constraint / default |
  | :- | :- | :- | :- |
  | {{col}} | {{exact SQL type}} | {{no|yes}} | {{CHECK, FK, DEFAULT}} |
- Unique constraints & indexes:
  - {{index or unique constraint and the query/invariant it serves}}
- Concurrency control: {{optimistic version column, atomic update, FOR UPDATE, or unique key}}

## Migrations and compatibility

- Migration style: {{additive | expand-then-contract}}
- Backfill or existing data impact: {{none | description}}
- Backward compatibility: {{additive only | versioning note}}

## Open Questions

- [ ] {{question}} {{blocking|non-blocking}} (raised in spec, {{date}})
