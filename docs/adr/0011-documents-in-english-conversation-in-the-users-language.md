---
status: accepted
date: 2026-12-01
deciders: user request
supersedes: ADR-0004
---

# 0011. Documents in English, conversation in the user's language

## Context and problem statement

In a live trial the documents came out mixed: English headings with Turkish
content. The user wants every generated document in English while the conversation
follows the language of their first message. ADR 0004 made accepted ADRs immutable
except for the status line, which leaves no way to bring an older non-English ADR
into line.

## Decision drivers

1. Documents are read by teammates and by agents in every session, so one language
   keeps them consistent and searchable.
2. The user should be able to talk in their own language.
3. Existing documents must not be rewritten silently.

## Considered options

### Follow the user's language everywhere
- Good: nothing to explain to the user.
- Bad: mixed-language repositories, and conventions, templates and checks that are written in English.

### Documents in English, conversation in the user's language
- Good: consistent documents; natural conversation.
- Bad: the user reads English documents; nuance can be lost in translation.

### Ask for the document language per project
- Good: flexible.
- Bad: one more question, against the ask-less principle.

## Decision outcome

Chosen: **documents are always English; the conversation follows the language of the
user's first message.** The user's exact wording is quoted with an English gloss when a
decision depends on it. Existing non-English documents are translated only through
patches the user approves, and an accepted ADR may be translated in place as a
language-only change that ends with `Translated from <language> on <date>; the meaning
is unchanged.` That is the only edit to an accepted ADR besides its status line, so
this ADR supersedes ADR 0004 and restates its rule with that exception.

## Consequences

- Easier: one language in every repository the plugin touches; mechanical checks stay simple.
- Harder: users who do not read English; translation can lose nuance, which the quoted wording is meant to limit.
- Must now be true: every skill carries the language bullet in its Presence section;
  `scripts/validate` fails on Turkish letters in this repository's documents (the
  Turkish README is exempt).

## Links

- `plugins/kickstart/references/doc-conventions.md` (Language)
- `docs/adr/0004-adrs-immutable-except-status-line.md`
