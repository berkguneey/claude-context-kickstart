---
name: discover
description: Interview the developer about the problem, users, scope, non-goals and success metrics and write docs/context/PRODUCT.md. Use when the user asks what they are building and why, wants a product brief, PRD or scope definition, or kickoff reaches discovery. Unknowns become Open Questions, never guesses.
argument-hint: "[greenfield|brownfield] [stack]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
---

# discover

Produces `docs/context/PRODUCT.md`: why the project exists and where its edges
are. Template: `${CLAUDE_PLUGIN_ROOT}/templates/PRODUCT.md`.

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

- Begin every message you write under this skill with the tag `kickstart ▸ discover` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to run a short interview to define the problem, users and scope? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Before you ask anything

1. If `docs/context/PRODUCT.md` exists, read it. Ask whether to refine it
   (patch mode) or stop. Never start over silently.
2. In brownfield mode, read `README*` and manifest descriptions and prepare
   pre-filled answers marked `(inferred: <path>)`. Ask the user to confirm or
   correct each one instead of asking from scratch.
3. Read the stack pack's `Discover` section if it has one
   (`${CLAUDE_PLUGIN_ROOT}/stacks/<stack>.md`).

## Draft-first flow (budget: 1 reply, 2 if the user edits)

Do not interview from a blank page. One message carries everything the user reacts
to; the protocol is `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`.

1. **Inputs**: the intake description (kickoff collected it), the repository in
   brownfield mode, and the domain brief and dossier
   (`${CLAUDE_PLUGIN_ROOT}/references/domain-research.md`). If there is no
   intake or brief, ask for the description and start the research first.
2. **Draft** every section yourself: problem, users, jobs, first-release scope,
   non-goals, success metrics (what to measure and how, never numbers),
   riskiest assumption, glossary. Use the domain brief to propose the non-goals and
   pitfalls the user may not have thought of. Tag each item that did not come from
   the user with its origin (`(inferred: ...)`, `(researched: ...)`, `(default)`). Add a short Market context (at most 8 lines) from
   the dossier instead of copying research into the document.
3. **Review and write, in one message** (decisions first): at most three questions for
   facts only the user knows (who the primary user is when the intake did not say, who
   owns the data, the market), each with a recommendation where one exists and "Not
   sure yet"; then the draft as a compact table; then `Will write:` with
   `docs/context/PRODUCT.md (about N lines, status: draft)` and the dossier files under
   `docs/research/` if they are not on disk yet; then one picker: Write it
   (Recommended) / Edit some / Start over / Stop here. Tell the user they can answer and
   reply "write" in one go.
4. If the user chose Edit some, apply the edits, show only the changed rows and ask
   "Write it?" once. Unanswered questions go to Open Questions; never ask twice.

Vague wording ("fast", "scalable"): do not press. Keep the user's words as an Open
Question. The probing bank in [references/question-bank.md](references/question-bank.md)
is for items you cannot propose.

## Write

After the "write" reply (the confirmation was step 3, do not ask again):

1. Fill the template from the accepted draft and the answers only. Sections with no
   answers keep their heading and a single line `Not decided yet. See Open
   Questions.` Accepted items lose their origin tag; Market context lines end with
   `(see docs/research/NNN)`.
2. Create `docs/context/PRODUCT.md` with `status: draft`. `confirmed` is allowed only
   when no Open Question remains and the user said the document is final (see
   `doc-conventions.md`). Set `last-reviewed` to the output of `date -u +%F`. Leave
   `covers` empty; PRODUCT.md describes intent, not code. Create the dossier files
   (`status: draft`) in the same step.
3. The receipt hook reports each file written.
4. If called from `kickoff`, return so it can update the state file and start the
   next phase. Otherwise report the path and the Open Question count.

## Done when

- The file exists with every template section present.
- Every non-goal and metric was accepted by the user.
- Every gap is an Open Question, none is filled with a guess.
- The file is within its 80-line budget; if not, trim glossary and risks before
  trimming scope.

## Additional resources

- Question bank: [references/question-bank.md](references/question-bank.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
