---
name: context-sync
description: Detect drift between code and the project context docs and propose patches. Use after finishing or merging a feature in a project with docs/context/, or when the user asks whether the docs are still accurate or up to date. Never edits ADRs, only supersedes them.
argument-hint: "[since <commit>]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(git diff *)"
  - "Bash(git log *)"
  - "Bash(git rev-parse *)"
  - "Bash(git ls-files *)"
  - "Bash(git status *)"
  - "Bash(date *)"
---

# context-sync

Keeps `docs/context/*`, `CLAUDE.md` and spec statuses honest after code
changes. It proposes; the developer decides.

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ context-sync` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to check the docs against the code for drift? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## Step 1: Choose the baseline

List, search and read with the Glob, Grep and Read tools, also for plugin files; the
shell is only for `git` and `date`, one command at a time. A shell `grep`, `sed`,
`cat` or a chain stops at a permission prompt.

1. `since <commit>` as argument, else `sync.commit` in `docs/context/.kickstart.json`.
2. With neither, take the commit that last touched the context documents
   (`git log -1 --format=%h -- docs/context CLAUDE.md AGENTS.md`) and go on. The
   report names it and how to pick another. Do not stop to ask.
3. With no commits, compare the documents with the code as it is.
4. `git status --short`. Uncommitted changes are included; say so.

A repository with only `CLAUDE.md` or `AGENTS.md`, from `/init` or another tool, is
a normal case: check those files and do not create a state file.

## Step 2: Collect changes

- `git diff --name-status <baseline>..HEAD` plus uncommitted changes.
- `git log --oneline <baseline>..HEAD` for intent.
- `git log --diff-filter=DR --name-only --format= <baseline>..HEAD` for deleted and
  renamed files: every doc line that names one is a finding.
- Read the front matter of every file in `docs/context/`, `docs/specs/`.

## Step 3: Map changes to documents

1. For each changed path, match it against each document's `covers` globs. A
   matching document is a **candidate**. If a `covers-planned` glob now matches
   an existing file, propose moving that glob to `covers` as a finding.
2. Apply signal checks that globs miss, listed in
   [references/drift-signals.md](references/drift-signals.md): new or removed
   dependencies, topics or queues, endpoints, environment variables,
   migrations, containers, modules, and changed build or test commands. Read
   the `Drift signals` section of `${CLAUDE_PLUGIN_ROOT}/stacks/<stack from the state file>.md` too.
3. Compare spec statuses, companion contracts (`docs/specs/*.contract.md`) and
   acceptance criteria with the code: a spec marked `approved` whose feature is
   now implemented is a candidate to become `implemented`; a changed endpoint,
   table, constraint or migration that disagrees with a `.contract.md` file is a
   finding; a criterion with no matching test or behaviour is flagged, not
   changed.
4. Check `CLAUDE.md` commands against current manifests and CI files.
5. Unbuilt intent: for an `approved` spec with a plan, list the criteria the code
   does not meet and offer to append them to the plan as unticked tasks. Append
   only; never rewrite earlier tasks.
6. Language check: a document that is not in English is a finding. Propose one
   translation patch per document (see `doc-conventions.md`, Language); the user
   decides, and nothing is translated silently.

## Step 4: One message

Send everything in one message, in this order, and change nothing yet.

1. The baseline and what was compared, in one or two lines.
2. The table:

| # | Doc | Section | Drift | Evidence | Confidence |
| :- | :- | :- | :- | :- | :- |
| 1 | ARCHITECTURE.md | Containers | missing: new `billing-worker` module | `billing-worker/pom.xml` (commit 3f2a9c1) | high |

3. Under each number, the patch as a `diff` block, exactly as it will be written.
4. What applying also does: the baseline moves to HEAD (with uncommitted changes it
   stays, and they will show again after the commit).
5. How to answer in one reply: `apply all`, or `apply 1,3; skip 2; question 4`.

Drift types: `stale` (says something no longer true), `missing` (code has
something the doc lacks), `contradiction` (doc and code disagree), `decision`
(the change reverses an ADR or a stated rule). Confidence is high only with direct
evidence (a file or diff); otherwise medium or low, phrased as a question.

Two kinds are not part of `apply all`, and the message says so:

- `decision`: never edit an ADR. Offer `a` keep the rule (the code needs the change)
  or `b` supersede it through `kickstart:adr` in `supersede` mode.
- `PRODUCT.md`: intent cannot be read from code. Show the diff as a proposal that
  needs its number.

If nothing drifted, say exactly that, state what was checked, and offer to move the
baseline.

## Step 5: Apply and close, in the same turn

1. Apply the chosen diffs with `Edit`, exactly as shown. `question` records an Open
   Question in that document. Anything you could not verify is offered as a question.
2. A confirmed document stays `confirmed` only when the user approved its patch.
3. Set `last-reviewed` (`date -u +%F`) on the documents the user reviewed.
4. With a state file: set `sync.commit` to `git rev-parse --short HEAD`, `sync.date`,
   and `open_questions` as in `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`.
   Update the `Verified` line in `CLAUDE.md` when its commands and paths were checked.
5. Report applied, skipped, questions, new ADRs, what was left unanswered and what was
   not reviewed. Do not commit.

## Done when

- Every finding was applied, skipped, recorded or reported as unanswered.
- No ADR file changed.
- The baseline moved only after the user agreed.

## Additional resources

- Drift signals: [references/drift-signals.md](references/drift-signals.md)
- State file: `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
