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

1. Read `docs/context/.kickstart.json`; `sync.commit` is the baseline.
2. If the argument is `since <commit>`, use that instead.
3. If there is no baseline (no state file, or no commits), ask for one:
   recommend the commit that last touched `docs/context/` found with
   `git log -1 --format=%h -- docs/context`. If the repo has no commits, switch
   to a snapshot review: read the docs and the code and report contradictions
   without diffing.
4. Run `git status --short`. Uncommitted changes are included; say so.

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

## Step 4: Report

Print a table before changing anything:

| # | Doc | Section | Drift | Evidence | Confidence |
| :- | :- | :- | :- | :- | :- |
| 1 | ARCHITECTURE.md | Containers | missing: new `billing-worker` module | `billing-worker/pom.xml` (commit 3f2a9c1) | high |

Drift types: `stale` (says something no longer true), `missing` (code has
something the doc lacks), `contradiction` (doc and code disagree), `decision`
(the change reverses an ADR). Confidence is high only with direct evidence
(a file or diff); otherwise medium or low, and the item is phrased as a
question.

Recompute `open_questions` for the state file as described in
[references/state-file.md](../../references/state-file.md) and report the count.

If nothing drifted, say exactly that, state what was checked, and still offer
to move the baseline.

## Step 5: Resolve one finding at a time

For each finding, in table order, show the proposed patch as a small diff and
ask: apply / edit / skip / record as open question. Apply with `Edit` only on
"apply". Rules:

- Never edit an ADR. For a `decision` finding, propose a new superseding ADR and
  hand off to `kickstart:adr` in `supersede` mode.
- Never change `status: confirmed` to anything else silently; a patch to a
  confirmed document keeps it confirmed only if the user approved the patch.
- Do not touch `PRODUCT.md` content from code evidence; ask the user instead,
  because intent cannot be read from code.
- Anything you cannot verify becomes an Open Question in the affected doc.

## Step 6: Close out

After the last finding:

1. Update `last-reviewed` (from `date -u +%F`) only on documents the user
   reviewed in this run, including ones with no drift when the user confirmed
   they are still right.
2. Update `sync.commit` to `git rev-parse --short HEAD` and `sync.date` in the
   state file, after confirmation, and the `Verified` line in `CLAUDE.md` when its
   commands and paths were checked.
3. Print: findings applied, skipped, converted to questions, new ADRs, and the
   documents that were not reviewed. Do not commit.

## Done when

- Every finding was applied, skipped or recorded, each by user choice.
- No ADR file changed.
- The baseline moved only after the user agreed.

## Additional resources

- Drift signals: [references/drift-signals.md](references/drift-signals.md)
- State file: `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
