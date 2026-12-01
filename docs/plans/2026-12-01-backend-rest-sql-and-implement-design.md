# Design: Backend REST + SQL Stack Pack, Feature Contracts, Implement Skill, and Dogfooding Sync

Date: 2026-12-01
Status: Approved

## Intent and why

`claude-context-kickstart` already produces strong greenfield and brownfield project context (`PRODUCT.md`, `CONSTRAINTS.md`, `ARCHITECTURE.md`, ADRs, `CLAUDE.md`, feature specs and vertical-slice plans). However, when building a non-MVP backend service from scratch (for example, a campaign microservice with percentage and fixed-amount discounts, relational tables, and REST APIs), three gaps break disciplined end-to-end development:

1. No language-agnostic REST + relational database stack pack exists (`java-spring-kafka` assumes event-driven Kafka/NoSQL; `generic` omits REST and SQL design decisions).
2. `ARCHITECTURE.md` (150 lines) and `SPEC.md` (150 lines) intentionally stay high-level, leaving HTTP API contracts and relational table/constraint/concurrency designs uncaptured before coding begins.
3. Implementation stops after `plan` (except `mvp`, which targets free-tier web startups), leaving developers without a slice-by-slice, test-first, ADR-checked execution workflow.

In addition, this repository's own `docs/context/`, `docs/adr/`, and `README.tr.md` have drifted from the shipped plugin state and must be brought back into sync before live testing.

## Goals, non-goals, and anti-goals

**Goals:**
- Support any REST + relational SQL backend (Java, Go, Node/TypeScript, Python, .NET, etc.) with a dedicated stack pack (`backend-rest-sql`).
- Capture concrete HTTP endpoint contracts and relational schema/concurrency designs next to feature specs without breaking the 150-line budget of `SPEC.md`.
- Provide a disciplined `/kickstart:implement` skill that builds one vertical slice at a time from an existing `docs/specs/NNN-slug.plan.md`, verifying `AC-n` criteria and architectural constraints.
- Fix all dogfooding drift in this repository so `scripts/validate` and unit tests pass with zero warnings.

**Non-goals:**
- No language-specific code scaffolding templates (the implement skill adapts to whatever language and framework the project chose).
- No automatic git commits, pushes, or pull requests.
- No changes to the `mvp` free-tier workflow or existing stack packs beyond clean disambiguation.

**Anti-goals:**
- Bloating the always-on skill listing (keep additions to a single new skill: 10 to 11 skills total).
- Turning `SPEC.md` or `ARCHITECTURE.md` into long documents that exceed their line budgets.
- Silently overriding ADRs or writing code without explicit user confirmation per slice.

## Constraints

- `scripts/validate` enforces: 10 exact sections on every stack pack, 500-line cap on `SKILL.md`, mandatory `## Interview rules (binding)` and `## Presence (binding)` near the top, English-only documents (except `README.tr.md` and `evals/`), strict doc budgets (`PRODUCT.md` 80, `CONSTRAINTS.md` 80, `ARCHITECTURE.md` 150, ADR 60, Spec 150, `CLAUDE.md` 100), mutual ADR supersession links, and zero placeholders.
- Accepted ADRs are immutable except for their `status:` / `superseded-by:` lines (`ADR 0004`, `ADR 0011`).
- Every write remains gated by user confirmation (`interview-rules.md` rule 5), secrets stay guarded (`secret_guard.py`), and `allowed-tools` stays intentionally minimal for safety.

## Approaches considered

- **Approach A (chosen): 1 new stack pack (`backend-rest-sql`) + optional contract companion (`NNN-slug.contract.md`) inside `spec`/`plan` + 1 new skill (`implement`) + dogfooding sync.**
  - Keeps always-on skill description cost low (+1 skill instead of +2), preserves `SPEC.md` line budgets via a companion file under `docs/specs/`, and closes the plan-to-code gap cleanly.
- **Approach B (rejected): 2 new skills (`design` + `implement`) + stack pack.**
  - Cleaner separation on paper, but raises total marketplace skills to 20 and increases trigger overlap against Claude Code's 1% context window listing budget.
- **Approach C (rejected): Stack pack and spec tweaks only, no `implement` skill.**
  - Preserves the original docs-only posture but leaves the developer unguided during the most error-prone phase (writing code against specs and ADRs).

Stack pack scope decision: **language-agnostic `backend-rest-sql.md`** (chosen over `java-spring-rest-sql.md`) so teams on Java/Spring, Go, Node/TypeScript, Python/FastAPI, or .NET share one sharp REST + relational SQL baseline.

## Detailed design

### 1. Stack pack: `plugins/kickstart/stacks/backend-rest-sql.md`

