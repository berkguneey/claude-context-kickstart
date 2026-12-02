---
name: kickoff
description: Start a guided project kickoff when the user describes a new project or idea to build ("I want to build...", "new app", "where do we start"), asks to onboard Claude to a repo or document a codebase, or says kickoff. Interviews the developer and writes product, constraints, architecture, ADRs and a lean CLAUDE.md. Detects greenfield vs brownfield and resumes from docs/context/.kickstart.json. Not for bug fixes or small edits.
when_to_use: Also use when the user asks "where were we" on a project that already has docs/context/.kickstart.json, or wants to re-run a single phase.
argument-hint: "[greenfield|brownfield|resume]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(git ls-files *)"
  - "Bash(git log *)"
  - "Bash(git rev-parse *)"
  - "Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py *)"
  - "Bash(git status *)"
  - "Bash(ls *)"
  - "Bash(date *)"
---

# kickoff

Orchestrates the interview phases. You ask, the developer decides, you write
files only after they approve a summary.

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

- Begin every message you write under this skill with the tag `kickstart ▸ kickoff` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command), first ask one gate question: do you want me to run a short kickoff interview that writes project context docs? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## Step 0: Resume or start

1. Look for `docs/context/.kickstart.json`
   (schema: `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`).
   - Found and valid: show one line per phase with its status and ask which
     phase to continue. Recommend the first phase that is not `done`.
   - Found but invalid, or missing while `docs/context/*.md` exist: follow the
     recovery rules in the state-file reference. Do not repair silently.
   - Missing: continue with Step 1.
2. If the user passed `resume` and no state exists, say so and continue with
   Step 1.

## Step 1: Detect mode

Gather evidence without modifying anything:

- Source files: `git ls-files` (fall back to `ls` when not a git repo). Count
  files with source extensions, ignoring lockfiles, docs and config.
- Manifests: `package.json`, `pom.xml`, `build.gradle(.kts)`, `go.mod`,
  `pyproject.toml`, `Cargo.toml`, `*.csproj`, `app.json`, `Dockerfile`,
  `docker-compose*.yml`.
- Existing docs: `README*`, `CLAUDE.md`, `docs/`, `docs/adr/`, `ARCHITECTURE*`.
- History: `git log --oneline -n 20` when available.

Mode is **brownfield** when the repo has meaningful source files or existing
docs, otherwise **greenfield**. Do not ask. State it with the evidence in one
line, for example "Greenfield: no source files, no docs." The user corrects it if
it is wrong. If the user passed an argument, use it.

## Step 2: Intake and domain research

1. **Intake**: unless the user's first message already says what they want to
   build, ask one plain-text question: "What are you building, who is it for, and
   what will you build it with (language, framework, database) if that is
   decided? A couple of sentences is plenty." Every later draft starts from this.
2. **Research starts by itself.** Unless the user already said not to research,
   or no web tool is available, say one line and start at once: "Researching how
   systems like this usually work. Only generic search terms go to the web, nothing
   about your project. Say 'skip research' to stop." Follow
   `${CLAUDE_PLUGIN_ROOT}/references/domain-research.md` (default depth:
   thorough). There is no gate question. If web tools are unavailable or denied,
   say so in one line and continue from background knowledge, labelled
   `(background, unsourced)`.
3. **Brief**: show it once (at most 15 bullets) with its coverage tally, and go
   straight on to the first phase in the same message. Do not ask whether to use it;
   the user can edit or drop it in their reply to the first draft ("skip research"
   discards it). The dossier files under `docs/research/` are listed in that draft's
   `Will write:` line and created with the first document. Pass the brief to every
   phase.

## Step 3: Choose the stack pack

Packs live in `${CLAUDE_PLUGIN_ROOT}/stacks/`. Read the directory; each pack's
`## Detect` section lists the signals that identify it. Do not ask.

1. **Brownfield**: match the survey evidence against each archetype pack's
   Detect section (`backend-rest-sql`, `event-driven`, `frontend-web`,
   `mobile-app`, `fullstack-mvp`).
2. **Greenfield**: match the intake answer against the packs' names and Detect
   sections. When more than one pack matches, prefer the more specific one:
   `event-driven` when Kafka, RabbitMQ, SQS or other broker signals exist;
   `backend-rest-sql` for HTTP/REST services on a relational SQL database
   without a broker; `mobile-app` for iOS/Android/Flutter/React Native;
   `fullstack-mvp` for free-tier/BaaS MVPs; `frontend-web` for web SPA/SSR
   frontends talking to a separate API.
3. **State the result visibly in one line** with what matched, for example
   "Stack pack: backend-rest-sql (you said REST API and PostgreSQL)". Print
   this line in the message that presents the research brief and first draft so
   the user always sees which pack was chosen and can correct it.
4. **Free-tier MVP signals**: the prompt or intake says MVP, startup, prototype, "free tier",
   "fast and cheap", or names Supabase, Vercel, Netlify, Cloudflare, Firebase, Neon, Convex, Upstash, Render
   or Railway. Say one line, for example "MVP signals (Supabase, Vercel): using the
   fullstack-mvp pack, and offering the fast MVP path at the end." Research reads each named
   provider's current limits and terms. The phases do not change; the user can say "full docs" to drop the offer.
