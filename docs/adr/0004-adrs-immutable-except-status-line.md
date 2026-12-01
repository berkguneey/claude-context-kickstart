---
status: superseded by ADR-0011
date: 2026-11-30
superseded-by: ADR-0011
deciders: mission brief (maintainer)
---

# 0004. ADRs are immutable except the status line

## Context and problem statement

The brief says ADRs are never edited, only superseded. A reader of an old ADR
needs to learn that it was superseded without searching every newer file.

## Decision drivers

1. The reasoning at decision time must stay intact.
2. A superseded record must say so where the reader lands.

## Considered options

### Never touch the old file
- Good: strictly immutable.
- Bad: the old file still claims to be accepted.

### Change only the status line (and add a link) in the old file
- Good: the reader is redirected; reasoning is unchanged.
- Bad: one permitted mutation to police.

## Decision outcome

Chosen: **status line and `superseded-by` link only**, applied by the `adr` skill
with a one-line `Edit` and a re-read. `scripts/validate` checks that every
`superseded by ADR-N` points to an existing ADR that declares the reverse link.

## Consequences

- Easier: chains are visible and machine-checked.
- Harder: nothing else may change, including typo fixes in the reasoning.
- Must now be true: a correction is a new ADR.

## Links

- `plugins/kickstart/skills/adr/SKILL.md`
