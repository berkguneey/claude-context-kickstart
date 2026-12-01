# CLAUDE.md lint rules

Report each rule as `pass`, `warn` or `fail` with line numbers. Rules marked
(script) are also enforced by `scripts/validate` for the files in this repository.

| # | Rule | Level |
| :- | :- | :- |
| L1 | `CLAUDE.md` has at most 100 lines (script) | fail |
| L2 | `CLAUDE.md` plus the files it imports totals at most 250 lines | warn |
| L3 | Every `@import` resolves to an existing file (script) | fail |
| L4 | No import nests deeper than two hops (Claude Code allows four) | warn |
| L5 | A `Commands` section exists and every command is verified or marked `(unverified)` | warn |
| L6 | No machine-specific paths: `/Users/`, `/home/`, `C:\` (script) | fail |
| L7 | No secrets: tokens, passwords, private keys, connection strings with credentials | fail |
| L8 | No vague directives: "write clean code", "follow best practices", "be careful" | warn |
| L9 | No text duplicated from `README*` (three or more consecutive identical lines) | warn |
| L10 | No more than five lines of emphasis (`IMPORTANT`, `NEVER`, `MUST` in capitals) | warn |
| L11 | Rules with a non-obvious cause carry the cause in one short clause | warn |
| L12 | No section that merely describes the directory tree already visible with `ls` | warn |
| L13 | On-demand context is referenced by plain backticked path, not imported, unless the file is within its budget and always relevant | warn |
| L14 | No contradiction with an accepted ADR (check titles and outcomes) | warn |

## Why these exist

- L1, L2: size is the main lever on whether instructions are followed.
- L5: an unverified command that fails wastes a turn on every session.
- L7: the file is committed and shared.
- L8, L10: vague or shouted rules are skimmed past; specific ones with reasons
  are followed.
- L13: an import loads at launch whether needed or not; a path is read only
  when relevant.

## Good and bad lines

| Bad | Better |
| :- | :- |
| Write clean, well-tested code. | Run `./gradlew test` before finishing; add a test for every new public method. |
| NEVER touch the database layer!!! | Do not edit `db/migration/` files after merge: Flyway checksums fail in CI. |
| The project uses a layered architecture. | (delete; visible in `src/`) |

## Audit output shape

```text
CLAUDE.md audit: 143 lines, 3 imports (812 lines total)
fail L1  143 > 100
fail L6  line 17 contains "/Users/"
warn L2  imports total 812 lines
Proposed: move lines 40-98 (architecture notes) to docs/context/ARCHITECTURE.md
          and reference it by path; delete lines 101-120 (duplicates README).
```
