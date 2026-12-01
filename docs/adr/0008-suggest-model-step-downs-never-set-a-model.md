---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0008. Suggest model step-downs; never set or suggest a larger model

## Context and problem statement

A user who runs a large model by default may want a smaller one for light
phases such as structured Q&A, and wants the plugin to make that easy. The
plugin must not exceed the user's own choice.

## Decision drivers

1. The user's model is a ceiling, never a floor.
2. Behaviour must hold for interviews that span many turns.
3. The user stays in control of what they spend.

## Considered options

### `model` front matter on light skills
- Good: declarative, no extra instructions.
- Bad: applies only for the turn in which the user types the command; skills run
  by Claude, as `kickoff` runs its phases, keep the session model; a fixed alias
  moves a user on a smaller model up.

### Run light phases in a forked subagent with a smaller model
- Good: a model is actually applied.
- Bad: interviews need to ask the user questions turn by turn; not verified to
  work from a forked skill, and it hides the conversation.

### Advice from the skill, applied by the user
- Good: never exceeds the user's choice; works across turns; costs a few lines.
- Bad: relies on the model following the instruction and knowing its own model;
  the user must type `/model`.

## Decision outcome

Chosen: **advice only**. `references/model-guidance.md` tells the skills when to
suggest a step-down, once, naming the model the user is on so they can return to
it. No skill sets `model`.

## Consequences

- Easier: the ceiling rule holds by construction.
- Harder: no automatic saving; effectiveness depends on instruction-following
  and has not been tested in a live session.
- Must now be true: README claims no numeric saving.

## Links

- `plugins/kickstart/references/model-guidance.md`
