---
name: claude-md
description: Generate, lint or audit a lean CLAUDE.md of at most 100 lines. Use when the user asks to create, shorten or fix CLAUDE.md, says Claude ignores or forgets instructions, or kickoff reaches its last phase. Proposes a diff for an existing file and never overwrites it.
argument-hint: "[generate|lint|audit]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(git ls-files *)"
  - "Bash(ls *)"
  - "Bash(date *)"
---

# claude-md

Produces or checks the root `CLAUDE.md`. Template:
`${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.template.md`. Lint rules:
[references/lint-rules.md](references/lint-rules.md).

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

- Begin every message you write under this skill with the tag `kickstart ▸ claude-md` as inline code (in backticks) on line 1 with no text before it, then the progress in bold when the total is known, for example **4/4 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to audit or generate a lean CLAUDE.md? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Why this file is small

`CLAUDE.md` is loaded into every session. Every line costs context on every
turn, and long files get followed less reliably. Claude Code's own guidance
targets under 200 lines per file; this plugin holds `CLAUDE.md` to 100.

`@path` imports organise content but do not reduce cost: an imported file loads
at launch together with the file that imports it. So progressive disclosure
here means two tiers:

| Tier | Mechanism | Loaded | Use for |
| :- | :- | :- | :- |
| Always | `@docs/context/FILE.md` import | every session | short, always-relevant docs |
| On demand | plain path in backticks, for example `docs/context/ARCHITECTURE.md` | when Claude reads it | architecture, ADRs, specs, plans |

Default: import `PRODUCT.md` and `CONSTRAINTS.md` (80-line budgets each); list
everything else as on-demand paths with one line saying when to read it. Ask
before importing anything longer.

## Mode: generate (no CLAUDE.md yet; 0 or 1 question)

1. Read the context docs and manifests. Collect commands from `package.json`
   scripts, `Makefile`, Maven or Gradle wrappers, CI files.
2. **Draft first** (budget: 1 reply, 2 if the user edits; protocol `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`): build the
   whole file from the manifests, CI files, the context documents and the stack
   pack's conventions. Fill the template and run the lint rules on the draft yourself;
   fix any failure before showing it. A command is written as verified only when the
   user says it works or you ran it with permission; otherwise append `(unverified)`.
3. **Review and write, in one message**: the draft with the verification status of
   every command and the lint report; `Will write: CLAUDE.md (N lines)`; one picker:
   Write it (Recommended) / Edit some / Stop here. Ask no question for what the
   manifests, the stack pack or the documents already settle: a wrapper or a global
   tool is a `(default)`, a linter in a repository with no code is "not decided yet",
   and "any rule to add" is not asked (the user can use Edit some). Ask at most one
   question, and only when the files contradict each other or a command cannot be
   inferred.
4. On "write", create `CLAUDE.md` and return to `kickoff`.

## Mode: audit (CLAUDE.md exists)

1. Read the file and run the lint rules. Report pass, warn or fail per rule with
   line numbers.
2. Classify each section as keep, move to a context doc, move to a path-scoped
   rule, or delete (stale, obvious, duplicated from README).
3. Produce a proposed leaner version as a unified diff. Do not write it. Ask for
   confirmation; on approval apply the diff with `Edit`, never a full-file
   rewrite, so the user can review each hunk.
4. Anything you propose to delete is shown with its text, so removal is
   visible.

## Mode: lint

Run the rules, print the report, change nothing. Offer audit mode if there are
failures.

## Done when

- `CLAUDE.md` is at most 100 lines and contains no `fail` from the lint rules.
- Total of `CLAUDE.md` plus imported files is within the budget in the lint
  rules, or the user accepted the overage.
- Every command is verified or marked `(unverified)`.
- Nothing in the file is machine-specific (home directories, personal paths).
- State file updated by `kickoff` when called from it.

## Additional resources

- Lint rules and examples: [references/lint-rules.md](references/lint-rules.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
