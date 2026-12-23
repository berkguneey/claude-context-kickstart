---
name: adr
description: Create, supersede or list architecture decision records in docs/adr/. Use when the user states a significant technical decision or reversal ("we will use X instead of Y", "record this decision", "why did we choose"). Not for trivial or easily reversed choices. Accepted ADRs are never edited, only superseded.
argument-hint: "[new <title> | supersede <number> | list]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
---

# adr

Maintains `docs/adr/`. Template: `${CLAUDE_PLUGIN_ROOT}/templates/ADR.md`.

Model hint (suggest only, never switch): `${CLAUDE_PLUGIN_ROOT}/references/model-guidance.md`

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ adr` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to record this decision as an ADR? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## The immutability rule

An accepted ADR is a historical record. Its context, options, decision and
consequences are never edited, not even to fix a typo in the reasoning.

The single permitted mutation: when a new ADR supersedes it, change the old
ADR's `status:` line to `superseded by ADR-NNNN` and add a `superseded-by:`
front matter line. Nothing else in the old file changes.

The second permitted edit is a language-only translation of an ADR written in
another language: keep the meaning, add the closing line `Translated from
<language> on <date>; the meaning is unchanged.`, and change nothing else (see
`doc-conventions.md`, Language).

Status values: `proposed`, `accepted`, `rejected`, `deprecated`,
`superseded by ADR-NNNN`. A `proposed` ADR may be edited freely until it is
accepted.

## Mode: new

1. Scan `docs/adr/` for the highest `NNNN-` prefix. The new number is the next
   one, four digits. Empty directory starts at `0001`.
2. Read `docs/context/*.md` and any ADR with overlapping keywords so the new
   record links to related decisions instead of repeating them.
3. **Draft first**: the conversation usually already holds the decision, the
   options and the reasons. Fill context, drivers, options (each with an honest
   advantage and drawback), outcome and consequences from it, tagged with their
   origin where they did not come from the user. Ask only for what is missing,
   usually the deciding reason, in the same message as the draft (budget: 1 reply). Status is
   `accepted` if decided, `proposed` if still being discussed.
4. If the user cannot choose, write the ADR as `proposed` and record the
   missing information as Open Questions. Do not pick for them.
5. **Review and write, in one message** (`${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`): the exact text of the record
   under `docs/adr/NNNN-kebab-title.md` and the README line; at most one question (usually the deciding reason); one picker: Write
   it (Recommended) / Edit some / Stop here. On "write", create the file, append one
   line to `docs/adr/README.md` (create it with a one-line heading if absent), and
   finish (the receipt hook reports the write).

### Batch mode (several decisions at once)

Used when `kickoff` hands over decisions whose exact text the user has already seen
and approved with a single "write". There is no
per-ADR confirmation and no new questions.

1. Number the records in order from the next free `NNNN`.
2. Draft each from what the conversation already holds: context, drivers, options
   with an honest advantage and drawback each, outcome and consequences. Status is
   `accepted` when the user decided it in this conversation, `proposed` when they did
   not. If a deciding reason is missing, write the record as `proposed` and add an
   Open Question; do not ask.
3. Write every file, then one update of `docs/adr/README.md`, (the receipt hook reports each file). Return the list to the caller so it can update its decisions table.

### Retroactive ADRs (brownfield)

For a decision already embedded in code, record it as `accepted` with the line
`Recorded retroactively on <date>; original date unknown.` in the context. The
reasons are what the user remembers or believes, not what you infer. If nobody
knows the reason, write exactly that under Context.

## Mode: supersede

1. Show the list of ADRs (number, title, status) and ask which one is being
   replaced. If an argument gave the number, confirm it.
2. Read the old ADR. Ask what changed: new information, new constraint, the old
   consequences materialised, a better option appeared.
3. Run the `new` flow for the replacement. In its front matter set
   `supersedes: ADR-NNNN` and in Context state what changed since the old
   decision.
4. Show a summary that includes the **one-line change** to the old file
   (`status: accepted` becomes `status: superseded by ADR-MMMM`). Ask for
   confirmation.
5. Write the new ADR first, then apply the status edit to the old one, then
   update `docs/adr/README.md`. Use `Edit` on the old file for that single
   line only, and re-read it to confirm nothing else changed.

## Mode: list

Read front matter of every file in `docs/adr/` and print a table: number,
title, status, supersedes, date. Flag broken chains (a `superseded-by`
pointing at a missing file, or a `superseded` ADR with no successor).

## Mode: deprecate

Same as supersede but with no replacement: ask why, then change status to
`deprecated` on the old ADR. Same one-line rule applies.

## Done when

- The ADR is within 60 lines, with a decision a reader can state in one
  sentence.
- Every option has a drawback.
- No existing accepted ADR was edited except the permitted status line.
- `docs/adr/README.md` lists the record.

## Additional resources

- Writing guide and examples: [references/writing-adrs.md](references/writing-adrs.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
