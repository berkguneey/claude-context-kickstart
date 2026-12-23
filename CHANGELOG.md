# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.3.0] - 2026-12-23

### Changed (breaking, ADR 0020)

- Two plugins. `kickstart` keeps `kickoff`, `context-sync`, `spec`, `adr` and `claude-md`;
  `plan`, `implement` and `mvp` moved to the `kickstart-build` add-on
  (`/kickstart-build:plan`, `:implement`, `:mvp`).
- `discover`, `constraints` and `architecture` are no longer skills. `kickoff` writes the
  context documents in one message with one approval; `ARCHITECTURE.md` only when asked.
- The approval message shows the exact text of each file, not a summary table. Assumed
  lines stay marked `(assumed)`.
- Web research runs only when asked.
- `interview-rules.md` and `presence.md` are gone; every skill carries the same two short
  blocks, and the validator fails when they differ.

### Added

- Brownfield kickoff states assumptions with evidence and what breaks if they are wrong.
- `claude-md record` turns an observed agent mistake into one line; audit keeps a ledger
  so no human-written instruction disappears silently.
- A `Verified <date> against <commit>` line in `CLAUDE.md`; `context-sync` reports deleted
  and renamed files and unbuilt criteria of approved specs.
- Validator checks: size budgets, identical shared copies and rule blocks, and skill
  names that no longer resolve.

### Fixed

- `context-sync` asked about one finding at a time and could apply patches it had not
  shown; it now sends every diff in one message and takes one reply. Without a state
  file it picks the baseline itself.
- A long command could outrun the hook's 15 seconds and pass unchecked; the quote scan is
  linear now, and a check that runs too long says so. `item.key` in inline code, `openssl`
  writing a new key and token counters such as `$TOKEN_COUNT` are no longer blocked.
- `inventory.py` lists at most 100 entries per kind with totals, puts fingerprints first
  and leaves test files out of endpoints and HTTP clients.
- A plan's tasks are no longer reported as open questions.
- Secret guard: shell globs such as `.e*` no longer read secret files; `.envrc`,
  `prod.env`-style files, `.git-credentials`, `.aws/credentials` and secrets held in
  `*.tfvars` or `secrets*.yml` are covered; `git add` checks more than 500 files and
  says when it runs out of time. No longer blocked: `find` on its own, `echo .env >>
  .gitignore`, settings such as `token-ttl-seconds` and `token_url`, and public default
  passwords.
- The receipt hook stays quiet for other tools' documents.
- `spec`, `adr`, `plan`, `claude-md` and `mvp` show the exact text, like `kickoff`;
  references to removed skills and files are gone.
- Found in a live run: `kickoff` chained shell commands that stop at a permission prompt,
  wrote a `Verified` line with no commit, added an unshown open question after approval,
  listed an ADR option nobody named, and wrote `CLAUDE.md` too early to get a receipt.
- Secret guard: `git add` and `git commit <path>` now check the content they are about to
  stage, so `git add x && git commit` can no longer carry a token past the hook.
- Secret guard: stopped blocking `echo $PWD` and `$MAX_TOKENS`, search patterns such as
  `grep ".env" .gitignore`, commit and pull request messages that mention `.env`,
  `cp .env.example .env`, and settings such as `id-token: write` or `max_tokens: 4096`.
- `claude-md` imports an existing `AGENTS.md` instead of silently replacing it.
- `kickoff` records the `context-sync` baseline; the open-question count no longer needs
  a shell pipe that the interview rules forbid.
- Stale token and pack statements in the README.

## [0.2.3] - 2026-12-02

### Added

- Two compact, on-demand engineering references (zero always-on token cost):
  - `references/security-checklist.md` (server-side authZ/IDOR prevention, auth-before-body, constant-time comparisons, parameterized queries, mass-assignment/SSRF/path-traversal protection, CSRF, safe error responses, rate limits) wired into `architecture`, `spec` and `implement`.
  - `references/review-checklist.md` (structured Critical / Important / Minor end-of-feature audit rubric covering AC tests, contract fidelity, ADR compliance, security, concurrency and performance) wired into `implement` Step 3.

## [0.2.2] - 2026-12-02

### Fixed

- Prevent user-global files (such as `~/.claude/CLAUDE.md`) from leaking into project context documents (`references/interview-rules.md`, `skills/constraints/SKILL.md`).
- Require the skill tag on line 1 with no lead-in text before it, including across `kickoff` phase transitions (`references/presence.md`, `skills/claude-md/SKILL.md`).
- Require `kickoff` to print the chosen stack pack visibly in the first draft message before handing off to `discover` (`skills/kickoff/SKILL.md`).