5. **No archetype pack fits, or the intake was silent**: use the internal
   fallback `base` (`stacks/base.md`), and say plainly that no archetype pack
   covers the project, for example "No archetype pack fits a Go CLI tool;
   continuing with core stack-neutral questions." Record the stack in the
   user's words as `stack_notes` in the state file and carry it into the
   architecture phase as given facts. Mention once that a new archetype pack
   can be contributed (CONTRIBUTING.md).

Choose only from the project's files and the user's words in this conversation,
never from assumptions about their other projects. Store the choice in the state
file; later phases load the pack.

## Step 4: Run the phases in order

Invoke each sibling skill with the Skill tool, passing mode and stack in the
arguments. After a phase writes its files, the receipt hook has already reported each file; update the state file (phase `done`; `confirmed` is the date
the user approved the write, and the document's own `status` stays `draft` while
Open Questions remain), then start the next phase in the same message: its draft, questions and picker.

| # | Phase | Skill | Output |
| :- | :- | :- | :- |
| 1 | Discover | `kickstart:discover` | `docs/context/PRODUCT.md` |
| 2 | Constraints | `kickstart:constraints` | `docs/context/CONSTRAINTS.md` |
| 3 | Architecture | `kickstart:architecture` | `docs/context/ARCHITECTURE.md`, `docs/adr/*` |
| 4 | CLAUDE.md | `kickstart:claude-md` | `CLAUDE.md` |

Between phases, do not ask whether to continue; the next draft
follows at once, unless the user says stop. One simple command per Bash call (no
`&&`, `;` or pipes) so the allowed tools match; count lines with `wc -l <file>`. Apply
`${CLAUDE_PLUGIN_ROOT}/references/model-guidance.md` at each hand-off (suggest
only, never switch, never suggest a larger model). The user may stop
at any point; the state file makes that safe.

## Brownfield mode

Before phase 1, survey the repository read-only and present the result as hypotheses the user
corrects, not as facts. The checklist and budgets are in
[references/brownfield-survey.md](references/brownfield-survey.md).

1. **Run the inventory first**, as one Bash call:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py --fingerprints`. It lists modules, endpoints,
   messaging, stores, HTTP clients, tests and more with evidence, the same way every run, and never
   prints configuration values. Schema: `${CLAUDE_PLUGIN_ROOT}/references/inventory-schema.md`. If it
   fails or the permission is refused, say so in one line and use the manual checklist instead.
2. **Reuse what is unchanged.** If `docs/context/.survey.json` exists, compare each module's
   fingerprint with the new one: an unchanged module keeps its saved notes and is not read again;
   read only changed or new modules.
3. **Read per module, not per repository**, within the budget in the reference. With more than four
   deployable modules, dispatch read-only subagents with a bounded brief (see the reference).
4. **Present** at most 12 top-level bullets and at most 5 per module, each with its evidence and
   tagged `(inferred: <path>)`. What the survey cannot know (intent, users, deadlines, why decisions
   were made) is exactly what the interview asks about. Do not guess it.
5. **Save the survey** with the first document write, in the same step, as
   `docs/context/.survey.json` (format in `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`), and pass
   the notes to each phase so it can pre-fill answers as `(inferred: <path>)` and ask the user to
   confirm or correct them one at a time.

Hard rules in brownfield mode:

- Existing files are read-only. This includes `README*`, source, configs and an
  existing `CLAUDE.md`.
- New documents go to `docs/context/`, `docs/adr/`, `docs/specs/`. If a target
  already exists, the phase proposes a patch instead of writing.
- An existing `CLAUDE.md` is audited by `kickstart:claude-md`, which proposes a
  leaner version as a diff and writes nothing without approval.

## Step 5: Finish

When the phases the user wanted are done, print:

- Files written and files skipped, as a list of paths, including the research dossier under `docs/research/`.
- Open question count and where they live.
- One picker for what comes next: **Spec and plan for the first feature** (`/kickstart:spec`, followed by `/kickstart:plan` and `/kickstart:implement`),
  **Fast MVP: build now** (`kickstart:mvp build`, which reads the providers' current free-tier
  terms, plans, and builds test-first, never committing or pushing), or **Stop here**. Recommend
  the fast MVP when step 3.4 fired, the spec otherwise. Mention `/kickstart:context-sync` for
  the end of every feature.
- Optional, mention once: the same marketplace lists `engineering-rules`
  (`/plugin install engineering-rules@context-kickstart`), book-derived coding
  and design rules that complement these documents.
- A reminder that nothing was committed. Do not commit, push or open a PR.

## Failure handling

- User abandons mid-phase: nothing was written yet (rule 4), so state is
  unchanged. Say so.
- A phase's skill is missing (partial install): tell the user, name the skill,
  and skip the phase.
- Conflicting answers across phases: stop, show both statements side by side,
  and ask which is right before writing either.

## Additional resources

- Interview rules: `${CLAUDE_PLUGIN_ROOT}/references/interview-rules.md`
- State file: `${CLAUDE_PLUGIN_ROOT}/references/state-file.md`
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
- Brownfield survey checklist: [references/brownfield-survey.md](references/brownfield-survey.md)
