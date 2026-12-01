---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0005. Name the repository claude-context-kickstart

## Context and problem statement

The brief asked for `claude-kickstart` and to pick a close alternative if the
name was taken. A GitHub repository search for that name returned several
repositories with exactly that name under other owners, and `claude-kickoff`
returned a plugin with the same purpose.

## Decision drivers

1. Avoid confusion in search and in install instructions.
2. Stay close to the requested name.

## Considered options

### claude-kickstart
- Good: the requested name; free under the maintainer's own account.
- Bad: several same-named repositories exist elsewhere.

### claude-kickoff
- Good: matches the main skill.
- Bad: a similar plugin already uses it.

### claude-context-kickstart
- Good: describes what is produced; a search for it found no repository.
- Bad: longer.

## Decision outcome

Chosen: **claude-context-kickstart**. The plugin is named `kickstart` and the
marketplace `context-kickstart`; plugin names starting with `claude-` are
reserved by the validator, so the repository name does not leak into the plugin
name.

## Consequences

- Easier: unambiguous install command.
- Harder: longer name to type.
- Must now be true: the `gh repo create` command uses this name.

## Links

- `README.md`
