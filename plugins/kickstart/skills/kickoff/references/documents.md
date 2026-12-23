# What kickoff writes

Templates are in `${CLAUDE_PLUGIN_ROOT}/templates/`. A template is a menu, not a
form: drop every section you have nothing true to say in, except `## Open Questions`.
Short and right beats complete. An Open Question is one whose answer would change
what gets built: skip team size, deadline and budget unless the user raised them.
In a repository with no commit, leave the `Verified` line out of `CLAUDE.md`. In an
ADR, list only options the user or the code names; an alternative you add ends with
`(assumed)`.

## The files

| File | Template | Holds | Limit |
| :- | :- | :- | :- |
| `CLAUDE.md` | `CLAUDE.template.md` | only what an agent would otherwise get wrong: commands, divergent conventions, prohibitions with their reason, pointers with a trigger | 100 lines, aim for 40 |
| `PRODUCT.md` | `PRODUCT.md` | problem, users, first-release scope, non-goals, riskiest assumption | 80 lines, aim for 30 |
| `CONSTRAINTS.md` | `CONSTRAINTS.md` | hard constraints apart from preferences; a number only with metric, target and measurement | 80 lines, aim for 30 |
| `docs/adr/NNNN-slug.md` | `ADR.md` | one decision the user made, with their reason; `status: accepted` only if they said so, else `proposed` | 60 lines |

With any ADR, create or extend the index `docs/adr/README.md`, one line per record:
`- [0001](0001-<slug>.md): Title (status)`.

If an `AGENTS.md` exists, Claude Code has been reading it and a new `CLAUDE.md`
would stop that by default. Import it with an `@AGENTS.md` line and do not repeat
its content.

A command is written plainly only when it ran or the user says it works; otherwise
it ends with `(unverified)`. In an empty repository, write the commands the chosen
stack will have as `(assumed)`, or leave the section out.

Never copy rules from user-global files such as `~/.claude/CLAUDE.md`, and never
read `.env` files.

## Marks

- The user's words and facts read from the repository: written without a mark.
- Anything you proposed, including a stack pack default: ends with `(assumed)`.
- From research: ends with `(see docs/research/NNN)`, after the dossier is written.

Remove `(assumed)` only when the user confirms that line or says to accept them all.

## Front matter of context documents

`doc: product|constraints|architecture`, `status: draft`, `last-reviewed`, and
`covers:` (globs of the files that implement the document; `[]` when it records
intent only; `covers-planned` for paths that do not exist yet). `confirmed` is
allowed only when no Open Question remains and the user said it is final.

## Architecture, only when asked

Read `templates/ARCHITECTURE.md` and [c4-lite.md](c4-lite.md). Draw only what the
repository shows or the user confirmed; unknowns are Open Questions. 150 lines.

## State file

`docs/context/.kickstart.json`, written with the first documents:

```json
{
  "version": 2,
  "mode": "greenfield",
  "stack": "base",
  "phases": {
    "discover": { "status": "done", "file": "docs/context/PRODUCT.md", "confirmed": "2026-01-15" },
    "constraints": { "status": "done", "file": "docs/context/CONSTRAINTS.md", "confirmed": "2026-01-15" },
    "architecture": { "status": "skipped", "file": "docs/context/ARCHITECTURE.md" },
    "claude-md": { "status": "done", "file": "CLAUDE.md", "confirmed": "2026-01-15" }
  },
  "sync": { "commit": "3f2a9c1", "date": "2026-01-15" },
  "open_questions": 0
}
```

`open_questions` is derived: Grep tool, count mode, `^- \[ \]` over
`docs/context/*.md`, then add the counts. Leave `sync.commit` out in a repository
with no commit. Recovery and older versions:
`${CLAUDE_PLUGIN_ROOT}/references/state-file.md`.
