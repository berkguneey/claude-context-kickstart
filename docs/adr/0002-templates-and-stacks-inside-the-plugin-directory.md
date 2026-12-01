---
status: proposed
date: 2026-11-30
deciders: author, pending maintainer review
---

# 0002. Keep templates and stacks inside the plugin directory

## Context and problem statement

The mission brief listed `templates/` and `stacks/` as repository-root
directories. Claude Code copies only the plugin directory
(`plugins/kickstart/`) into its install cache, and a path inside the plugin
cannot leave the plugin root. A skill running from the cache could not read root
siblings.

## Decision drivers

1. Skills must find their templates and stack packs after install.
2. One source of truth, no copies that drift.

## Considered options

### Plugin at the repository root
- Good: root `templates/` and `stacks/` work as written.
- Bad: the install cache would copy the whole repository, examples and CI
  files included; the marketplace layout the brief asked for is lost.

### Duplicate files at the root and in the plugin
- Good: matches the brief literally.
- Bad: two copies will drift.

### Put templates and stacks inside `plugins/kickstart/`
- Good: works from the cache; one copy.
- Bad: differs from the brief's layout.

## Decision outcome

Chosen: **inside `plugins/kickstart/`**, verified by installing from the local
marketplace and checking that every `${CLAUDE_PLUGIN_ROOT}` path exists in the
cached copy.

## Consequences

- Easier: the plugin is self-contained.
- Harder: contributors look under `plugins/kickstart/` for templates.
- Must now be true: README documents the layout and its reason.

## Links

- `README.md` (Repository layout)
