---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0018. Backend REST+SQL pack, feature contracts and implement skill

## Context and problem statement

Building a non-MVP backend service from scratch (for example a campaign service
with REST APIs and relational SQL tables) exposed three gaps: `java-spring-kafka`
assumes Kafka/event-driven messaging while `generic` omits REST and SQL rules;
`SPEC.md` and `ARCHITECTURE.md` line budgets leave no room for HTTP shapes and
table constraints; and implementation guidance ended at `plan` outside `mvp`.

## Decision drivers

1. Support language-agnostic REST + relational SQL backends without Kafka.
2. Capture HTTP contracts and relational schemas before coding without bloating
   `SPEC.md` beyond 150 lines.
3. Keep the always-on skill listing small (+1 skill, not +2).

## Considered options

### Add `backend-rest-sql`, `.contract.md` companion and `/kickstart:implement`
- Good: one extra skill, language-agnostic REST/SQL baseline, test-first
  slice execution under ADR/contract guardrails, `SPEC.md` stays <= 150 lines.
- Bad: widens the plugin beyond pure document generation (second exception to
  Rule 7 alongside `mvp` build mode).

### Separate `design` and `implement` skills
- Good: dedicated contract-design skill.
- Bad: adds two always-on skill descriptions against Claude Code's 1% budget.

### Stack pack only, no `implement` skill
- Good: stays strictly docs-only outside `mvp`.
- Bad: architectural and acceptance-test discipline drops when coding begins.

## Decision outcome

Chosen: **add `backend-rest-sql`, `docs/specs/NNN-slug.contract.md` (200-line
cap), and `/kickstart:implement`**. `implement` writes code only after explicit
per-slice confirmation, writes tests first, obeys ADRs and `secret_guard.py`,
and never commits or pushes.

## Consequences

- Easier: end-to-end disciplined delivery from kickoff through verified slices.
- Harder: one more skill description in the always-on listing (11 total).
- Must now be true: `scripts/validate` checks `.contract.md` files and Rule 7
  documents `implement` alongside `mvp`.

## Links

- `plugins/kickstart/stacks/backend-rest-sql.md`, `templates/CONTRACT.md`, `skills/implement/SKILL.md`
