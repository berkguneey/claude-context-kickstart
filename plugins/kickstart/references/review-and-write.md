# Review and write: one reply per phase

A live end-to-end run needed 16 replies for one small project, most of them
"is that fine?" turns: a review turn, then a separate write confirmation, then one
confirmation per ADR. The questions were few; the confirmations were many. This
protocol folds them together. Typical cost of a phase is one user reply, two if the
user edits.

## The one message

Send everything the user has to react to in a single message, in this order. The
decisions come first: in a live run the three highest-value questions sat under a
120-line proposal, the user answered "write" and skipped all three, and the ADRs that
depended on them were written as `proposed`.

1. **Decisions needed** (right after one line of intro; the tag and progress come
   first): at most three questions, each worth a document section or an ADR (see
   "What is worth a question"). Each has a recommendation where one exists and "Not
   sure yet". Say how to answer in one reply, for example `write, 1A 2B 3 unknown`.
2. **The draft**: a compact table, each item that did not come from the user tagged
   with its origin.
3. **What will be written**: one line per file, for example
   `Will write: docs/context/PRODUCT.md (about 60 lines, status: draft)`. This is the
   summary that rule 5 asks for.
4. **One picker**: Write it (Recommended) / Edit some / Start over / Stop here. Add one
   line before it that says what a bare "write" does: unanswered questions stay open
   and anything that depends on them is written as proposed.

## What is worth a question

Ask only when all three hold: the answer changes a document section or an ADR in
this phase; nobody but the user can know it; and no default is acceptable. Everything
else is a `(default)` in the draft or an Open Question.

- Never ask: team size or on-call, deadline, which formatter or linter, wrapper or
  global tool, "any rule to add". Take them from the user's own words if given,
  otherwise record one Open Question. Decisions about tools in a repository that has
  no code yet are never worth a question.
- Ask first: who the user is, who owns the data, the market or jurisdiction, the
  hard-to-reverse architecture choices, the deployment target when the user did not
  state one.
- A phase that has no question worth asking asks none; the message is then the draft,
  `Will write` and the picker.

## Reading the reply

- "write" (or the picker's Write it) is the explicit confirmation. Answers to the
  questions that come with it are applied first.
- A reply that only answers the questions is not a confirmation. Apply the answers,
  show only the rows that changed, and ask "Write it?" once.
- "Edit some": apply the listed edits, show only the changed rows, ask "Write it?".
- "Stop here": write nothing, leave the state file unchanged.
- Anything unanswered becomes an Open Question; never ask twice.

## After the write

1. Create the files. New documents are `status: draft`; see `doc-conventions.md`
   for when `confirmed` is allowed (never while Open Questions remain).
2. The receipt hook prints one line per file written (`presence.md`); do not print
   your own.
3. Under `kickoff`, continue straight into the next phase in the same message: the
   the next phase's draft, questions and picker. Do not ask whether to
   continue.

## Unanswered questions

Never re-ask. After the write, say in one line which questions stayed open and which
documents or ADRs carry `proposed` or an Open Question because of it, and that
"decide 0004 A" (or similar) in any later reply closes them.

## Several ADRs

Decisions that deserve an ADR are listed once, as a table (number, title, decision,
main alternative), inside the architecture message, and written together after the
same "write" reply (`adr`, batch mode). Never ask for one confirmation per ADR.

## Limits

This protocol never removes the confirmation: the user's explicit "write" is still
required, and "Stop here" always works. It removes repeats, not consent.
