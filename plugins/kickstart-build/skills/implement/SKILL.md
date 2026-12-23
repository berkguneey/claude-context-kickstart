---
name: implement
description: Implement a feature plan (docs/specs/NNN-slug.plan.md) slice by slice, test-first against its acceptance criteria, feature contract, architecture boundaries and accepted ADRs. Use when the user asks to implement a slice, build a planned feature, or execute a kickstart plan. Not for ad-hoc bug fixes, renames, or small edits without a plan.
argument-hint: "[path to plan, e.g. docs/specs/001-campaigns.plan.md] [slice N]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
  - "Bash(ls *)"
  - "Bash(wc *)"
  - "Bash(git status *)"
  - "Bash(git check-ignore *)"
---

# implement

Builds a planned feature one vertical slice at a time from
`docs/specs/NNN-slug.plan.md`, keeping tests, contracts, architecture
boundaries, accepted ADRs and secret hygiene intact.

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ implement` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to implement the next planned slice test-first? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## Step 0: Load context and check readiness

1. Resolve the plan: use the argument; otherwise list `docs/specs/*.plan.md`
   and ask which one. If none exists, say so and offer `/kickstart:spec` or
   `/kickstart-build:plan` first. When resuming a long session, trust the `- [x]`
   checkboxes in the plan and `git status` over conversation memory.
2. Read the plan, its linked spec (`plan-for:`), the companion contract
   (`docs/specs/NNN-slug.contract.md`) when present, `CLAUDE.md`,
   `docs/context/ARCHITECTURE.md` and `CONSTRAINTS.md` when present, and every ADR
   the spec or plan names. Load a reference only when the slice touches its topic:
   - endpoints, auth or untrusted input: `${CLAUDE_PLUGIN_ROOT}/references/security-checklist.md`
   - SQL tables or migrations: `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`
   - shared state, locks or outbound calls: `${CLAUDE_PLUGIN_ROOT}/references/concurrency-and-resilience.md`
   - lists, queries or caching: `${CLAUDE_PLUGIN_ROOT}/references/performance-basics.md`
   - a new module or layer: `${CLAUDE_PLUGIN_ROOT}/references/code-and-design.md`
3. Check for `blocking` Open Questions in the spec or contract. If any block
   the target slice, list them and ask: resolve first (hand back to
   `kickstart:spec`), implement only unblocked slices, or stop. Recommend
   resolving or implementing an unblocked slice.
4. Secrets baseline (`${CLAUDE_PLUGIN_ROOT}/references/secrets-safety.md`):
   check that `.gitignore` ignores secret files (`.env`, `.env.local`, keys)
   and that `.env.example` exists when the slice uses environment variables.
   Never ask for secret values in chat.

## Step 1: Confirm the slice in one message

Pick the first unfinished slice (or the slice number the user asked for). Show
everything needed for consent in one message:

1. **Slice summary**: slice title, covered `AC-n` criteria, tasks, and the
   exact `Done when` condition from the plan.
2. **Expected changes**: files to create or modify (code, migrations, tests,
   OpenAPI/config) and any new dependency required (never install global tools
   or add paid services without asking).
3. **Binding guardrails**: the specific rules from `ARCHITECTURE.md`,
   `CONSTRAINTS.md`, `CONTRACT.md` and accepted ADRs that constrain this slice
   (for example exact money types, idempotency key constraint, append-only
   migrations, no network calls inside open transactions).
4. **Verification plan**: exact build, test and lint commands to run after
   implementing (marked `(unverified)` if not yet run in this repo).
5. One picker: **Implement this slice (Recommended)** / Adjust scope / Stop
   here.

Wait for explicit approval before creating or editing any code file.

## Step 2: Build the slice

Work strictly inside the approved slice:

1. **Test first (✗ fail → ✓ pass)**: for every `AC-n` covered by the slice,
   write or update the corresponding unit, integration or contract test before
   production code. In a greenfield repository on Slice 1 (walking skeleton),
   create the minimal project structure and test harness first, then write the
   `AC-n` tests. Run the new test and **confirm it fails for the expected
   missing behaviour** before writing production code; a test never seen
   failing proves nothing. Then write the minimal code that makes it pass.
2. **Enforce boundaries, contracts and transparency**:
   - Match the HTTP paths, status codes, error shapes, SQL constraints,
     indexes and concurrency rules in `docs/specs/NNN-slug.contract.md` when
     present.
   - Obey every accepted ADR and `ARCHITECTURE.md` boundary. If an
     implementation necessity contradicts an accepted ADR or requires a new
     external dependency, stop, explain the conflict, and ask before changing
     direction (record any reversal with `/kickstart:adr supersede`).
   - **Never deviate silently**: if a small, unavoidable adjustment from
     `plan.md` or `.contract.md` is needed (without reversing an ADR), record
     it as a **Deviation** (`what changed`, `why`, `impact`) and include it in
     Step 3.
   - Keep secrets out of tracked files (`secrets-safety.md`); record every new
     environment variable name in `.env.example`.
   - Never edit an already-applied migration file; add a new migration.
3. **Debug from root cause (2-attempt stop)**: when a test or build fails, read
   the full error and stack trace and identify the root cause before editing.
   Do not stack speculative patches. If two targeted fix attempts fail for the
   same failure, stop, show the evidence, and question the assumption or design
   with the user before trying again.
4. **Fresh verification gate (evidence before claims)**: after the **last**
   edit in the slice, run the project's build, test and lint commands fresh
   (one simple command per Bash call; no chaining with `&&`, `;` or pipes).
   Read the real exit code and pass/fail counts. Never rely on a run made
   before a final edit, and never claim completion with hedging ("should pass",
   "looks good").
5. **Update the plan**: only after the fresh verification gate passes, tick the
   slice's completed `- [ ]` tasks to `- [x]` in `docs/specs/NNN-slug.plan.md`
   and set front matter `status:` to `in-progress` (or `done` when every slice
   is verified). Do not silently edit `SPEC.md` or accepted ADRs.
6. **Never commit, push or open a PR.** Leave git state ready for the user's
   review.

## Step 3: Compliance check and close out

When the **final slice** of the plan passes, run one compliance audit using
`${CLAUDE_PLUGIN_ROOT}/references/review-checklist.md` (Critical / Important /
Minor rubric against every `AC-n`, `docs/specs/NNN-slug.contract.md`, accepted
ADRs, security, concurrency and performance). Use a
fresh read-only subagent when available; otherwise run an explicit self-audit
pass and state that it was a self-audit. Fix every Critical and Important
finding with a failing test first, make it pass, and re-run the fresh
verification gate before closing out; list Minor items for the user without
expanding scope.

Report concisely:

- Slice completed and each `AC-n` verified, with the exact commands run after
  the last edit and their observed results (plus any check that could not be
  run, and why).
- **Deviations**: every deviation from the plan or contract (or "None").
- Remaining slices or open questions.
- One picker: **Next slice** (when more slices remain) / **Run context-sync**
  (`/kickstart:context-sync`, recommended after the last slice) / **Stop
  here**.

## Red flags (stop and correct yourself)

| Temptation | Required action |
| :- | :- |
| "The test is trivial; skip watching it fail first" | Run it first and confirm it fails for the missing behaviour. |
| "I ran the suite before that tiny final edit" | Re-run fresh after the last edit before ticking `- [x]`. |
| "One more quick patch should fix this failure" | After 2 failed attempts, stop and surface the root cause to the user. |
| "This minor contract tweak is obvious, no need to mention" | Never deviate silently; list it under Deviations in Step 3. |
| "I remember Slice 1 is done from earlier turns" | Read `plan.md` checkboxes and `git status`; never rely on memory. |

## Done when

- Every `AC-n` in the approved slice was verified test-first (fail → pass) and
  passed a fresh verification run after the last edit (or has a stated blocker
  the user acknowledged).
- No accepted ADR, `ARCHITECTURE.md` boundary, `CONTRACT.md` constraint or
  secret-safety rule was silently violated, and all minor deviations are listed.
- Plan checkboxes reflect verified work only, and nothing was committed or
  pushed.

## Additional resources

- Secrets safety: `${CLAUDE_PLUGIN_ROOT}/references/secrets-safety.md`
- Application security: `${CLAUDE_PLUGIN_ROOT}/references/security-checklist.md`
- End-of-feature review rubric: `${CLAUDE_PLUGIN_ROOT}/references/review-checklist.md`
- Code and design hygiene: `${CLAUDE_PLUGIN_ROOT}/references/code-and-design.md`
- Concurrency and resilience: `${CLAUDE_PLUGIN_ROOT}/references/concurrency-and-resilience.md`
- Performance basics: `${CLAUDE_PLUGIN_ROOT}/references/performance-basics.md`
- Relational data modeling: `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`
- Document conventions: `${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`
