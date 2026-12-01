---
name: plan
description: Turn an approved feature spec into vertical-slice tasks with test strategy and risks in docs/specs/NNN-slug.plan.md. Use when a spec exists and the user asks how to build it, to break it down, slice or sequence the work, or make a task list.
argument-hint: "[path to spec, e.g. docs/specs/001-place-order.md]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
---

# plan

Produces `docs/specs/NNN-slug.plan.md` next to its spec. Template:
`${CLAUDE_PLUGIN_ROOT}/templates/PLAN.md`.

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

## Presence (binding)

- Begin every message you write under this skill with the tag `kickstart ▸ plan` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to break the spec into a plan of slices? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Before you ask anything

1. Resolve the spec: use the argument; otherwise list `docs/specs/*.md` that
   are not plans or contracts and ask which one. Read it fully, plus its
   companion contract (`docs/specs/NNN-slug.contract.md`) when present,
   ARCHITECTURE.md, CONSTRAINTS.md and the ADRs the spec links to.
2. If `NNN-slug.plan.md` exists, read it and offer patch mode.
3. Check the spec and companion contract for Open Questions marked `blocking`. If any exist, list them
   and ask: resolve now (hand back to `kickstart:spec`), plan around them with
   explicit assumptions recorded as risks, or stop. Recommend resolving.
4. If the spec status is `draft`, say so and ask whether to proceed anyway.

## Planning method

Vertical slices, not layers. A slice is the thinnest change that delivers one
observable behaviour from the outside in (entry point, logic, persistence,
published output) and can be demonstrated and released on its own.
Details and examples: [references/slicing.md](references/slicing.md).

Draft first (budget: 1 reply, 2 if the user edits; protocol `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`):

1. **Propose in one message**: slices derived from the acceptance criteria (and
   aligned with the endpoints, constraints and migrations in
   `docs/specs/NNN-slug.contract.md` when present; the
   first is a walking skeleton that proves the riskiest integration end to end),
   3 to 7 tasks per slice, the test strategy per slice (level and the harness the
   project already uses; if unknown, an Open Question), risks with mitigations,
   rollout and compatibility, and the decisions the plan assumes. Tag proposals that
   did not come from the user with their origin. Use the stack pack's `Verify`
   section for integration test needs.
2. **Review and write, in the same message**: `Will write:
   docs/specs/NNN-slug.plan.md (about N lines, status: draft)`; at most two
   questions (for example existing test tooling or rollout constraints), each with a
   recommendation where one exists; one picker: Write it (Recommended) / Edit some /
   Start over / Stop here. Offer to record each hard-to-reverse assumption as an ADR
   through `kickstart:adr`.

## Write

After the "write" reply, without asking again:

1. Fill the template. Every slice lists the `AC-n` it satisfies; every `AC-n`
   appears in at least one slice. If one is uncovered, say so and ask once.
2. Create `docs/specs/NNN-slug.plan.md`. Set front matter `spec:` to the spec path,
   `status: draft`, `date` from `date -u +%F`.
3. Offer the next step: `/kickstart:implement docs/specs/NNN-slug.plan.md` to
   build slice by slice test-first against the spec, contract and ADRs, and
   `/kickstart:context-sync` once implementation is done.

## Done when

- Every acceptance criterion maps to a slice and a test level.
- Slice 1 is demonstrable on its own.
- Risks name a mitigation or an explicit "accepted".
- No task is a layer ("create DTOs") with no observable outcome.

## Additional resources

- Slicing guide: [references/slicing.md](references/slicing.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
