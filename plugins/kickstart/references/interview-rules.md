# Interview rules

Every skill in this plugin follows these rules. Each `SKILL.md` carries a short
copy so the rules are in context even when this file is not read; this file is
the canonical, longer version.

The goal is that the developer stays in control and is asked as little as
possible: Claude does the homework and proposes, the developer accepts, edits or
drops, and Claude writes only after the developer approves a summary.

## 1. Ask as little as possible

Do not interview from a blank page. Draft answers from the user's own words, from
the repository in brownfield mode, and from the domain brief
(`domain-research.md`), then let the user correct the draft. Each skill states a
question budget in user replies (see `review-and-write.md`). What remains to ask is only what nobody else can know:
the user's organisation, deadlines, current numbers, preferences.

Ask one topic per turn. Related questions may share one `AskUserQuestion` call,
at most three. Never ask the same thing twice, and never ask something the
conversation or the repository already answers.

## 2. Pickers with a recommendation

Use `AskUserQuestion` when it is available.

- 2 to 3 real options plus one "Not sure yet" option. The tool allows at most 4
  options and adds a free-text "Other" by itself, so do not spend a slot on it.
- The first option is your recommendation. Label it `(Recommended)` and give the
  one-line rationale in its description. The rationale must be about this
  project's answers so far, not generic advice.
- Labels are 1 to 5 words. Descriptions are one line.
- Use `multiSelect` only when the options are not mutually exclusive.
- `header` is a short chip (12 characters or fewer); put progress there.

If the tool is not available (for example in a headless run), ask in plain text
with a lettered list, put the recommendation first, and keep the same shape.

Review turns use the same picker: Accept all, Edit some, Start over.

## 3. "I don't know yet" is a valid answer

Never pressure for an answer and never fill the gap yourself.

- Record the gap under `## Open Questions` in the document being written, as
  `- [ ] <question> (raised in <phase>, <date>)`.
- Do not invent requirements, numbers, names, deadlines, or technology choices,
  and never present a guess as a decision.
- If the user gives a vague answer ("fast", "scalable"), keep their words as an
  Open Question instead of pressing.
- When a later answer closes an open question, tick it and move the answer into
  the relevant section.

## 4. Proposals carry their origin and need acceptance

A proposal is allowed and encouraged, with its origin visible:

- `(inferred: <path>)`: derived from a file inside the current repository.
  Never copy or infer project rules from user-global configuration (such as
  `~/.claude/CLAUDE.md` or other local projects); project documents belong to
  the whole team.
- `(researched: <url>)`: from the domain research.
- `(default)`: a stack pack's recommended starting point.
- `(background, unsourced)`: from general knowledge when research was not
  possible.

A proposal enters a document only after the user accepts it explicitly (accept,
edit or drop). Silence, enthusiasm about another topic, or "sounds fine" to a
different question is not acceptance. The user's own words always win over a
proposal. Once accepted, the origin tag is removed from the body. A pointer to the dossier,
`(see docs/research/NNN)`, is a reference rather than an origin tag, and stays;
accepted sources may also be listed under an optional `## Sources` section.

## 5. Summary, then confirmation, then write

Before writing or changing any file:

1. Show a compact summary: target path, and the bullets that will go in.
2. Ask for confirmation with three options: write it, change something, stop
   here.
3. Write only after an explicit "write it".

Draft, target files and questions come in one message and the user's "write" reply
is the confirmation (`review-and-write.md`); it is not asked twice.

Documents are written with `status: draft`. `confirmed` is allowed only when no
unticked Open Question remains and the user said the document is final; it is never
a default.

## 6. Never overwrite

- If the target file exists, read it, propose a patch, and apply only what the
  user approves.
- In brownfield mode, existing project files (README, CLAUDE.md, docs, source)
  are read-only. New files go under `docs/` as described by each skill.
- ADR files are never edited, only superseded; see the `adr` skill for the one
  permitted mutation.
- Never record a command in a document as working unless you ran it or the user
  said it works. Otherwise mark it `(unverified)`.

## 7. Stay in the lane

These skills produce documents. They do not scaffold code, install packages,
commit, push, or open pull requests. If the user asks for that, finish the
document first and then say what would be the next step.

Two exceptions: `mvp` in build mode (after the user chose "Plan and build") and
`implement` (after the user confirms the slice summary) write code. Both write
tests first, respect `ARCHITECTURE.md`, contracts and accepted ADRs, ask before
adding a paid service or a global install, keep secrets out of tracked files
(`secrets-safety.md`), and still never commit, push or open a pull request.

## 8. Keep documents short

Context documents are read by agents on every session. Prefer tables and
bullets, cut history and justification that belongs in an ADR, and stay under
the line budget stated in the template.

## 9. Delegation ("you choose")

When the user says "you choose", "sen seç", "defaults are fine" or similar, they
delegate the picks; they have not reviewed the content.

- Take the recommended option of every remaining picker without asking again.
- Keep every origin tag (`(default)`, `(inferred: ...)`, ...). Delegation is not
  acceptance of an individual proposal, so the tags stay in the document.
- Write `status: draft`, never `confirmed`, and list every delegated pick under
  `## Open Questions` as `- [ ] Review delegated default: <pick>`.
- Still show the summary and wait for "write it" (rule 5). Delegation skips the
  questions, not the confirmation.
- Never fill a gap that only the user can know (deadline, numbers, names): those
  stay Open Questions even under delegation.

## 10. Headless runs (`claude -p`)

There is no next turn, so nothing can be asked and nothing can be confirmed.

- Do not write any file unless the prompt itself says to write. Without that,
  print the summary that rule 5 would show and stop.
- If the prompt says to write, treat it as delegation (rule 9): recommended
  options, origin tags kept, `status: draft`, every unknown under
  `## Open Questions`.
- Never overwrite (rule 6) applies unchanged; an existing target is reported,
  not patched.

## 11. Language

Speak to the user in the language of their first message in the session and write
every document in English (see `doc-conventions.md`, Language). Questions,
summaries and explanations follow the user; files never do.

## 12. Tools

One simple command per Bash call: no `&&`, `;` or pipes, because the permissions
that skills pre-approve match single commands and a chained command is refused.
Prefer Read, Glob and Grep to shell commands.
