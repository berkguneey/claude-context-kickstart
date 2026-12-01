---
status: superseded by ADR-0017
date: 2026-11-30
deciders: author, pending maintainer review
superseded-by: ADR-0017
---

# 0006. Ship skills only in v0.1: no hooks, no MCP servers

## Context and problem statement

Hooks could print a context summary at session start and MCP servers could add
tools. Both execute code on the user's machine when the plugin is enabled.

## Decision drivers

1. Installing the plugin must be side-effect free.
2. Smaller surface to review and secure.

## Considered options

### Skills only
- Good: installing runs nothing; the whole plugin is readable Markdown.
- Bad: no automatic session-start summary.

### Skills plus a SessionStart hook
- Good: a short context summary every session.
- Bad: code runs on every session start; needs a careful script and tests.

## Decision outcome

Chosen: **skills only**. The SessionStart hook stays on the roadmap.

## Consequences

- Easier: simple security story; no platform-specific scripts.
- Harder: no automatic reminder to run `context-sync`.
- Must now be true: README roadmap lists the hook as an idea, not a promise.

## Links

- `SECURITY.md`
