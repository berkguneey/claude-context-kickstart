# Verification history

Runs recorded before 0.3.0, kept as they were written. They used the eleven-skill layout;
none of them says anything about the one-pass kickoff.

Checked on Claude Code 2.1.332:

- `claude plugin validate . --strict` and `claude plugin validate ./plugins/kickstart --strict` pass.
- Installing from the local marketplace works in an isolated profile.
  `claude plugin details kickstart` reports an always-on cost of about 1,300 tokens
  for version 0.2.3 (checked 2026-12-23 on 2.1.347; an estimate).
- Every `${CLAUDE_PLUGIN_ROOT}` path used by a skill exists in the installed copy.
- `scripts/validate` passes: front matter, skill size, links, placeholders, document budgets,
  ADR chains, spec, contract and plan coverage, path safety, language.
- Both hooks have tests (`scripts/test_secret_guard.py`, `scripts/test_receipt.py`)
  that run in CI alongside `test_inventory.py`, `test_bench.py` and `test_validate.py`, and both hooks were exercised in a headless model session.
- Three scripted headless end-to-end runs (`scripts/e2e`) of a full `kickoff` on an empty
  folder. The last one scored 0 failures on the scorecard: English documents, line budgets,
  draft status, research minimums, a receipt for every file, the tag on every turn, at most
  8 open questions per document, 5 replies in total.
- **Live end-to-end run — `backend-rest-sql` (Python, FastAPI, PostgreSQL campaign service, 10 turns, 0 slash commands):**
  Every phase triggered from ordinary Turkish prompts: `kickoff` → `discover` → `constraints` →
  `architecture` → `adr` (5 ADRs) → `claude-md` (44 lines) → `spec` (18 Given/When/Then ACs) +
  `.contract.md` (117 lines: half-open `[starts_at, ends_at)` UTC windows, `CHECK` constraints
  with explicit `IS NOT NULL`, immutability triggers, RFC 9457) → 6-slice `plan` → `implement`
  Slice 1. During `implement`, it caught Python's `round()` banker's rounding trap, implemented
  framework-free integer HALF_UP math in frozen dataclasses, ran test-first (✗ 8/8 fail → ✓ 8/8 pass on Python 3.12 + `ruff` clean), and refused to tick DB/endpoint tasks while the local
  Docker daemon was stopped.
- **Live end-to-end run — `frontend-web` (React, TypeScript, Vite marketing panel behind a same-domain BFF, 6 turns / 5 replies, 0 slash commands, `v0.2.2`):**
  Scored **0 FAIL** on `scripts/e2e/scorecard.py` (6/6 line-1 tags, 16/16 derived open questions,
  100% hook receipts, 47-line `CLAUDE.md`, zero leakage from `~/.claude/CLAUDE.md`). Before
  recommending an OpenAPI client generator, it checked the upstream repos live, caught that
  `openapi-typescript` is in maintenance mode and recommended Orval instead, flagged OWASP CSRF
  requirements beyond `SameSite` cookies, and proposed a read-only listing slice first to de-risk
  BFF cookie/proxy wiring before forms.
- `engineering-rules` installs from the local marketplace in an isolated profile, lists 8
  skills, and the cached copy is the pinned commit with no executable files. Its skills were
  not exercised in a model session.

Not verified here: how an interactive session draws the receipt, automatic activation from
natural prompts beyond one run of twelve scripted prompts (the `implement-slice` eval was added
afterwards), the `mvp` build mode, `context-sync` and a live Docker PostgreSQL integration pass
under `implement`, the `event-driven`, `mobile-app` and `fullstack-mvp` packs in a live run, and
a run with an existing codebase (brownfield). The answers in the headless runs were scripted,
so they show the flow, not what a stranger would answer. Reports from real sessions are the
most useful contribution right now. The AsyncAPI example parses as YAML but was not linted
with the AsyncAPI CLI.
