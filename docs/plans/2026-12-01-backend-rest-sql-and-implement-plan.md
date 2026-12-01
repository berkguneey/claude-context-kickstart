# Backend REST + SQL Stack Pack, Feature Contracts, Implement Skill, and Dogfooding Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the language-agnostic `backend-rest-sql` stack pack, the `docs/specs/NNN-slug.contract.md` feature contract companion, the `/kickstart:implement` slice-execution skill, validator/test coverage, and bring this repository's own docs/ADRs back into sync.

**Architecture:** One new stack pack (`backend-rest-sql.md`) supplies REST and relational SQL interview prompts without requiring Kafka; one new template (`CONTRACT.md`) captures HTTP endpoints, shapes, data models, and migration rules next to `SPEC.md` while preserving the 150-line spec cap; one new skill (`implement/SKILL.md`) executes vertical slices from `NNN-slug.plan.md` test-first under ADR/constraint guardrails. Mechanical checks in `scripts/validate` and unit tests in `scripts/test_*.py` enforce every contract.

**Tech Stack:** Markdown skills/templates/stacks, Python 3 standard library (`scripts/validate`, `scripts/test_validate.py`, `scripts/test_receipt.py`, `hooks/receipt.py`), Claude Code plugin manifests and evals.

**Spec:** `docs/plans/2026-12-01-backend-rest-sql-and-implement-design.md`

## Global Constraints

- Every Markdown file except `README.tr.md` and `plugins/kickstart/evals/**` must be strictly English (no Turkish characters `g-breve`, `s-cedilla`, dotless `i`, dotted `I`).
- Zero unfinished marker tokens or double-brace template tokens outside `plugins/kickstart/templates/`.
- Every stack pack in `plugins/kickstart/stacks/*.md` must contain all 10 required `##` sections: `Detect`, `Discover`, `Constraints add-ons`, `Questions`, `ADR seeds`, `Architecture sections`, `Spec prompts`, `Verify`, `Drift signals`, `CLAUDE.md conventions`.
- Every `SKILL.md` must be <= 500 lines, include valid YAML front matter (`name` = directory, `description` >= 80 chars, `description + when_to_use` <= 1536 chars, no angle brackets), `## Interview rules (binding)`, and `## Presence (binding)` starting within the first 6000 characters with `"language of their first message"`.
- Line budgets: `CLAUDE.md` <= 100, `PRODUCT.md` <= 80, `CONSTRAINTS.md` <= 80, `ARCHITECTURE.md` <= 150, ADR <= 60, Spec <= 150, Research <= 150, Contract <= 200.
- Accepted ADRs are immutable except `status:` / `superseded-by:`; mutual `supersedes:` links required; every ADR listed in `docs/adr/README.md`.
- `CHANGELOG.md` newest version must match `plugins/kickstart/.claude-plugin/plugin.json` (`0.1.0`).
- No machine-specific paths or secrets anywhere in the repo.

## Review Focus

- A `.contract.md` file in `docs/specs/` must NOT be mistaken by `scripts/validate` for a spec file lacking Given/When/Then `AC-n` blocks.
- A `.contract.md` file with a missing or broken `contract-for:` target, invalid status, missing `## Open Questions`, or > 200 lines must fail `scripts/validate`.
- `hooks/receipt.py` must emit a receipt line (including open-question count when present) when writing `docs/specs/NNN-slug.contract.md`.
- `backend-rest-sql` detection in `kickoff/SKILL.md` must not hijack Java+Spring+Kafka repos (`java-spring-kafka` stays higher priority when Kafka signals exist).
- Updating `docs/adr/0006` and `docs/adr/0013` must satisfy `scripts/validate` mutual supersession checks without editing any body text in `0006`.

---

### Task 1: Validator and Receipt Support for Feature Contracts (`.contract.md`)

**Files:**
- Modify: `scripts/validate:516-553`
- Modify: `scripts/test_validate.py`
- Modify: `scripts/test_receipt.py`

**Interfaces:**
- Produces: `check_specs(root)` in `scripts/validate` validating `NNN-slug.contract.md` (`contract-for` points to existing spec, `status` in `draft`/`approved`, `## Open Questions` present, <= 200 lines).

- [ ] **Step 1: Write failing tests in `scripts/test_validate.py` and `scripts/test_receipt.py`**
  - Add `SpecContract` test class in `scripts/test_validate.py` testing: valid `.contract.md` passes; missing `contract-for` target fails; invalid status fails; missing `## Open Questions` fails; > 200 lines fails.
  - Add receipt test case in `scripts/test_receipt.py` verifying `Write` on `docs/specs/001-campaigns.contract.md` emits a receipt with line count and open questions count.
- [ ] **Step 2: Run unit tests to verify the new validator contract tests fail**
  - Run: `python3 -m unittest discover -s scripts -p "test_*.py"`
  - Expected: `SpecContract` fails because `check_specs()` treats `.contract.md` as a spec lacking `AC-n`.
