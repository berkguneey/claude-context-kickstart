---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
supersedes: ADR-0006
---

# 0017. Allow narrow local executables; keep MCP servers and network access out

## Context and problem statement

ADR 0006 chose "skills only: no hooks, no MCP servers" so that installing the plugin runs
nothing. Since then ADR 0013 and ADR 0015 shipped two hooks (`secret_guard.py`, `receipt.py`)
and ADR 0016 shipped read-only analysis scripts, each as an "exception to 0006". Three
context documents (`CLAUDE.md`, `CONSTRAINTS.md`, `ARCHITECTURE.md`) kept quoting 0006 as the
current rule, so the written rule and the shipped plugin disagreed. The rule is restated here
as it actually holds.

## Decision drivers

1. A reader must be able to learn what the plugin runs from one current record.
2. Code that runs on the user's machine needs a stated boundary, not case-by-case exceptions.
3. Every executable must be auditable and fail safe.

## Considered options

### Keep 0006 and record each executable as an exception
- Good: no new record.
- Bad: the rule stays false in its own text, and the next reader trusts the wrong one.

### Replace 0006 with a bounded rule for executables
- Good: one record states what is allowed, what is not, and what each executable must satisfy.
- Bad: a reviewer now has a boundary to police.

## Decision outcome

Chosen: **a bounded rule that replaces 0006**. Allowed: hooks and scripts that are local,
read-only toward the user's project (a hook may write only an optional audit log and a
per-session marker), Python standard library only, silent on network, fail open where a block
would be a bug, switchable off by an environment variable, covered by tests in CI, and
described in the README and `SECURITY.md`. Still banned without a new ADR: MCP servers, any
network access, and a `SessionStart` hook (kept on the roadmap as an idea).

## Consequences

- Easier: one record says what the plugin may run; `CLAUDE.md` points to it.
- Harder: a new hook or script needs an ADR that shows it meets every condition above.
- Must now be true: README and `SECURITY.md` list every shipped executable; `scripts/validate`
  and CI run their tests.

## Links

- Supersedes ADR 0006; builds on ADR 0013, 0015 and 0016. Code: `plugins/kickstart/hooks/`.
