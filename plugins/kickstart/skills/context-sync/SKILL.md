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

- Begin every message you write under this skill with the tag `kickstart ▸ context-sync` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to check the docs against the code for drift? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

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
- Read the front matter of every file in `docs/context/`, `docs/specs/`.

## Step 3: Map changes to documents

1. For each changed path, match it against each document's `covers` globs. A
   matching document is a **candidate**. If a `covers-planned` glob now matches
   an existing file, propose moving that glob to `covers` as a finding.
2. Apply signal checks that globs miss, listed in
   [references/drift-signals.md](references/drift-signals.md): new or removed
   dependencies, topics or queues, endpoints, environment variables,
   migrations, containers, modules, and changed build or test commands. Use
   the stack pack's `Drift signals` section too.
3. Compare spec statuses, companion contracts (`docs/specs/*.contract.md`) and
   acceptance criteria with the code: a spec marked `approved` whose feature is
   now implemented is a candidate to become `implemented`; a changed endpoint,
   table, constraint or migration that disagrees with a `.contract.md` file is a
   finding; a criterion with no matching test or behaviour is flagged, not
   changed.
4. Check `CLAUDE.md` commands against current manifests and CI files.
5. Language check: a document that is not in English is a finding. Propose one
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
   state file, after confirmation.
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
