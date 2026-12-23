# Document conventions

Shared by every skill that writes a document.

## Front matter

Context documents (`docs/context/*.md`) start with:

```yaml
---
doc: product            # product | constraints | architecture
status: draft           # draft | confirmed
last-reviewed: 2026-01-15
covers:                 # globs of code/config this document describes
  - "src/**"
  - "pom.xml"
---
```

- `status` is `draft` by default. `confirmed` is allowed only when no unticked
  Open Question remains **and** the user said the document is final. A document
  with open questions is never `confirmed`, whatever the user accepted in the draft
  review (`scripts/validate` fails on it).
- `last-reviewed` is the date a human last confirmed the document still matches
  reality. `context-sync` updates it, but only after confirmation.
- `covers` is how `context-sync` maps a changed file to the documents that might
  now be wrong. Use real globs relative to the repo root. An empty list means
  the document is about intent, not code (for example PRODUCT.md), and is
  reviewed by asking, not by diffing.
- `covers-planned` (optional, same glob syntax) lists the places code is
  expected to appear in a greenfield repo, before any file matches. Keep real
  globs in `covers` only. `context-sync` ignores `covers-planned` for drift
  mapping; once a planned glob matches a file it proposes moving it to `covers`.

Specs and plans use their own front matter; see the templates.

## Open Questions

Every document ends with:

```markdown
## Open Questions

- [ ] Which region must hold EU customer data? (raised in constraints, 2026-01-15)
```

Tick (`[x]`) and move the answer into the body when resolved. Do not delete
ticked items in the same edit; leave them for the next review.

**Keep the list short and ranked.** At most 8 unticked items per document, the ones that
block a decision or an ADR first, each ending with what it blocks when that is known
(`blocks: ADR 0004`). Gaps that nothing blocks yet are merged into one item per theme
instead of one per number, for example `- [ ] Operational targets (latency,
availability, throughput, scale, budget) were not given.` A long list reads as noise
and gets ignored; the user can always ask for the detail.

## Origin tags (drafts)

Every item in a draft that did not come from the user carries its origin:
`(inferred: pom.xml)` from the repository, `(researched: https://example.org/x)`
from domain research, `(default)` from a stack pack, `(background, unsourced)`
from general knowledge. The tag is removed when the user accepts the item; a
pointer such as `(see docs/research/003)` is a reference, not an origin tag, and
stays. An unaccepted tagged item may stay in a draft document, never in a
`confirmed` one.
Accepted sources may be listed in an optional `## Sources` section at the end.

## Language

- Every document the plugin writes is in English, whatever language the user
  speaks: context documents, ADRs, specs, plans, research dossiers and
  `CLAUDE.md`. That covers headings, front matter and content.
- The conversation (questions, summaries, explanations) uses the language of the
  user's first message in the session, and changes only if the user changes it.
- When a decision depends on the user's exact wording, quote it in their language
  and add an English gloss. Proper nouns, product names and the names of legal
  instruments keep their original form.
- Existing documents in another language are never rewritten silently.
  `context-sync` proposes one translation patch per document. An accepted ADR may
  be translated in place as a language-only change, ending with the line
  `Translated from <language> on <date>; the meaning is unchanged.` That is the
  only edit to an accepted ADR besides its status line.

## Research documents

`docs/research/NNN-kebab-topic.md`, three digits, one dimension per file (market
and landscape, domain semantics, money and security pitfalls, regulation,
architecture patterns). Front matter: `doc: research`, `status`, `date`, `topic`.
They are evidence, not decisions: findings with source links, what was and was not
verified, proposals tagged `(researched: docs/research/NNN)`, and open questions.
They are read on demand and never imported by `CLAUDE.md`.

## Numbering

- ADRs: `docs/adr/NNNN-kebab-title.md`, four digits, next free number.
- Specs: `docs/specs/NNN-kebab-title.md`, three digits, plans next to them as
  `NNN-kebab-title.plan.md`, and optional HTTP/data contracts next to them as
  `NNN-kebab-title.contract.md`.
- Acceptance criteria inside a spec: `AC-1`, `AC-2`, ... stable once the spec is
  approved; add new numbers, never renumber.

## Line budgets

| Document | Budget |
| :- | :- |
| `CLAUDE.md` | 100 lines |
| `PRODUCT.md`, `CONSTRAINTS.md` | 80 lines each |
| `ARCHITECTURE.md` | 150 lines |
| ADR | 60 lines |
| Spec | 150 lines |
| Feature contract (`.contract.md`) | 200 lines |
| Research dossier file | 150 lines |

Budgets are a forcing function. When a document would exceed its budget, move
the detail into a spec or an ADR and link to it.
