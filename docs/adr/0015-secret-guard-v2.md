---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0015. Secret guard v2

## Context and problem statement

ADR 0013 shipped a PreToolUse guard for Write, Edit, Read and Bash. Reviews found holes: named
variables (`printenv BB_TOKEN`) pass, Grep reads a secret file, JVM key stores and `settings.xml`
passwords are not covered, shell parsing can be sidestepped, a write into a missing directory fails
open, and nothing says so when the guard itself fails. This ADR widens the scope; ADR 0013 stays valid.

## Decision drivers

1. A secret in the transcript or a commit is expensive and cannot be recalled.
2. The guard runs before approval, so it must never execute what the call names.
3. A block must mean something, and the user must see when the guard is off.

## Considered options

- Keep the denylist of reader commands. Good: no new false positives. Bad: every unlisted command
  (wrappers, `git show`, interpreters) is a bypass.
- Deny any command that names a secret file unless its head is on a small allowlist. Good: closes
  the class of bypasses and the message says why. Bad: harmless uses such as
  `docker run --env-file .env` need the off switch.

## Decision outcome

Chosen: the allowlist model, plus these additions, all in `hooks/secret_guard.py`:

- Grep joins the matcher; a `path` or `glob` that names a secret file is blocked.
- Named variables (`printenv NAME`, `echo $NAME`, `set`, `export -p`) are blocked when secret-like.
- A Read of a config file (`application*.yml`, `settings.xml`, shell rc files) is scanned locally
  and blocked only if it holds a secret; the message gives rule and line, never the value. There
  is no allow-list: one inside the project is a file Claude can edit, so it would not be a boundary.
- More patterns: key/value pairs, JDBC credentials, bearer tokens, `curl -u`, GitLab, npm,
  Atlassian, Azure storage keys. Each prefix was checked against a source (see code comments).
- A write into a missing directory is checked against the nearest parent; an undecidable check blocks.
- Verification `git` calls forward only `-C`, `--git-dir`, `--work-tree`; `git add` with `-c`,
  `--exec-path` or `--config-env` fails closed.
- An internal error prints one `systemMessage` per session ("this call was not checked").
- `KICKSTART_GUARD_LOG=<path>` writes a JSONL audit log: time, tool, rule, file basename,
  decision; never the matched value or a full command line.

Still true: local, no network, standard library only, fail open, a seat belt and not a vault.
Not done here: organisation patterns (need the organisation pack) and a SessionStart warning
when Python is missing (needs that hook).

## Consequences

- Easier: fewer silent bypasses; a reviewer can see what the guard did.
- Harder: more code; some legitimate commands that name `.env` are now blocked.
- Must now be true: every rule has a block test and a near-miss allow test.

## Links

- Extends ADR 0013. Code: `hooks/secret_guard.py`, tests: `scripts/test_secret_guard.py`.
