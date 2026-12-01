---
doc: product
status: draft
last-reviewed: 2026-12-01
covers: []
---

# claude-context-kickstart: product brief

Provenance: a first draft from the `discover` skill's own steps, with the answers
taken from the project brief rather than a live interview. No maintainer has
confirmed these statements yet, so the status stays `draft`.

## Problem

A Claude Code session starts without durable knowledge of what the project is
for or why it is built the way it is. Developers either write nothing or fill a
blank template, and when a model fills it for them it guesses. The result is
context that is long, wrong in places, and silently out of date.

## Users

| User | Situation | Today they |
| :- | :- | :- |
| Developer starting a project | has an idea, no docs | write a CLAUDE.md from memory or copy a template |
| Developer adopting Claude Code on an existing repo | code exists, intent is in heads | let `/init` summarise the code, which cannot know intent |
| Tech lead standardising a team | wants the same context in every repo | share a template that drifts |

## Jobs to be done

1. Capture intent, constraints and decisions through questions, not guesses.
2. Keep that context short enough to load every session.
3. Notice when code and docs have drifted apart.

## First-release scope

- Eleven skills: kickoff, discover, constraints, architecture, adr, spec, plan,
  implement, claude-md, context-sync, mvp.
- Stack packs: five archetypes (backend-rest-sql, event-driven, frontend-web,
  mobile-app, fullstack-mvp) plus internal `base` fallback and shared SQL
  `data-modeling.md` reference.
- Greenfield and brownfield modes, plus local secret-guard and receipt hooks.
- Distribution as a Claude Code plugin through a GitHub marketplace.

## Non-goals

- No unconfirmed code generation or autonomous loops; `implement` and `mvp`
  build mode write code only after explicit per-slice/plan approval.
- No support for coding agents other than Claude Code in v0.1.
- No automatic commits, pushes or pull requests.
- No hosted service or GUI.

## Success metrics

| Metric | Measured by | Baseline | Target | By |
| :- | :- | :- | :- | :- |
| Skills that guess instead of recording an open question | issue reports labelled "interview misbehaviour" | unknown | unknown | unknown |
| SKILL.md files over 500 lines | `scripts/validate` | zero | zero | always |

## Riskiest assumption

A model following these instructions will really ask little, label every proposal
with its origin, and wait for confirmation before writing. This has not been observed in a live
session in this repository.

## Glossary

| Term | Meaning here |
| :- | :- |
| Greenfield, brownfield | no existing code, existing code |
| Stack pack | a Markdown file of decision prompts for one technology stack |
| Drift | a statement in a doc that the code no longer supports |

## Open Questions

- [ ] Baseline and target for interview misbehaviour reports (raised in discover, 2026-11-30)
- [ ] Which second stack pack to add first? (raised in discover, 2026-11-30)
- [ ] Is a live-session transcript set worth keeping in the repository? (raised in discover, 2026-11-30)
