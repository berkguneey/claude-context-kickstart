---
name: constraints
description: Interview the developer about NFRs, team, deployment, compliance, budget and deadlines and write docs/context/CONSTRAINTS.md. Use when the user mentions constraints, SLOs, compliance, limits or timelines, or kickoff reaches this phase. Numbers come only from the user.
argument-hint: "[greenfield|brownfield] [stack]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
---

# constraints

Produces `docs/context/CONSTRAINTS.md`: the boundaries every later decision
must respect. Template: `${CLAUDE_PLUGIN_ROOT}/templates/CONSTRAINTS.md`.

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

- Begin every message you write under this skill with the tag `kickstart ▸ constraints` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to run a short interview to capture constraints and NFRs? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Before you ask anything

1. Read `docs/context/PRODUCT.md` if present, so questions fit the product.
   Do not re-ask what it already settles.
2. If `docs/context/CONSTRAINTS.md` exists, read it and offer patch mode.
3. Load the stack pack (`${CLAUDE_PLUGIN_ROOT}/stacks/<stack>.md`) and read its
   `Constraints add-ons` section. Those questions are asked after the generic
   ones.
4. Brownfield: pre-fill from CI files, Dockerfiles, IaC and manifests, marked
   `(inferred: <path>)`. Deadlines, budget and compliance are never inferable;
   always ask.

## Draft-first flow (budget: 1 reply, 2 if the user edits; 2 questions at most)

Protocol: `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`.

1. **Draft** from the product brief, the repository (CI files, Dockerfiles, IaC),
   the domain brief and the stack pack's constraint add-ons: the constraints that
   usually apply to this kind of system, as proposals tagged with their origin
   (`(inferred: ...)`, `(researched: ...)`, `(default)`). Never pull rules from
   user-global files (such as `~/.claude/CLAUDE.md`) into project constraints. Compliance and regulation items are topics to check, not legal
   advice; put them in a short section that points at the dossier.
2. **Review and write, in one message** (decisions first): at most two questions, only
   for what nobody else can know and no default can cover: the deployment target when
   the user did not state one, and the one hard constraint the research flagged
   (data class, jurisdiction, audit duty). Team size, on-call and deadline are not asked:
   take them from the user's words, otherwise they are one merged Open Question. Then
   the draft table; `Will write: docs/context/CONSTRAINTS.md (about N lines, status:
   draft)`; and one picker: Write it (Recommended) / Edit some / Start over / Stop
   here. When nothing is worth a question, ask none.
3. Edit loop as in the protocol.

The probing bank in [references/question-bank.md](references/question-bank.md)
is for items you cannot propose.

### How to record a non-functional requirement

Only when the user supplied all three parts:

| Part | Example |
| :- | :- |
| Metric | p99 latency of `POST /orders` |
| Target | under 300 ms |
| Measurement | APM dashboard, rolling 5 minutes |

If any part is missing, write the requirement as an Open Question with the
user's words. Do not complete the sentence for them. Never copy "typical" SLOs
from other systems into the document.

## Write

After the "write" reply, without asking again:

1. Fill the template from the accepted draft and the answers only. Empty sections
   keep their heading and the line `Not decided yet. See Open Questions.` Accepted
   items lose their origin tag; regulatory topics end with `(see docs/research/NNN)`.
2. Create `docs/context/CONSTRAINTS.md` with `status: draft` (`confirmed` only when
   no Open Question remains and the user said it is final), `last-reviewed` from
   `date -u +%F`, and `covers` listing the files that implement deployment limits
   (CI files, Dockerfiles, IaC directories) when they exist, otherwise
   `covers-planned`.
3. Return to `kickoff` or report path and Open Question count.

## Done when

- Every NFR is either complete (metric, target, measurement) or an Open
  Question.
- Hard constraints ("must", "must not") are separate from preferences.
- The file is within its 80-line budget.

## Additional resources

- Question bank: [references/question-bank.md](references/question-bank.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
