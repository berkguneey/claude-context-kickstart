---
status: accepted
date: 2026-11-30
deciders: mission brief (maintainer)
---

# 0001. Every skill follows the same elicitation-first interview rules

## Context and problem statement

Template-filling skills let the model invent requirements to complete the form.
The developer must stay in control of what ends up in project context.

## Decision drivers

1. No guessed requirements, numbers or names.
2. No file is written without the developer approving a summary.
3. Behaviour is the same across skills, so users learn it once.

## Considered options

### Shared rules file only
- Good: one place to maintain.
- Bad: a skill can run without the file being read, so rules may be absent from context.

### Rules copied into every SKILL.md plus a canonical shared file
- Good: the rules are always in context when a skill runs.
- Bad: six short rules are duplicated nine times and must stay identical.

## Decision outcome

Chosen: **copy plus canonical file**, because the rules are the product and must
be in context whenever a skill runs. `scripts/validate` fails if a skill lacks
the `Interview rules (binding)` section.

## Consequences

- Easier: consistent behaviour; mechanical enforcement of presence.
- Harder: editing a rule means editing nine files; the validator checks presence, not equality.
- Must now be true: a change to a rule updates all copies in one commit.

## Links

- `plugins/kickstart/references/interview-rules.md`
