---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0007. List book-derived rule skills as a pinned, optional plugin

## Context and problem statement

Users of this marketplace asked for language-independent rules for clean code,
data and system design alongside the kickoff interviews. A third-party
repository, `ciembor/agent-rules-books` (MIT), already distils well-known
programming books into agent skills. It has no plugin manifest of its own.

## Decision drivers

1. Users should get these rules through the marketplace they already added.
2. No unreviewed change may reach users after they install.
3. Licence and attribution must stay with the original author.

## Considered options

### Copy the skill files into this repository
- Good: fully under our control; works offline.
- Bad: copies drift from upstream; the licence notice and attribution become our maintenance burden.

### List the upstream repository as a second plugin, pinned to a commit
- Good: nothing is copied; users get exactly the reviewed commit; updating is a one-line change.
- Bad: depends on the upstream repository staying reachable; the pin must be bumped by hand.

### Only recommend it in the README
- Good: no coupling.
- Bad: users must install and track it separately.

## Decision outcome

Chosen: **second plugin entry `engineering-rules`, source pinned to a full
commit SHA, eight skills selected**. The tree at the pinned commit was checked
to contain Markdown, a licence file and one image, with no scripts or hooks.
`scripts/validate` fails when an external source is not pinned to a 40-character
SHA.

## Consequences

- Easier: one marketplace, one `plugin install` for the rules.
- Harder: bumping the pin means reviewing the upstream diff; the rules are a
  third party's interpretation of the books, not the authors' own.
- Must now be true: README states the provenance, the pin, and that the rules
  were not evaluated for effect.

## Links

- `.claude-plugin/marketplace.json`
- `CONTRIBUTING.md` (updating the pin)
