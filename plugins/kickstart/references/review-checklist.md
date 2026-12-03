# End-of-feature review checklist

Shared audit rubric for `implement` (Step 3, after the final slice passes).
Prefer a fresh read-only subagent when available; otherwise run an explicit
self-audit pass and state that it was a self-audit.

## Severity grades

- **Critical**: security bug, data corruption, broken `AC-n`, contradicted
  accepted ADR, hardcoded secret, or failing/missing verification. **Must be
  fixed test-first (fail → pass) before closing out.**
- **Important**: missing contract constraint, unhandled failure/edge case from
  the stack pack's `Spec prompts`, N+1 or unbounded query, missing timeout, or
  unrecorded deviation from `plan.md`/`.contract.md`. **Must be fixed
  test-first (fail → pass) before closing out.**
- **Minor**: naming polish, small refactor or non-blocking test ergonomics.
  **Do not expand scope silently — list under Deferred minors for the user.**

## Audit checks

1. **Spec & AC coverage**: every `AC-n` in `docs/specs/NNN-slug.md` maps to a
   real test that ran and passed after the last edit. No scope creep beyond the
   approved spec.
2. **Contract fidelity** (when `NNN-slug.contract.md` exists): HTTP methods,
   paths, status codes, error codes, SQL types, `CHECK`/`UNIQUE`/FK constraints
   and indexes match the contract verbatim.
3. **Architecture & ADR compliance**: module/service boundaries match
   `docs/context/ARCHITECTURE.md`; no accepted ADR was silently reversed;
   migrations are append-only.
4. **Security & secrets** (`security-checklist.md`, `secrets-safety.md`):
   server-side authZ/ownership checks, parameterized queries, bounded inputs,
   safe error responses, zero secrets in tracked files, `.env.example` synced.
5. **Concurrency, performance & failure paths** (`concurrency-and-resilience.md`,
   `performance-basics.md`): no shared mutable state races, no network calls
   inside open DB transactions, explicit timeouts, no N+1 or unbounded lists,
   stack pack `Spec prompts` edge cases handled.
6. **Plan & deviations**: only verified tasks are ticked `- [x]` in
   `NNN-slug.plan.md`; every unavoidable minor deviation is listed transparently.

## Output format

Report findings in a compact table:

| Severity | Area | Finding | File / Line | Action |
| :- | :- | :- | :- | :- |

After fixing every Critical and Important item (each verified fail → pass),
re-run the fresh verification gate (build, tests, lint) and report the final
counts.
