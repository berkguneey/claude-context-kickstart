---
doc: constraints
status: draft
last-reviewed: 2026-11-30
covers:
  - ".github/workflows/**"
  - "scripts/**"
---

# claude-context-kickstart: constraints

Provenance: a first draft from the `constraints` skill's own steps and the project
brief; not yet confirmed by a maintainer.

## Hard constraints

- MIT licence, public repository.
- Must follow the current Claude Code plugin and marketplace schemas; manifests
  pass `claude plugin validate --strict`.
- Each `SKILL.md` is at most 500 lines; detail goes in `references/`.
- No secrets, personal data or machine-specific paths anywhere in the repo.
- Skills never write without a confirmed summary and never overwrite files.
- The plugin must work from the install cache: it can reference only files
  inside `plugins/kickstart/`.

## Preferences

- Plain Markdown and JSON; no build step for the plugin itself.
- Python standard library only for tooling.

## Non-functional requirements

| ID | Metric | Target | Measured by |
| :- | :- | :- | :- |
| NFR-1 | Lines per `SKILL.md` | 500 or fewer | `scripts/validate` |
| NFR-2 | Lines per generated `CLAUDE.md` | 100 or fewer | `scripts/validate` on examples and docs |

Always-on token cost of the skill descriptions is reported by
`claude plugin details`; no target has been set.

## Team

One maintainer, with Claude as a pair. Reviews are by the maintainer.

## Deployment

Distributed from GitHub as a plugin marketplace. CI is GitHub Actions
(`.github/workflows/validate.yml`). No servers.

## Scale

Not applicable; a static set of files.

## Data, compliance and security

No user data is processed or stored by the plugin. Skills must not read `.env*`
or key files. See `SECURITY.md`.

## Budget and deadlines

None stated.

## Integrations and mandates

| System or technology | Required, banned or given | Reason |
| :- | :- | :- |
| Claude Code plugin system | given | the distribution target |
| `AskUserQuestion` tool | optional | skills fall back to plain text without it |
| Hooks and scripts | allowed, narrowly | local, read-only toward the project, stdlib only, no network, off switch, tested (ADR 0013, 0015, 0016, 0017) |
| MCP servers, network access, `SessionStart` hook | banned without a new ADR | keep the attack surface small (ADR 0017) |

## Open Questions

- [ ] Minimum supported Claude Code version (raised in constraints, 2026-11-30)
- [ ] Target for always-on token cost of descriptions (raised in constraints, 2026-11-30)
