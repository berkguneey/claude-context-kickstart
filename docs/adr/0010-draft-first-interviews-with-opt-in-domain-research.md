---
status: superseded by ADR-0020
date: 2026-11-30
deciders: author, pending maintainer review
superseded-by: ADR-0020
---

# 0010. Draft-first interviews with opt-in domain research

## Context and problem statement

A live trial showed the interviews asking too much: nine discovery questions for
a developer who had already named the domain. The developer expects Claude to
come prepared, as a colleague who has read about the field would. ADR 0001 set
"one question at a time, never guess" to keep the developer in control.

## Decision drivers

1. Fewer turns, without Claude deciding for the developer.
2. Everything in a document traceable to the developer or to a visible source.
3. Search queries leave the machine, so they must not carry project details.

## Considered options

### Keep question-by-question interviews
- Good: simplest to reason about; each answer is the user's own.
- Bad: slow, and asks what research or the repository could answer.

### Draft everything and write it
- Good: fastest.
- Bad: guesses become decisions; contradicts the developer-in-control principle.

### Draft first with origin tags, explicit acceptance, opt-in research
- Good: few turns; the user reviews a whole draft; nothing enters a document
  unaccepted; sources stay visible.
- Bad: relies on the model labelling origins and not treating silence as consent;
  research can be wrong or dated.

## Decision outcome

Chosen: **draft first**. Interview rule 1 becomes "ask as little as possible"
with per-skill turn budgets, and rule 4 adds origin tags and explicit acceptance.
Domain research starts by default after the intake, announced in one line and
stoppable with "skip research". Generic search terms only; thorough by default
(12 searches, 6 page reads at least); labels read-in-full versus summary; fetched pages are
untrusted; dossiers go to `docs/research/` after confirmation. Web tools are not
pre-approved. Refines ADR 0001; its no-guessing and confirm-first drivers hold.

## Consequences

- Easier: a few review turns per phase instead of a long interview.
- Harder: the draft-first behaviour has not been seen in a live session; the
  question budget and tag discipline depend on instruction-following.
- Must now be true: the README does not claim measured savings, and evals for
  these behaviours are still to be written.

## Links

- `plugins/kickstart/references/interview-rules.md`, `domain-research.md`
Amended 2026-12-01 (still proposed): research is on by default and thorough.