## [0.2.1] - 2026-12-02

### Added

- Three compact, on-demand shared engineering references (zero always-on token cost) wired into `architecture` and `implement`:
  - `references/concurrency-and-resilience.md` (thread safety, no shared mutable state, lock ordering, bounded pools/queues, explicit timeouts, jittered retries, circuit breakers, no network calls inside DB transactions, parallel-request tests)
  - `references/performance-basics.md` (measure before optimising, N+1 prevention, pagination/bounds, streaming/batching, cache stampede and invalidation rules, stream/resource cleanup)
  - `references/code-and-design.md` (framework-free domain boundaries, pragmatic design patterns without speculative abstractions, fail-loudly errors, structured logging)

## [0.2.0] - 2026-12-02

### Changed

- Reorganized stack packs into five technology-agnostic architectural archetypes (ADR 0019):
  - `backend-rest-sql` (HTTP/REST + relational SQL in any language)
  - `event-driven` (replaces `java-spring-kafka`; covers Kafka, RabbitMQ, SQS/SNS, NATS, Pulsar in any language)
  - `frontend-web` (new; React, Next.js, Vue, Angular, SvelteKit SPA/SSR)
  - `mobile-app` (replaces `expo-supabase`; covers Flutter, React Native/Expo, Swift/iOS, Kotlin/Android)
  - `fullstack-mvp` (replaces `nextjs-supabase-vercel`; covers Supabase, Firebase, Neon, Convex, Vercel, Cloudflare, Netlify)
- Replaced the marketed `generic` pack with an internal `base` fallback (`stacks/base.md`) used only when no archetype fits (CLI tools, libraries, SDKs, pipelines).

### Added

- Shared relational database reference `references/data-modeling.md`: 1NF–3NF normalization versus intentional denormalization, polymorphic table strategies (`CHECK`-guarded single table, joined tables, `JSONB`), DB-enforced constraints, temporal/version tables, soft-delete partial unique indexes, composite indexing and lock-safe migrations. Loaded by `architecture` and `spec` whenever a project uses SQL.

## [0.1.0] - 2026-12-01

First version. I am still testing it locally, so nothing here is called stable.

### Added

- Plugin `kickstart` and marketplace `context-kickstart`.
- Eleven skills: `kickoff`, `discover`, `constraints`, `architecture`, `adr`, `spec`, `plan`,
  `implement` (test-first vertical-slice execution with fail-before-pass proof, fresh verification gate, 2-attempt debugging stop, deviation tracking and end-of-feature compliance audit, ADR 0018), `claude-md`, `context-sync` and
  `mvp` (the free-tier MVP path, ADR 0014).
- Stack packs: `generic`, `backend-rest-sql` (language-agnostic HTTP/REST + relational SQL),
  `java-spring-kafka`, `expo-supabase` and `nextjs-supabase-vercel`.
  `kickoff` asks what you build with instead of defaulting to `generic`.
- Feature contract companion (`docs/specs/NNN-slug.contract.md`, template `CONTRACT.md`,
  200-line budget) drafted alongside `spec` for HTTP endpoints and relational schemas, checked
  by `scripts/validate` and `context-sync`, and reported by `hooks/receipt.py`.
- Document templates, shared interview rules, state file and document conventions. Documents
  are `status: draft` until you say one is final, and open questions are capped at 8 per
  document, ranked, with unblocked gaps merged per theme.
- Draft-first interviews (ADR 0010, ADR 0012): each phase is one reply from you. The message
  puts at most three decisions first, then the draft with origin tags, then what will be written,
  then one picker. A question is asked only if its answer changes a document or an ADR and no
  default will do; team size, deadline, linter and wrapper questions are not asked.
- Domain research on by default (`references/domain-research.md`): minimums for searches and
  pages read in full, a coverage tally, no invented figures, unreadable sources reported as
  unverified. Evidence is saved as dossiers under `docs/research/` (template `RESEARCH.md`).
- Language policy (ADR 0011): every document is English; the conversation follows the language
  of the first message.
- Regulation research is general awareness only: it names the rules that touch the product and
  the layer that owns them, never chases legal texts, and may be skipped for projects it does not
  concern (`references/domain-research.md`).
- `scripts/e2e/run-turn.sh` resolves `parse.py` before it changes into the project folder, so it
  no longer fails when started from the repository with a relative path.
- Automatic activation from ordinary prompts with a gate question and a visible tag (ADR 0009),
  in Markdown only: tag as inline code, bold progress, progress in the picker header chip.
- Model guidance: light phases suggest a step-down to a Sonnet-class model when the session
  runs a larger one; never sets a model, never suggests a larger one (ADR 0008).
