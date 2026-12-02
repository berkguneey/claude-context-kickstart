---
name: spec
description: Interview the developer about one feature and write a spec with Given/When/Then acceptance criteria to docs/specs/NNN-slug.md. Use when the user wants a feature defined before building ("write a spec", "acceptance criteria", "user story", "let us add feature X") in a project with docs/context/.
argument-hint: "[feature title]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
---

# spec

Produces `docs/specs/NNN-slug.md` (and `docs/specs/NNN-slug.contract.md` when
the feature adds or changes HTTP endpoints or relational tables). Templates:
`${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` and
`${CLAUDE_PLUGIN_ROOT}/templates/CONTRACT.md`.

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

- Begin every message you write under this skill with the tag `kickstart ▸ spec` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to run a short interview to write a feature spec? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Before you ask anything

1. Read `docs/context/PRODUCT.md`, `CONSTRAINTS.md` and `ARCHITECTURE.md` when
   they exist. Specs must fit their non-goals and constraints; if the user's
   feature contradicts one, show the conflict and ask which wins.
2. Scan `docs/specs/` for the highest `NNN-` prefix; the new number is the next
   one, three digits, starting at `001`. Derive the slug from the title
   (lowercase, hyphens, at most five words) and confirm it.
3. Read `${CLAUDE_PLUGIN_ROOT}/stacks/<stack>.md` (stack from
   `docs/context/.kickstart.json`, fallback `base`) and use its `Spec
   prompts` section as the edge-case checklist. When the feature introduces or
   modifies relational SQL tables, also read
   `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md` so the companion
   contract applies normalization, polymorphic-table, constraint and indexing
   rules, and `${CLAUDE_PLUGIN_ROOT}/references/security-checklist.md` when the
   feature exposes endpoints or handles auth/untrusted input.
4. Check for overlapping specs by title and keywords. If one overlaps, ask
   whether this is a new spec or a patch to the existing one.

## Draft-first flow (budget: 1 reply, 2 if the user edits)

1. **Goal**: draft it from the user's request; do not ask them to fill the
   template.
2. **Draft everything in one message**: scope (in and out), all acceptance
   criteria as Given/When/Then, edge cases and failures, contract changes,
   non-functional impact and dependencies. When the feature introduces or
   modifies HTTP endpoints or relational tables, also draft the companion
   contract (`docs/specs/NNN-slug.contract.md`, template `CONTRACT.md`:
   endpoints, request/response/error shapes, tables, exact money/time types,
   constraints, indexes, concurrency control and migration notes) so
   `SPEC.md` stays within 150 lines. Use the domain brief and the stack
   pack's `Spec prompts`, plus the edge cases the dossier shows other products handle. Tag items that did not come from the user with their
   origin (`(inferred: ...)`, `(researched: ...)`, `(default)`); show criteria as a numbered list.
3. **Review and write, in one message** (`${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`): the draft; `Will write:
   docs/specs/NNN-slug.md (about N lines, status: draft)` plus `docs/specs/NNN-slug.contract.md (about M lines, status: draft)` when applicable; at most three questions
   for gaps nobody else can fill (unanswered items become Open Questions, `blocking`
   when a criterion cannot be written or tested without them); one picker: Write it
   (Recommended) / Edit some / Drop some / Stop here.
4. Edit loop as in the protocol.

Rules for criteria: one `When` each; `Then` observable from outside; concrete
values only when the user supplied them, otherwise name the variable and add an
Open Question.

## Write

After the "write" reply, without asking again:

1. Fill the template. Acceptance criteria are numbered `AC-1`, `AC-2`, ...; numbers
   never change once the spec is approved.
2. Create `docs/specs/NNN-slug.md` with `status: draft` (`approved` only when the
   user says so and no blocking question remains). Set `date` from `date -u +%F`.
   When a companion contract was confirmed, create `docs/specs/NNN-slug.contract.md`
   with `contract-for: docs/specs/NNN-slug.md` (within 200 lines) in the same step.
3. Offer the next step: `/kickstart:plan docs/specs/NNN-slug.md`.
   If the spec has Open Questions that block criteria, say which, and recommend
   resolving them first.

## Done when

- Every criterion is Given/When/Then with one `When`.
- No criterion contains an invented number or name.
- Out-of-scope is not empty (or the user said it is unknown).
- Open Questions that block planning are marked `blocking`.
- Within the 150-line budget.

## Additional resources

- Writing criteria and examples: [references/acceptance-criteria.md](references/acceptance-criteria.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
