---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0003. Import only short always-relevant docs from CLAUDE.md

## Context and problem statement

The brief asked for a root `CLAUDE.md` under about 100 lines that `@import`s the
context docs for progressive disclosure. Claude Code's memory documentation
states that an imported file is loaded together with the file that imports it
and that imports do not reduce context cost. Importing everything would give a
short file with a long context.

## Decision drivers

1. Per-session context cost.
2. Keeping `CLAUDE.md` itself short and reviewable.

## Considered options

### Import every context document
- Good: matches the brief.
- Bad: all documents load every session; no saving.

### Import nothing, reference everything by path
- Good: smallest always-on context.
- Bad: product intent and constraints would not be present unless Claude reads them.

### Import the two short docs, reference the rest by path
- Good: intent and constraints always present; architecture, ADRs and specs read on demand.
- Bad: two files still load every session.

## Decision outcome

Chosen: **import `PRODUCT.md` and `CONSTRAINTS.md` (80-line budgets each);
reference the rest by plain backticked path**.

## Consequences

- Easier: the cost is bounded and stated.
- Harder: users who want architecture always loaded must opt in.
- Must now be true: lint rule L2 warns above 250 lines of file plus imports.

## Links

- `plugins/kickstart/skills/claude-md/references/lint-rules.md`
