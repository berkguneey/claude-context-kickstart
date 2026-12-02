---
name: architecture
description: Interview the developer about system context, services, bounded contexts, data stores and event flows, then write docs/context/ARCHITECTURE.md and initial ADRs. Use when the user asks to design or document architecture, service boundaries or event flows. Reverse-engineers existing code and asks the user to confirm.
argument-hint: "[greenfield|brownfield] [stack]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(git ls-files *)"
  - "Bash(ls *)"
  - "Bash(date *)"
---

# architecture

Produces `docs/context/ARCHITECTURE.md` and the first ADRs. Template:
`${CLAUDE_PLUGIN_ROOT}/templates/ARCHITECTURE.md`.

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

- Begin every message you write under this skill with the tag `kickstart ▸ architecture` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to run an architecture interview that writes ARCHITECTURE.md and ADRs? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Before you ask anything

1. Read `docs/context/PRODUCT.md` and `docs/context/CONSTRAINTS.md`. Every
   architectural question must trace back to a job or a constraint in them. If
   either is missing, say so and ask whether to run that phase first.
2. Load the stack pack `${CLAUDE_PLUGIN_ROOT}/stacks/<stack>.md` (fallback
   `base`): its `Questions`, `ADR seeds` and `Architecture sections` drive the
   later steps. Also consult the applicable engineering references:
   `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md` (relational SQL stores),
   `${CLAUDE_PLUGIN_ROOT}/references/security-checklist.md` (authZ, input/API
   security),
   `${CLAUDE_PLUGIN_ROOT}/references/concurrency-and-resilience.md` (shared
   state, locks, pools, outbound I/O), and
   `${CLAUDE_PLUGIN_ROOT}/references/performance-basics.md` (latency, caching,
   query bounds).
3. If `docs/context/ARCHITECTURE.md` exists, read it and offer patch mode.
4. Brownfield: run the reverse-engineering pass in
   [references/reverse-engineering.md](references/reverse-engineering.md)
   first and keep its notes.

## Draft-first flow (budget: 1 reply, 2 if the user edits)

C4-lite means three levels only: context, containers, and the interesting
internals. Details and diagram conventions:
[references/c4-lite.md](references/c4-lite.md). Protocol: `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`.

1. **Propose the whole architecture yourself** from PRODUCT, CONSTRAINTS, the
   domain brief, the repository (brownfield) and the stack pack's defaults: system
   context, containers, bounded contexts, data stores and their owners,
   integrations, two or three key flows, cross-cutting concerns. Diagrams show only
   proposed elements; tag each item that did not come from the user with its origin
   (`(inferred: ...)`, `(researched: ...)`, `(default)`). Do not propose microservices because it is fashionable; justify every
   split from a constraint, or propose one deployable. Also list the alternatives
   other products use for the same problem (for example how they order or combine
   competing rules) with their trade-offs, and the extensions the research
   suggests, as proposals that point at the dossier.
2. **Review and write, in one message**: start with
   (a) at most three decisions with the highest cost of reversal that the inputs do
   not already settle, taken from the stack pack's Questions, as questions with a
   recommendation each, **before the proposal** so they are not buried (every other
   pack question stays in the proposal as a `(default)` the user accepts or drops);
   then the proposal; then (b) the **ADR candidates as one table**
   (number, title, decision, main alternative), recommending the hard-to-reverse
   ones; (c) `Will write:` with `docs/context/ARCHITECTURE.md (about N lines, status:
   draft, covers/covers-planned globs as listed)`, each ADR file and
   `docs/adr/README.md`; (d) one picker: Write all (Recommended) / Edit some / Write
   the architecture only / Start over. The globs are shown in (c), so the reply
   confirms them; do not ask about them separately.
3. Edit loop as in the protocol.

## Decisions become ADRs

While proposing, note every significant, hard-to-reverse decision (store type, sync
versus async, service split, delivery guarantee, schema format); they are the ADR
candidates in step 2. On "write all", invoke `kickstart:adr` **once in batch mode**
with the list, carrying over the options and reasons already discussed. There is no
per-ADR confirmation. Brownfield decisions are recorded retroactively.

## Write

After the "write" reply, without asking again:

1. Fill the template from the accepted proposal and the answers only. Diagrams use
   Mermaid `flowchart` or `sequenceDiagram` with only accepted elements. Unknown
   parts are omitted from the diagram and listed under Open Questions, never drawn as
   guesses. Accepted items lose their origin tag; alternatives and extensions end
   with `(see docs/research/NNN)`.
2. Create `docs/context/ARCHITECTURE.md` with `status: draft`; `covers` for globs
   that already match files, `covers-planned` for the rest.
3. Create the ADRs through `kickstart:adr` (batch mode) and update the decisions
   table to match.
4. Return to `kickoff` or report paths and Open
   Question count.

## Done when

- Every container appears in exactly one place and every bounded context is
  hosted by a container.
- Each store has an owning context.
- Every diagram element was confirmed by the user.
- `covers` globs match at least one existing file each (brownfield) or are
  listed under `covers-planned` (greenfield; see `references/doc-conventions.md`).
- The file is within its 150-line budget; detail beyond that moves to ADRs or
  specs.

## Additional resources

- C4-lite conventions: [references/c4-lite.md](references/c4-lite.md)
- Reverse-engineering pass: [references/reverse-engineering.md](references/reverse-engineering.md)
- Stack packs: `${CLAUDE_PLUGIN_ROOT}/stacks/`
- Engineering references: `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`, `${CLAUDE_PLUGIN_ROOT}/references/concurrency-and-resilience.md`, `${CLAUDE_PLUGIN_ROOT}/references/performance-basics.md`
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
