# Review and write: one reply

A live end-to-end run needed 16 replies for one small project, most of them "is
that fine?" turns. A later review found the opposite risk: a user approving a
summary and getting a file they never read. So: one message, the real text, one
approval.

## The one message

1. **Questions first**, at most three, each with a recommendation where one exists
   and "Not sure yet". In a live run, questions placed under a long proposal were
   all skipped.
2. **The exact text** of each file, in a fenced block under its path. For an
   existing file, the diff. Lines you assumed end with `(assumed)`.
3. **One picker**: Write it (Recommended) / Edit some / Stop here. Say how to
   answer and approve at once, for example `write, 1A 2 unknown`.

## What is worth a question

Ask only when all three hold: the answer changes a file; nobody but the user can
know it; and no default is acceptable. Everything else is an `(assumed)` line or
an Open Question.

- Never ask team size, on-call, deadline, formatter or linter, or "any rule to
  add". Use the user's words if they gave them.
- Ask about: who the user is, who owns the data, the market or jurisdiction,
  hard-to-reverse architecture choices, what is off limits.
- With nothing worth asking, ask nothing.

## Reading the reply

- "write" (or the picker's Write it) is the confirmation. Apply the answers that
  come with it, write, and say which lines they changed.
- Answers without "write" are not a confirmation: show the changed lines and ask
  "Write it?" once.
- "Edit some": apply, show the changed lines, ask "Write it?".
- "Stop here": write nothing.
- Unanswered questions become Open Questions. Never ask twice.

## After the write

1. New documents are `status: draft`; `doc-conventions.md` says when `confirmed`
   is allowed, never with an Open Question left.
2. A hook prints one line per file written; do not print your own.
3. In one line, say what stayed open. "decide 0004 A" in a later reply closes it.

This protocol never removes the confirmation. It removes repeats, not consent.