Implements all 10 required stack pack sections:
- **Detect:** REST framework + relational database / SQL migration signals across languages (Spring Web + Flyway/Liquibase/JPA, FastAPI/Django + Alembic/SQLAlchemy, Express/NestJS/Fastify + Prisma/Drizzle/Knex, Go net/http/Gin/Chi + Goose/Atlas/sqlc, ASP.NET + EF Core) when Kafka/event-broker signals are absent. Also matches greenfield prompts mentioning REST API + PostgreSQL/MySQL/SQL Server/Oracle/SQLite without Kafka.
- **Discover:** API consumers (internal services, BFF, public clients), admin versus runtime traffic split, and business invariants that must hold under concurrency (balances, quotas, campaign usage caps, inventory).
- **Constraints add-ons:** Backward compatibility window for API consumers, migration deployment rules (zero-downtime / expand-then-contract), data retention/audit requirements, monetary precision and timezone rules, peak concurrency and rate-limit needs, PII classification.
- **Questions (architecture decision points):** Service shape (modular monolith vs split), relational schema & ownership, money/percentage/time representation (integer minor units or exact decimal, UTC timestamps, never floating point), concurrency control (optimistic locking with version/ETag, atomic SQL updates, `SELECT ... FOR UPDATE`, unique constraints), REST API conventions (resource naming, RFC 9457 Problem Details errors, pagination cursor vs offset, versioning), idempotency for mutating endpoints (`Idempotency-Key` storage & TTL), migration workflow (append-only versioned migrations), indexing & query boundaries, authN/authZ, transactional boundaries & external call isolation (never hold DB locks across network calls), observability, integration testing with a real database container.
- **ADR seeds:** Store/schema ownership, money/percentage/time representation, concurrency & idempotency strategy, API error/versioning contract, migration & compatibility policy, authentication/authorization model.
- **Architecture sections:** API surface summary (base paths, versioning, error format, OpenAPI location), Database & migration policy (schema owner, migration tool, concurrency rules), Transactional boundaries.
- **Spec prompts:** Duplicate write (`Idempotency-Key` replay and payload mismatch), concurrent writes hitting a limit/quota/budget (two requests racing for the last redemption), rounding and precision boundaries (currency minor units, percentage caps, proration), invalid/overlapping time windows, pagination stability under concurrent inserts, partial failure when calling an upstream service, backward compatibility for existing rows.
- **Verify:** Real database instance in a container with migrations applied from scratch, concurrency/race tests for shared limits, idempotency replay tests, contract/schema validation against OpenAPI if present.
- **Drift signals:** New/changed migration files, new/changed controller/route handlers or OpenAPI specs, changed error format or status codes, new unique/foreign-key constraints or missing indexes on hot queries, changed transaction boundaries or lock annotations.
- **CLAUDE.md conventions:** Build/test/single-test commands, local DB container command, migration command, rules (append-only migrations, exact types for money/percentages, no network calls inside open DB transactions, every mutating endpoint documents idempotency, OpenAPI stays synced with handlers).

Disambiguation note in `kickoff/SKILL.md`: when both REST+SQL and Kafka/event-broker signals exist, `java-spring-kafka` wins for Java/Spring+Kafka systems; when REST+SQL exists without Kafka, `backend-rest-sql` wins.

### 2. Feature contract & data model companion: `docs/specs/NNN-slug.contract.md`

- **Template:** `plugins/kickstart/templates/CONTRACT.md` (budget: 200 lines).
- **Front matter:**
  - `contract-for: docs/specs/NNN-slug.md`
  - `status: draft | approved`
  - `date: YYYY-MM-DD`
- **Sections:**
  1. `## Endpoints` (method, path, auth, idempotency, request/response summary, status codes, error cases in RFC 9457 or project format, optional pointer to `docs/openapi/*.yaml`).
  2. `## Request and response shapes` (concise field tables or JSON examples with types, nullability, and validation rules — no invented constraints).
  3. `## Data model` (tables/collections, key columns, exact types for money/dates, primary/foreign/unique constraints, indexes, concurrency control strategy).
  4. `## Migrations and compatibility` (additive vs expand-then-contract steps, backfill needs).
  5. `## Open Questions` (blocking vs non-blocking).
- **Integration:**
  - `spec/SKILL.md`: when a feature adds or modifies HTTP endpoints or database tables, drafts `docs/specs/NNN-slug.contract.md` alongside `docs/specs/NNN-slug.md` in the same one-reply review (`Will write:` lists both). Skipped for non-API/non-DB features.
  - `plan/SKILL.md`: reads `docs/specs/NNN-slug.contract.md` when present so vertical slices reference concrete endpoints, migrations, and constraints; closes by offering `/kickstart:implement docs/specs/NNN-slug.plan.md` (as well as `/kickstart:context-sync` after coding).
  - `context-sync/SKILL.md`: checks `.contract.md` files against changed routes and migrations.
  - `hooks/receipt.py`: already matches `docs/specs/*.md`, so `.contract.md` receives receipts automatically.
  - `scripts/validate`: `check_specs()` recognizes `.contract.md` files, validates `contract-for` target existence, status, `## Open Questions`, and 200-line budget (without mistakenly applying `AC-n` Given/When/Then checks to it).

