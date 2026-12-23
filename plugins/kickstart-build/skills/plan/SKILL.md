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

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ plan` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to break the spec into a plan of slices? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## Before you ask anything

1. Resolve the spec (with no spec, offer `/kickstart:spec`; without the core plugin,
   ask for the feature description and criteria): use the argument; otherwise list `docs/specs/*.md` that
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
   did not come from the user with their origin. Take test commands and integration
   test needs from `CLAUDE.md` and the constraints.
2. **Review and write, in the same message**: the exact text of
   `docs/specs/NNN-slug.plan.md` under its path; at most two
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
3. Offer the next step: `/kickstart-build:implement docs/specs/NNN-slug.plan.md` to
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
