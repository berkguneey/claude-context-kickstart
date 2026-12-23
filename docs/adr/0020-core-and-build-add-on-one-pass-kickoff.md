---
status: proposed
date: 2026-12-23
deciders: maintainer chose approach C, pending review of this record
supersedes: ADR-0010
---

# 0020. A small core plugin, a build add-on, and a one-pass kickoff

## Context and problem statement

A review on 2026-12-23 read eleven skills, about 41-45k tokens of kickoff instructions, about
1,300 always-on tokens, several replies before any code, and web research that started without
being asked. See [the design](../plans/2026-12-23-v0.3-borrow-and-raise-design.md).

## Decision drivers

1. The first run must cost little: few replies, few tokens, short documents.
2. The user approves what is actually written.
3. Nothing already useful is thrown away.

## Considered options

### Narrow to four skills
- Good: smallest. Bad: loses `plan`, `implement` and `mvp`.

### Keep eleven skills and shorten them
- Good: no breaking change. Bad: always-on cost and the phase chain stay.

### Core plugin plus build add-on
- Good: small default, nothing lost. Bad: two plugins to version; 0.2 users change commands.

## Decision outcome

Chosen: **core plus add-on**, as the maintainer picked in the design review.

- `kickstart`: `kickoff`, `context-sync`, `spec`, `adr`, `claude-md`.
- `kickstart-build`: `plan`, `implement`, `mvp`, in the same marketplace.
- `discover`, `constraints` and `architecture` are no longer skills. `kickoff` writes
  `PRODUCT.md`, `CONSTRAINTS.md`, `CLAUDE.md` and the ADRs for decisions the user stated, in
  one message and after one approval. `ARCHITECTURE.md` is written only when asked.
- The message shows the exact text of every file. Anything Claude assumed keeps `(assumed)`
  in the file until the user confirms it.
- Web research runs only when the user asks. This supersedes ADR 0010.
- Files both plugins need are copied; `scripts/validate` fails when they differ.

## Consequences

- Easier: a cheaper first run; a build add-on that can change without touching the core.
- Harder: `/kickstart:plan`, `:implement` and `:mvp` become `/kickstart-build:...`, and
  `/kickstart:discover`, `:constraints` and `:architecture` are gone.
- Must now be true: both plugins carry the same version; size budgets are checked in CI.

## Links

- Amends ADR 0012 (one approval for the whole kickoff instead of one per phase).
- Plan: [2026-12-23-v0.3-core-and-addon-plan.md](../plans/2026-12-23-v0.3-core-and-addon-plan.md).
