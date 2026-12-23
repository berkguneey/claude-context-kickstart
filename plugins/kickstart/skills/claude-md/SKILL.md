---
name: claude-md
description: Generate, lint or audit a lean CLAUDE.md of at most 100 lines. Use when the user asks to create, shorten or fix CLAUDE.md, says Claude ignores or forgets instructions. Proposes a diff for an existing file and never overwrites it.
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

Model hint (suggest only, never switch): `${CLAUDE_PLUGIN_ROOT}/references/model-guidance.md`

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ claude-md` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to audit or update the CLAUDE.md? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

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
   scripts, `Makefile`, Maven or Gradle wrappers, CI files. If an `AGENTS.md`
   exists, Claude Code has been reading it, and a new `CLAUDE.md` would stop that
   by default: import it with an `@AGENTS.md` line, do not repeat its content,
   and say so in the review.
2. **Draft first** (budget: 1 reply, 2 if the user edits; protocol `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`): build the
   whole file from the manifests, CI files, the context documents and the stack
   pack's conventions. Fill the template and run the lint rules on the draft yourself;
   fix any failure before showing it. A command is written as verified only when the
   user says it works or you ran it with permission; otherwise append `(unverified)`.
3. **Review and write, in one message**: the exact text of
   `CLAUDE.md` with the verification status of every command, and the lint report; one picker:
   Write it (Recommended) / Edit some / Stop here. Ask no question for what the
   manifests, the stack pack or the documents already settle: a wrapper or a global
   tool is a `(default)`, a linter in a repository with no code is "not decided yet",
   and "any rule to add" is not asked (the user can use Edit some). Ask at most one
   question, and only when the files contradict each other or a command cannot be
   inferred.
4. On "write", create `CLAUDE.md`.

## Mode: audit (CLAUDE.md exists)

1. Read the file and run the lint rules. Report pass, warn or fail per rule with
   line numbers.
2. Classify each section as keep, move to a context doc, move to a path-scoped
   rule, or delete (stale, obvious, duplicated from README).
3. Keep a ledger: every existing instruction gets keep, rewrite, move or delete,
   with a reason. A line a human wrote is deleted only when it is stale, already
   enforced by a tool, contradictory, or the user approves that line by name.
   "Claude could work it out" is not a reason.
4. Produce a proposed leaner version as a unified diff. Do not write it. Ask for
   confirmation; on approval apply the diff with `Edit`, never a full-file
   rewrite, so the user can review each hunk.
5. Anything you propose to delete is shown with its text, so removal is
   visible. Update the `<!-- Verified YYYY-MM-DD against <sha>. -->` line.

## Mode: record (an agent got something wrong)

When the user reports a mistake ("record this", "you keep doing X"), capture the
task, the mistake and the correction. Propose one line under `Don't` or
`Conventions` that names what to do instead, show the diff, write on approval.
If a linter, hook or CI check can prevent it, propose the check and keep the line
only until the check is live. One-off slips are not recorded.

## Mode: lint

Run the rules, print the report, change nothing. Offer audit mode if there are
failures.

## Done when

- `CLAUDE.md` is at most 100 lines and contains no `fail` from the lint rules.
- Total of `CLAUDE.md` plus imported files is within the budget in the lint
  rules, or the user accepted the overage.
- Every command is verified or marked `(unverified)`.
- Nothing in the file is machine-specific (home directories, personal paths).
- A `Verified` line records the date and commit the commands were checked against.

## Additional resources

- Lint rules and examples: [references/lint-rules.md](references/lint-rules.md)
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