- [ ] **Step 3: Update `check_specs()` in `scripts/validate`**
  - Handle `f.name.endswith(".contract.md")` before the spec branch: check front matter exists, `contract-for` resolves to an existing file under `root`, `status` in `("draft", "approved")`, `## Open Questions` heading exists, and line count <= 200.
- [ ] **Step 4: Run unit tests and `./scripts/validate` to verify pass**
  - Run: `./scripts/validate && python3 -m unittest discover -s scripts -p "test_*.py"`
  - Expected: 0 errors, all tests pass.

---

### Task 2: Create `backend-rest-sql` Stack Pack and `CONTRACT.md` Template

**Files:**
- Create: `plugins/kickstart/stacks/backend-rest-sql.md`
- Create: `plugins/kickstart/templates/CONTRACT.md`
- Modify: `plugins/kickstart/references/doc-conventions.md`

**Interfaces:**
- Produces: `plugins/kickstart/stacks/backend-rest-sql.md` with all 10 required `##` sections; `plugins/kickstart/templates/CONTRACT.md` with front matter `contract-for`, `status`, `date` and sections `Endpoints`, `Request and response shapes`, `Data model`, `Migrations and compatibility`, `Open Questions`.

- [ ] **Step 1: Write `plugins/kickstart/stacks/backend-rest-sql.md`**
  - Language-agnostic REST + relational SQL pack covering all 10 required sections: multi-language REST/SQL detection (non-Kafka), API consumers & concurrency invariants in Discover, backward-compatibility/migration/money/timezone/PII constraints, 15 architecture decision points (shape, schema ownership, money/percentage/time representation, concurrency control, RFC 9457 error contract, pagination, versioning, idempotency, append-only migrations, indexing, transactional boundaries, auth, observability, testing), ADR seeds, Architecture sections, Spec prompts (idempotency replay/mismatch, budget/limit races, rounding/proration, overlapping windows), Verify (real DB container + race/idempotency tests), Drift signals, CLAUDE.md conventions.
- [ ] **Step 2: Write `plugins/kickstart/templates/CONTRACT.md`**
  - Concise template using double-brace placeholders matching existing template style (`SPEC.md`, `PLAN.md`).
- [ ] **Step 3: Update `plugins/kickstart/references/doc-conventions.md`**
  - Document `docs/specs/NNN-slug.contract.md` under Numbering and add `Feature contract` (`200 lines`) to Line budgets.
- [ ] **Step 4: Validate**
  - Run: `./scripts/validate`
  - Expected: 0 errors, 0 warnings.

---

### Task 3: Create `/kickstart:implement` Skill and Update Shared References & Evals

**Files:**
- Create: `plugins/kickstart/skills/implement/SKILL.md`
- Create: `plugins/kickstart/evals/implement-slice/prompt.md`
- Create: `plugins/kickstart/evals/implement-slice/graders/skill-fired.md`
- Modify: `plugins/kickstart/references/interview-rules.md`
- Modify: `plugins/kickstart/references/presence.md`
- Modify: `plugins/kickstart/references/model-guidance.md`

**Interfaces:**
- Produces: `/kickstart:implement` skill (`plugins/kickstart/skills/implement/SKILL.md`), positive trigger eval `implement-slice`, updated Rule 7, presence gate table, and model guidance table.

- [ ] **Step 1: Write `plugins/kickstart/skills/implement/SKILL.md`**
  - Front matter (`name: implement`, crisp description triggering on plan/slice implementation without colliding with bug fixes or small edits, `argument-hint: "[path to plan, e.g. docs/specs/001-campaigns.plan.md] [slice N]"`, read/git/date `allowed-tools`).
  - Binding `## Interview rules (binding)` and `## Presence (binding)` at top.
  - Clear steps: load plan/spec/contract/context/ADRs, blocking-question check, secrets baseline check, one-message pre-slice confirmation picker, slice execution loop (test-first per `AC-n`, ADR/architecture/contract compliance, real verification commands with observed output, plan checkbox/status updates only after pass, never commit/push), close out offering next slice or `/kickstart:context-sync`.
