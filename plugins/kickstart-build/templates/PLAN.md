---
plan-for: {{docs/specs/NNN-slug.md}}
status: {{draft|approved|in-progress|done}}
date: {{YYYY-MM-DD}}
---

# Plan: {{Feature title}}

## Slices

Each slice is demonstrable on its own. Order is by risk and dependency.

### Slice 1: {{walking skeleton}}
- Covers: {{AC-n}}
- Outcome: {{what can be shown}}
- Tasks:
  - [ ] {{one-commit task}}
- Done when: {{observable condition}}

## Test strategy

| Slice | AC | Level | How |
| :- | :- | :- | :- |
| 1 | {{AC-n}} | {{unit|integration|contract|end to end}} | {{harness the project already uses}} |

## Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
| :- | :- | :- | :- | :- |
| {{risk}} | {{low|medium|high}} | {{low|medium|high}} | {{mitigation or "accepted"}} | {{owner or "unassigned"}} |

## Rollout and compatibility

{{flags, migrations, backward compatibility, rollback, as the user decided}}

## Decisions needed

- {{assumption the plan makes, with ADR link if recorded}}

## Open Questions

- [ ] {{question}} (raised in plan, {{date}})
