---
name: kickoff
description: One-pass project kickoff when the user describes a new project to build ("I want to build...", "where do we start") or asks to onboard Claude to a repo. Drafts PRODUCT, CONSTRAINTS and a lean CLAUDE.md, shows the exact text, writes after one approval. Not for bug fixes or small edits.
argument-hint: "[greenfield|brownfield|resume|architecture]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(git ls-files *)"
  - "Bash(git log *)"
  - "Bash(git rev-parse *)"
  - "Bash(git status *)"
  - "Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py *)"
  - "Bash(ls *)"
  - "Bash(date *)"
---

# kickoff

One message, one approval, a few short files. You draft, the developer corrects,
and you write exactly what they saw.

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ kickoff` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to draft short project context docs? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## What it writes

| File | When |
| :- | :- |
| `CLAUDE.md` | always (patch if it exists) |
| `docs/context/PRODUCT.md` | always |
| `docs/context/CONSTRAINTS.md` | always |
| `docs/adr/NNNN-*.md` | only for a hard-to-reverse decision the user stated, at most three |
| `docs/context/ARCHITECTURE.md` | only when asked, or with the `architecture` argument |

Before drafting, read [references/documents.md](references/documents.md): what goes
into each file, the state file, and the shape of the message.

## Step 1: Look, without changing anything

List and read with Glob and Read, also for plugin files. Run each git command on
its own: a chain with `ls`, `cat` or `head` stops at a permission prompt.

1. If `docs/context/.kickstart.json` exists, say what is already written and offer
   only what is missing, or `/kickstart:context-sync`. Invalid JSON: show the
   problem and ask before rebuilding it.
2. Mode: **brownfield** when `git ls-files` (or `ls`) shows source files or docs,
   otherwise **greenfield**. State it in one line with the evidence. Do not ask.
3. Stack pack: match the files or the user's words against the `## Detect` section
   of the packs in `${CLAUDE_PLUGIN_ROOT}/stacks/`. Name the pick in one line. Read
   only that pack. No match: `base`. Never infer the stack from the user's other
   projects or from user-global files.

## Step 2: Intake

Greenfield only, and only when the first message does not already say it: ask one
plain question. "What are you building, who is it for, and what is already decided
about the stack?" Everything else is drafted, not asked.

No web research unless the user asks for it. When they do, follow
`${CLAUDE_PLUGIN_ROOT}/references/domain-research.md`; only generic terms leave the
machine.

## Step 3: Brownfield

Read the code first, say what you assume, and ask only for corrections.

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py --fingerprints` as one
   command, then follow [references/brownfield-survey.md](references/brownfield-survey.md)
   for the read budget and for reusing a saved survey. If it fails, use the
   checklist there.
2. Look for what a newcomer would get wrong: conventions that differ from the
   tool's defaults, unusual choices, commands that fail in their obvious form,
   protected or generated paths. These are what `CLAUDE.md` is for.
3. State at most eight assumptions, each with its evidence and what goes wrong if
   it is false, for example
   `Migrations are append-only (inferred: db/migration/). If wrong: an edited file fails on deploy.`
4. Do not document the whole codebase. No directory tree, stack list or overview
   goes into an always-loaded file: Claude reads those more accurately from the
   code. Detail about an area is written when work starts there (`spec`).
5. Never ask what a scan can answer. Ask what it cannot: why a constraint exists,
   what is off limits, what agents keep getting wrong here.

## Step 4: One message

Send, in this order:

1. Mode and stack, one line each.
2. At most three questions, only those whose answer changes a file, each with your
   recommendation and "Not sure yet".
3. The **exact text** of every file to be written, each in its own fenced block
   under its path, also a file that hangs on an answer (an ADR you propose), with the
   answer that drops it. For an existing file, the diff instead. No summary table and no
   "about N lines": what they read is what gets written.
4. One line naming the assumed lines: they stay marked `(assumed)` unless the user
   confirms them.
5. One picker: Write it (Recommended) / Edit some / Stop here. A reply such as
   `write, 1A 2 unknown` answers and approves at once.

## Step 5: Write

Only after "write". Apply the answers, create the documents, then the state file,
then `CLAUDE.md` last (its receipt needs the state file), and say which lines the
answers changed. Add nothing the message did not show: a follow-up an answer raises
goes in your closing lines. An unanswered question becomes an Open Question; never
ask twice.
Get the date from `date -u +%F`. Set the state file as described in
`references/documents.md`, including `sync.commit` when the repo has a commit.

Then close in a few lines:

- Files written, and the open question count.
- Next: `/kickstart:spec` for the first feature. To plan and build it, or for a
  free-tier MVP, the `kickstart-build` add-on
  (`/plugin install kickstart-build@context-kickstart`).
- At the end of every feature: `/kickstart:context-sync`.
- Nothing was committed.
