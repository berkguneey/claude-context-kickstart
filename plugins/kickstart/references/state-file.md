# State file

`kickoff` keeps its progress in `docs/context/.kickstart.json` so an interrupted
session can resume and `context-sync` knows what it last reconciled. The file
is plain JSON, written only after the user confirmed the related document.

## Schema

```json
{
  "version": 2,
  "mode": "brownfield",
  "stack": "base",
  "phases": {
    "discover":     { "status": "done",        "file": "docs/context/PRODUCT.md",      "confirmed": "2026-01-15" },
    "constraints":  { "status": "done",        "file": "docs/context/CONSTRAINTS.md",  "confirmed": "2026-01-15" },
    "architecture": { "status": "in_progress", "file": "docs/context/ARCHITECTURE.md" },
    "claude-md":    { "status": "pending",     "file": "CLAUDE.md" }
  },
  "sync": { "commit": "3f2a9c1", "date": "2026-01-15" },
  "survey": { "file": "docs/context/.survey.json", "date": "2026-01-15", "commit": "3f2a9c1" },
  "open_questions": 4
}
```

| Field | Meaning |
| :- | :- |
| `version` | Schema version. Currently `2`; `1` is still read. |
| `mode` | `greenfield` or `brownfield`, as confirmed by the user. |
| `stack` | Stack pack name from `stacks/` (`backend-rest-sql`, `event-driven`, `frontend-web`, `mobile-app`, `fullstack-mvp`, or internal fallback `base`). |
| `stack_notes` | Optional. The user's own description of the stack when no archetype pack fits and `base` is used. |
| `phases.<name>.status` | `pending`, `in_progress`, `done`, or `skipped`. |
| `phases.<name>.file` | Path of the document the phase owns. |
| `phases.<name>.confirmed` | ISO date the user approved the write (their "write" reply). It says nothing about the document's own `status`, which stays `draft` while Open Questions remain. Absent until then. |
| `sync.commit` | Short commit hash that `context-sync` last reconciled against. Absent in a repo without commits. |
| `sync.date` | ISO date of that reconciliation. |
| `survey` | Optional, brownfield only. Where the saved survey lives and when it was taken (see below). |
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
- `open_questions` is derived, never counted by hand: use the Grep tool in count
  mode for `^- \[ \]` over `docs/context/*.md` and write the sum of the counts.
  `context-sync` recomputes it every run and reports a changed count.

## Version 2 and migration

Version 2 adds `survey` (brownfield). Nothing else changed, and the fields that later work would
need (document language, research policy) are added when something reads them, not before. A version 1
file is read as it is. Show the user that it is version 1 and upgrade it only after they confirm, in the
same step as the next write; never rewrite it silently. Before and after, for a brownfield project:

```text
{ "version": 1, "mode": "brownfield", ... }
{ "version": 2, "mode": "brownfield", ..., "survey": { "file": "docs/context/.survey.json", "date": "2026-01-15" } }
```

## The survey cache (`docs/context/.survey.json`)

Written by `kickoff` in brownfield mode, with the first document write, after the user confirmed the
survey. It lets a later run skip modules that have not changed. Commit it by default: it enables
drift checks in CI without a rescan and its diffs are small. Add it to `.gitignore` instead if you
prefer clean diffs; the cost is a fresh read of every module on the next run. It never holds a
configuration value, a secret, or an author name.

```json
{
  "version": 1,
  "date": "2026-01-15",
  "commit": "3f2a9c1",
  "modules": {
    "order-service": {
      "fingerprint": "<sha1 from inventory.py --fingerprints>",
      "scanned": "2026-01-15",
      "notes": ["Publishes order events to Kafka (inferred: order-service/src/main/java/.../OrderPublisher.java)"]
    }
  },
  "inventory": { "version": 1, "modules": [], "endpoints": [] }
}
```

| Field | Meaning |
| :- | :- |
| `commit` | Short commit hash of the survey, or absent without git. |
| `modules.<path>.fingerprint` | Hash from `inventory.py --fingerprints`. Same value on the next run means unchanged. |
| `modules.<path>.notes` | At most 5 survey bullets for that module, each ending `(inferred: <path>)`. |
| `inventory` | The inventory output without `fingerprints` and `skipped`, so a later run can show what changed. |
