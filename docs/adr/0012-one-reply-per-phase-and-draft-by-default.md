---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0012. One reply per phase; documents are drafts until no open question remains

## Context and problem statement

An early live end-to-end run needed 16 replies for one small project, wrote
`status: confirmed` on three documents that still had 17 open questions, left out
the write receipt in six of eight writes, and did the "thorough" research with
about 7 searches and 3 page reads. The cause was in the instructions: separate
review and write confirmations, one confirmation per ADR, `confirmed` as the
default in `discover`, a bundled example that showed `confirmed` with open
questions, and research budgets written as upper limits.

## Decision drivers

1. Fewer replies without removing consent.
2. A status that means something.
3. Research that delivers what the README promises.

## Considered options

### Keep separate confirmations
- Good: every step is explicit.
- Bad: many "is that fine?" turns; the user is asked what the draft already answers.

### One message per phase: draft, files to write, at most three questions, one picker
- Good: one reply per phase; the "write" reply is still explicit consent.
- Bad: a longer message; relies on the model sending everything at once.

## Decision outcome

Chosen: **one message per phase** (`references/review-and-write.md`), ADRs listed
as one table and written in batch, `status: draft` by default with `confirmed`
only when no Open Question remains and the user said so, receipts printed first
after a write with `kickoff` as fallback, and research with minimums (12 searches,
6 page reads, no skipped dimension, coverage tally before the brief).
`scripts/validate` fails a `confirmed` document with open questions;
`scripts/e2e/scorecard.py` measures the rest on a live run.

## Consequences

- Easier: about a third of the replies; honest statuses.
- Harder: longer messages; minimums are still instructions, not enforcement.
- Must now be true: the scorecard is run after instruction changes.

## Links

- `plugins/kickstart/references/review-and-write.md`
- `scripts/e2e/README.md`