- Receipt hook (`hooks/receipt.py`, PostToolUse): prints `kickstart ▸ wrote <path>`, line count
  and open-question count for every context document written. Verified to arrive as a
  `system/informational` event in `claude -p` stream-json.
- Secret guard (`hooks/secret_guard.py`, PreToolUse), `references/secrets-safety.md` and
  `templates/env.example` (ADR 0013). Verified live: a token written to `README.md` and to an
  unignored `.env.local` was blocked.
- Optional plugin `engineering-rules`: eight book-derived rule skills from
  `ciembor/agent-rules-books` (MIT), listed in the marketplace and pinned to one upstream
  commit, not copied (ADR 0007).
- Interview rules for delegation ("you choose") and headless runs; `covers-planned` front
  matter for greenfield documents; `open_questions` derived with a grep by `context-sync`.
- Twelve trigger evals under `plugins/kickstart/evals/` (12 of 12 passed in one run each, no baseline arm).
- `kickoff` routes free-tier MVP signals to the `nextjs-supabase-vercel` pack and ends with a picker
  (spec and plan, fast MVP build, stop); `mvp` is in the presence gate table, rule 7 names its build-mode
  exception, and the validator holds it to the one-reply protocol.
- Fictional example `examples/order-service-kafka`.
- `scripts/validate` and a GitHub Actions workflow that also runs the hook tests
  (`scripts/test_secret_guard.py`, 46 cases; `scripts/test_receipt.py`, 11).
- `scripts/e2e/`: run a headless kickoff against an empty folder and score it
  (`scorecard.py`: English, budgets, statuses, derived count, dossiers, receipts, tag, searches,
  pages read, number of replies).
- Secret guard v2 (ADR 0015): Grep on secret files, named variables (`printenv TOKEN`,
  `echo $API_TOKEN`), more secret files (key stores, `.pgpass`, `.ovpn`), content-aware reads of
  `application*.yml`, `settings.xml` and shell rc files (message names rule and line, never the
  value), more patterns (key/value, JDBC, bearer, `curl -u`,
  GitLab, npm, Atlassian, Azure), an allowlist model for commands that name a secret file, wrappers
  (`sudo`, `env`, `xargs`) and `git show/diff/log` covered, `git -C` honoured for `commit`, a write
  into a missing directory checked against its parent, one visible notice per session when the guard
  fails, and `KICKSTART_GUARD_LOG` for an audit trail. A fourth review round tightened it: `docker`,
  `dotenv` and `direnv` no longer count as non-reading (they can pass a file to a program), unknown
  `git add` options fail closed, brace and bracket globs are expanded, and an all-caps literal is no longer taken for
  a variable name. A project-local allow-list was added and removed again: Claude can edit anything
  inside the project, so it was not a boundary. 156 test cases.
- `scripts/validate` scans code files for secrets, not only documents.
- `scripts/inventory.py` (ADR 0016) and `references/inventory-schema.md`: a read-only, repeatable
  inventory of modules, endpoints, messaging, stores, HTTP clients, tests, migrations, delivery and
  style, with `--fingerprints` for the survey cache. Standard library only, never prints
  configuration values, skips secret files and symlinks, size, file and time limits. `kickoff` runs it
  first in brownfield mode (a skill's `allowed-tools` can pre-approve it with `${CLAUDE_PLUGIN_ROOT}`;
  verified in a headless run) and sizes the survey per module (20 reads plus 10 per deployable
  module, at most 100; the caps are judgment, not measured). More than four deployable modules use
  read-only `Explore` subagents (verified that a plugin skill can dispatch one).
- Survey cache `docs/context/.survey.json` and state file version 2 (`survey` pointer; version 1 is
  still read and upgraded only after the user confirms). `scripts/validate` checks both.
- `scripts/test_inventory.py`: 29 tests, including planted secrets, symlink escape, oversized and
  binary files, limits, nothing executed or written, and the secret-file rule equal to the guard's.
- `scripts/bench/`: a pinned three-repository corpus (single-module Spring Boot, eight-service
  Spring, Flask), hand-written ground truth and `score_inventory.py` for precision and recall
  per category. The tests run with `python3 -m unittest discover -s scripts -p "test_*.py"`.
- `docs/plans/baseline-0.1.0.md`: what passed and failed before the improvement plan started.
- This repository's own context documents under `docs/`, drafted from the skills' own steps.

### Known limitations

- Three scripted headless runs, no interactive session: how the receipt is drawn interactively,
  automatic activation, the `mvp` build mode and brownfield mode are not verified.
- The secret guard knows well-known formats only and cannot parse every shell construct.
- The AsyncAPI example was not linted with the AsyncAPI CLI.
