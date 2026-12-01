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

## Interview rules (binding)

1. Ask as little as possible. Propose first: draft answers from the user's words,
   the repository and the domain research, and let the user correct them. Each
   skill states its question budget. Ask one topic per turn; related questions
   may share one picker (at most three).
2. Prefer `AskUserQuestion`: 2-3 real options plus "Not sure yet". Put your
   recommendation first, label it "(Recommended)", and give a one-line
   rationale in its description. Without the tool, ask in plain text with a
   lettered list.
3. "Not sure yet" is always valid. Record it under `## Open Questions`. Never
   present a guess as a decision, and never invent a requirement, number, name
   or date.
4. A proposal carries its origin: `(inferred: <path>)` from the repository,
   `(researched: <url>)` from research, `(default)` from a stack pack. It enters
   a document only after the user accepts it explicitly (accept, edit or drop);
   silence is not acceptance.
5. Before writing any file, show a summary of what goes where and get explicit
   confirmation. No confirmation, no write.
6. Never overwrite an existing file. If the target exists, propose a patch and
   write only what the user approves.
7. "You choose" (delegation) takes the recommended options but keeps the
   origin tags, writes `status: draft` and lists each delegated pick under
   Open Questions. Headless (`-p`) runs ask nothing and write nothing unless
   the prompt says to write; see the full rules.

Full rules: `${CLAUDE_PLUGIN_ROOT}/references/interview-rules.md`

Model hint (suggest only, never switch): `${CLAUDE_PLUGIN_ROOT}/references/model-guidance.md`

## Presence (binding)

- Begin every message you write under this skill with the tag `kickstart ▸ adr` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to record this decision as an ADR? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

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
5. **Review and write, in one message** (`${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`): the draft of the record;
   `Will write: docs/adr/NNNN-kebab-title.md (about N lines, status: ...)` and the
   README line; at most one question (usually the deciding reason); one picker: Write
   it (Recommended) / Edit some / Stop here. On "write", create the file, append one
   line to `docs/adr/README.md` (create it with a one-line heading if absent), and
   finish (the receipt hook reports the write).

### Batch mode (several decisions at once)

Used when `architecture` or `kickoff` hands over a list of decisions that the user
has already seen as one table and confirmed with a single "write all". There is no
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
