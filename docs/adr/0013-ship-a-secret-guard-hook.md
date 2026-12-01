---
status: proposed
supersedes: ADR-0006
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0013. Ship a secret-guard hook

## Context and problem statement

The plugin is meant to help startups move fast on free-tier services, where the common
disaster is a password or token committed to git. The user requires that secrets never
reach a commit. Instructions in a skill can be skipped; Claude Code's own guidance says a
rule that must hold every time belongs in a hook. ADR 0006 chose skills only, so that
installing the plugin runs nothing.

## Decision drivers

1. A committed secret is expensive and hard to undo.
2. A rule that "must hold every time" needs enforcement, not advice.
3. The plugin should stay auditable and side-effect free apart from that guard.

## Considered options

### Instructions only
- Good: nothing runs on the user's machine.
- Bad: Claude can skip them, and long sessions compact them away.

### A PreToolUse hook that blocks high-confidence secret patterns
- Good: enforced on every Write, Edit, Read and Bash call; local, read-only, no network.
- Bad: code runs on the user's machine; false positives are possible; it needs python3 and
  fails open without it; it cannot see the user's own commits outside Claude Code.

### Tell users to install a pre-commit scanner themselves
- Good: covers every commit.
- Bad: the plugin cannot install tools, and many users never will.

## Decision outcome

Chosen: **ship the hook**, plus instructions and a recommendation for remote secret
scanning. The guard blocks only well-known formats, fails open on any error, can be
switched off with `KICKSTART_SECRET_GUARD=off`, is covered by `scripts/test_secret_guard.py`
(including mutation checks), and is described in `SECURITY.md`. This is the one exception to
ADR 0006. A second read-only `PostToolUse` hook (`hooks/receipt.py`) prints the receipt line
that the model skipped in two live runs; it never blocks (`KICKSTART_RECEIPTS=off`).

## Consequences

- Easier: secrets are stopped at the moment Claude would write, read, stage or commit them.
- Harder: the plugin now runs code; users must trust and can audit one small script.
- Must now be true: the README says what the hook does and does not catch.

## Links

- `plugins/kickstart/hooks/secret_guard.py`, `receipt.py`; `references/secrets-safety.md`