- [ ] **Step 2: Update `interview-rules.md`, `presence.md`, and `model-guidance.md`**
  - `interview-rules.md` Rule 7: add `implement` as explicit user-confirmed code-writing exception alongside `mvp` build mode.
  - `presence.md`: add `implement` row to the activation gate table and mention `.contract.md` under Receipts (`docs/specs`).
  - `model-guidance.md`: add `implement` and `mvp` rows (leave on user's model).
- [ ] **Step 3: Add trigger eval `plugins/kickstart/evals/implement-slice/`**
  - Positive trigger prompt ("Let's implement slice 1 from docs/specs/001-campaigns.plan.md") and `tool_used` grader matching `implement`.
- [ ] **Step 4: Validate**
  - Run: `./scripts/validate`
  - Expected: 11 skills checked, 0 errors, 0 warnings.

---

### Task 4: Wire `backend-rest-sql`, `.contract.md`, and `/kickstart:implement` into Existing Skills

**Files:**
- Modify: `plugins/kickstart/skills/kickoff/SKILL.md`
- Modify: `plugins/kickstart/skills/spec/SKILL.md`
- Modify: `plugins/kickstart/skills/plan/SKILL.md`
- Modify: `plugins/kickstart/skills/context-sync/SKILL.md`

**Interfaces:**
- Consumes: `backend-rest-sql.md`, `templates/CONTRACT.md`, `skills/implement/SKILL.md`.

- [ ] **Step 1: Update `kickoff/SKILL.md`**
  - Clarify stack pack priority when multiple packs match (`java-spring-kafka` when Kafka/broker signals exist; `backend-rest-sql` for REST + relational DB without Kafka).
  - Mention `/kickstart:implement` in Step 5 after spec/plan.
- [ ] **Step 2: Update `spec/SKILL.md`**
  - When a feature introduces or changes HTTP endpoints or relational tables, draft `docs/specs/NNN-slug.contract.md` from `plugins/kickstart/templates/CONTRACT.md` alongside `NNN-slug.md` in the same one-reply confirmation (`Will write:` lists both).
- [ ] **Step 3: Update `plan/SKILL.md`**
  - Read `docs/specs/NNN-slug.contract.md` when present so slices reference concrete endpoints, constraints, and migrations.
  - At close-out, offer `/kickstart:implement docs/specs/NNN-slug.plan.md` to build slice by slice, and `/kickstart:context-sync` after implementation.
- [ ] **Step 4: Update `context-sync/SKILL.md`**
  - Include `docs/specs/*.contract.md` when checking changed routes, schemas, and migrations for drift.
- [ ] **Step 5: Validate**
  - Run: `./scripts/validate`
  - Expected: 0 errors, 0 warnings.

---

### Task 5: Dogfooding Sync (ADRs, Context Docs, READMEs, CHANGELOG) and Final Verification

**Files:**
- Modify: `docs/adr/0006-skills-only-in-v0-1.md` (status line + `superseded-by:` only!)
- Modify: `docs/adr/0013-ship-a-secret-guard-hook.md` (add `supersedes: ADR-0006`)
- Create: `docs/adr/0017-backend-rest-sql-contracts-and-implement-skill.md`
- Modify: `docs/adr/README.md`
- Modify: `docs/context/PRODUCT.md`
- Modify: `docs/context/CONSTRAINTS.md`
- Modify: `docs/context/ARCHITECTURE.md`
- Modify: `README.md`
- Modify: `README.tr.md`
- Modify: `CHANGELOG.md`
- Modify: `docs/plans/2026-12-01-backend-rest-sql-and-implement-design.md` (status: Approved)

**Interfaces:**
- Produces: Synchronized repository context docs within all line budgets (`PRODUCT.md` <= 80, `CONSTRAINTS.md` <= 80, `ARCHITECTURE.md` <= 150, ADR <= 60), valid ADR supersession chain, aligned English/Turkish READMEs, updated CHANGELOG.

- [ ] **Step 1: Fix ADR chain (`0006` <-> `0013`) and create `ADR 0017`**
  - Edit ONLY front matter of `0006` (`status: superseded by ADR-0013`, `superseded-by: ADR-0013`).
  - Add `supersedes: ADR-0006` to `0013` front matter.
  - Write `docs/adr/0017-backend-rest-sql-contracts-and-implement-skill.md` (<= 60 lines).
  - Update `docs/adr/README.md` for `0006`, `0013`, and `0017`.
- [ ] **Step 2: Sync `docs/context/PRODUCT.md`, `CONSTRAINTS.md`, and `ARCHITECTURE.md`**
  - Update skill count (11), stack packs (5), non-goals (user-confirmed slice execution via `mvp` / `implement`), hooks status in `CONSTRAINTS.md`, and containers/decisions table in `ARCHITECTURE.md`. Check line counts strictly stay <= 80 / 80 / 150.
- [ ] **Step 3: Sync `README.md`, `README.tr.md`, and `CHANGELOG.md`**
  - Add `implement` skill, `backend-rest-sql` stack pack, and `NNN-slug.contract.md` to `README.md`, `README.tr.md`, and `CHANGELOG.md`.
  - Align `README.tr.md` Verification status with `README.md` (3 headless E2E runs, 12/12 baseline evals, interactive/brownfield still unverified).
  - Mark `docs/plans/2026-12-01-backend-rest-sql-and-implement-design.md` status as `Approved`.
- [ ] **Step 4: Full verification**
  - Run: `./scripts/validate --cli` (or `./scripts/validate` if `claude` binary is absent)
  - Run: `python3 -m unittest discover -s scripts -p "test_*.py"`
  - Run: `git status --short` and `git diff --stat`
  - Expected: 0 errors, 0 warnings, all unit tests pass, zero stray files.
