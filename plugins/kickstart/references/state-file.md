# State file

`kickoff` keeps its progress in `docs/context/.kickstart.json` so an interrupted
session can resume and `context-sync` knows what it last reconciled. The file
is plain JSON, written only after the user confirmed the related document.

## Schema

```json
{
  "version": 1,
  "mode": "greenfield",
  "stack": "generic",
  "phases": {
    "discover":     { "status": "done",        "file": "docs/context/PRODUCT.md",      "confirmed": "2026-01-15" },
    "constraints":  { "status": "done",        "file": "docs/context/CONSTRAINTS.md",  "confirmed": "2026-01-15" },
    "architecture": { "status": "in_progress", "file": "docs/context/ARCHITECTURE.md" },
    "claude-md":    { "status": "pending",     "file": "CLAUDE.md" }
  },
  "sync": { "commit": "3f2a9c1", "date": "2026-01-15" },
  "open_questions": 4
}
```

| Field | Meaning |
| :- | :- |
| `version` | Schema version. Currently `1`. |
| `mode` | `greenfield` or `brownfield`, as confirmed by the user. |
| `stack` | Stack pack name from `stacks/` (`generic`, `java-spring-kafka`, `expo-supabase`). |
| `stack_notes` | Optional. The user's own description of the stack when no pack fits and `generic` is used. |
| `phases.<name>.status` | `pending`, `in_progress`, `done`, or `skipped`. |
| `phases.<name>.file` | Path of the document the phase owns. |
| `phases.<name>.confirmed` | ISO date the user approved the write (their "write" reply). It says nothing about the document's own `status`, which stays `draft` while Open Questions remain. Absent until then. |
| `sync.commit` | Short commit hash that `context-sync` last reconciled against. Absent in a repo without commits. |
| `sync.date` | ISO date of that reconciliation. |
| `open_questions` | Count of unticked `## Open Questions` items across context docs. |

## Rules

- Create the file only after the first confirmed document write.
- Update it in the same step as the document write, never before.
- A phase is `done` only when its document exists and the user approved the write.
- If the file is missing but `docs/context/*.md` exist, treat the repo as
  partially kicked off: read the front matter of each document and rebuild the
  state, then ask the user to confirm it.
- If the file is invalid JSON, do not repair it silently. Show the problem and
  ask whether to rebuild it from the documents.
- Dates come from `date -u +%F`, never from memory.
- `open_questions` is derived, never counted by hand: run
  `grep -h '^- \[ \]' docs/context/*.md | wc -l` and write that number.
  `context-sync` recomputes it every run and reports a changed count.