### 3. New skill: `/kickstart:implement` (`plugins/kickstart/skills/implement/SKILL.md`)

- **Purpose:** Execute an approved `docs/specs/NNN-slug.plan.md` slice by slice with architectural, security, and acceptance-test discipline.
- **Presence & Rules:** Carries `## Interview rules (binding)` and `## Presence (binding)` (tag `kickstart ▸ implement`, activation gate when auto-selected, language policy). Listed in `presence.md`, `model-guidance.md` (heavy phase: keep user's model), and `interview-rules.md` Rule 7 (explicit code-writing exception alongside `mvp` build mode).
- **Workflow:**
  1. **Load context:** Resolve `docs/specs/NNN-slug.plan.md`, read its `NNN-slug.md`, optional `NNN-slug.contract.md`, `CLAUDE.md`, `docs/context/ARCHITECTURE.md`, `CONSTRAINTS.md`, and referenced ADRs.
  2. **Blocking check:** If the spec or contract has `blocking` Open Questions, list them and ask whether to resolve first, skip blocked slices, or stop.
  3. **Secrets baseline:** Verify `.gitignore` and `.env.example` before writing code (`secrets-safety.md`).
  4. **Pre-slice confirmation (one message):** Present the next slice (or requested slice range): covered `AC-n`, tasks, expected files to create/edit, test command(s) to run, and binding guardrails from ADRs/CONSTRAINTS/CONTRACT. Ask one picker: `Implement this slice (Recommended)` / `Adjust scope` / `Stop here`.
  5. **Execute one slice at a time:**
     - Write or update tests for every `AC-n` in the slice first (for greenfield Slice 1, establish the minimal project skeleton and test harness first, then AC tests).
     - Implement only what the slice requires; obey `ARCHITECTURE.md` boundaries, `CONTRACT.md` shapes/constraints, and accepted ADRs. If code would contradict an ADR or require a new dependency/paid service, stop and ask.
     - Run project build, lint, and test commands (one simple command per Bash call) and report exact commands and observed output; never claim pass without running them.
     - Update completed `- [ ]` tasks in `NNN-slug.plan.md` to `- [x]` and update plan `status:` (`in-progress` / `done`) only after verification passes.
     - Never commit, push, or open a PR.
  6. **Close out:** Report verified `AC-n` list, commands run, remaining slices, and offer either the next slice or `/kickstart:context-sync`.
- **Trigger evals:** Add positive eval `plugins/kickstart/evals/implement-slice/` to test natural prompts ("implement slice 1 of our plan") without colliding with existing negative evals (`bug-fix`, `rename-variable`).

### 4. Dogfooding drift sync and ADRs

- **ADR chain:** Update `docs/adr/0006-skills-only-in-v0-1.md` status line to `superseded by ADR-0013` + `superseded-by: ADR-0013`; add `supersedes: ADR-0006` to `docs/adr/0013-ship-a-secret-guard-hook.md`; update `docs/adr/README.md`.
- **New ADR:** Write `docs/adr/0017-backend-rest-sql-contracts-and-implement-skill.md` (<= 60 lines) documenting the decision to add `backend-rest-sql`, feature contract companions, and `/kickstart:implement`, and register it in `docs/adr/README.md`.
- **Context docs:** Sync `docs/context/PRODUCT.md` (11 skills, 5 stack packs, updated non-goals noting user-confirmed slice execution), `docs/context/CONSTRAINTS.md` (replace stale "hooks banned" row with ADR 0013/0015 reality), and `docs/context/ARCHITECTURE.md` (include hooks, `scripts/inventory.py`, and ADR 0017 in decisions table; stay within 80/80/150 line budgets).
- **READMEs & CHANGELOG:** Update `README.md`, `README.tr.md` (align verification status with `README.md`), and `CHANGELOG.md` (keep version consistent with `plugin.json` `0.1.0` since it is still `Unreleased`).

### 5. Validation and tests

- Extend `scripts/validate` `check_specs()` to validate `NNN-slug.contract.md` files (`contract-for`, status, `## Open Questions`, 200-line cap) and verify `implement` skill checks.
- Add unit tests in `scripts/test_validate.py` (contract validation pass/fail cases) and `scripts/test_receipt.py` (receipt emitted for `docs/specs/001-x.contract.md`).
- Run `./scripts/validate`, `python3 -m unittest discover -s scripts -p "test_*.py"`, and `claude plugin validate` (if `claude` is installed).

## What is left to the builder

- Exact prose wording of prompts, templates, and eval cases while respecting every line budget and `scripts/validate` rule.
- Checking `allowed-tools` on `implement/SKILL.md` to match `mvp/SKILL.md` safety conventions (read-only/check Bash commands pre-approved; write/build commands confirmed through Claude Code permissions).
