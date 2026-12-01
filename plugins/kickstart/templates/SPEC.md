---
spec: {{NNN}}
title: {{Feature title}}
status: {{draft|approved|implemented|dropped}}
date: {{YYYY-MM-DD}}
---

# {{NNN}}. {{Feature title}}

## Goal

As a {{user}}, I want {{capability}}, so that {{outcome}}.

## Scope

In:
- {{item}}

Out (see non-goals in `docs/context/PRODUCT.md`):
- {{item}}

## Acceptance criteria

### AC-1
Given {{state}}
When {{one action or event}}
Then {{observable outcome}}

## Edge cases and failures

| Case | Handled by | Decision |
| :- | :- | :- |
| {{case}} | {{AC-n or "deferred"}} | {{what the user decided}} |

## Contract changes

{{API endpoints, events, schemas, data structures the user stated; compatibility impact.}}

## Non-functional impact

{{Constraints from docs/context/CONSTRAINTS.md this feature touches, by NFR id.}}

## Dependencies

- {{specs, teams, ADRs this waits on}}

## Open Questions

- [ ] {{question}} {{blocking|non-blocking}} (raised in spec, {{date}})
