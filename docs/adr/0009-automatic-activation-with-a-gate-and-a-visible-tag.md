---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0009. Activate from ordinary prompts, with a gate and a visible tag

## Context and problem statement

Users should not need to type slash commands, and should be able to tell when the
plugin is active. A skill that starts on its own must not take over a
conversation the user wanted to be normal.

## Decision drivers

1. Natural prompts start the right skill.
2. The user can see, and refuse, a skill that Claude chose.
3. Installing the plugin stays free of side effects (ADR 0006).

## Considered options

### Descriptions only
- Good: nothing extra to maintain.
- Bad: a skill can start unannounced; nothing shows the plugin is active.

### Descriptions plus a gate question, a tag line and receipts
- Good: transparent; refusable; works across turns as standing instructions.
- Bad: instructions, not enforcement; Claude may omit them, and after compaction
  only the start of a skill is kept.

### A SessionStart hook for a banner and enforcement
- Good: reliable and visible from the first message.
- Bad: runs code at every session start; contradicts ADR 0006.

## Decision outcome

Chosen: **descriptions plus gate, tag and receipts**, written as a `Presence
(binding)` section near the top of every skill and detailed in
`references/presence.md`. `paths` is not used because it limits a skill to
matching files. Trigger cases live in `plugins/kickstart/evals/`; they are
written, not yet run.

## Consequences

- Easier: users get the plugin from a normal sentence, and can say no.
- Harder: descriptions must be kept precise; false starts are possible and the
  gate is the safety net; the listing budget is shared with every other skill.
- Must now be true: a change to a description is followed by running the evals.

## Links

- `plugins/kickstart/references/presence.md`
- `plugins/kickstart/evals/README.md`
