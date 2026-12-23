---
doc: architecture
status: draft
last-reviewed: 2026-12-23
covers:
  - ".claude-plugin/**"
  - "plugins/**"
  - "scripts/**"
  - "examples/**"
  - ".github/**"
---

# claude-context-kickstart: architecture

Provenance: a first draft from the `architecture` skill's own steps (brownfield mode,
run against this repository); not yet confirmed by a maintainer. Decisions live in `docs/adr/`.

## System context

```mermaid
flowchart LR
  dev([Developer]) -->|slash command| cc[Claude Code]
  cc -->|loads| plugin[kickstart plugin]
  plugin -->|proposes, then writes after approval| repo[(Project repository)]
  maint([Maintainer]) -->|pull request| gh[GitHub repo and CI]
  gh -->|marketplace add| cc
```

## Containers

| Container | Responsibility | Tech | Owns |
| :- | :- | :- | :- |
| Marketplace manifest | lists the plugins | JSON | `.claude-plugin/marketplace.json` |
| kickstart plugin | context skills, templates, stacks, local hooks and inventory script | Markdown, JSON, Python 3 | `plugins/kickstart/` |
| kickstart-build add-on | plan, implement and mvp skills with copies of the shared files | Markdown, JSON | `plugins/kickstart-build/` |
| Validation script | repository checks | Python 3, stdlib | `scripts/validate` |
| CI | runs the script and `claude plugin validate` | GitHub Actions | `.github/workflows/` |
| Examples | fictional complete output | Markdown, YAML | `examples/` |

```mermaid
flowchart LR
  mp[marketplace.json] --> pl[plugins/kickstart]
  mp --> bd[plugins/kickstart-build]
  val --> bd
  pl --> sk[skills]
  sk --> rf[references]
  sk --> tp[templates]
  sk --> st[stacks]
  ci[CI] --> val[scripts/validate]
  val --> pl
  val --> ex[examples]
```

## Bounded contexts

### Interview
- Owns: question flow, confirmation protocol, open-question handling.
- Never owns: project-specific content; that comes from the user's answers.
- Hosted by: the two binding blocks in every `SKILL.md` and `references/review-and-write.md`.

### Document model
- Owns: templates, front matter, line budgets, numbering.
- Never owns: how questions are asked.
- Hosted by: `templates/`, `references/doc-conventions.md`, `references/state-file.md`.

### Stack knowledge
- Owns: technology-specific questions, ADR seeds, drift signals.
- Hosted by: `stacks/*.md`.

## Key flows

### Kickoff
1. `kickoff` detects greenfield or brownfield and the stack pack.
2. In brownfield mode it reads the code and states assumptions with their evidence.
3. One message carries at most three questions and the exact text of each file.
4. After one "write" it creates the files and `docs/context/.kickstart.json`.

### Sync
1. `context-sync` reads the last synced commit from the state file.
2. It maps changed files to documents through their `covers` globs and checks
   drift signals from the generic list and the stack pack.
3. One message shows every finding with its diff; one reply applies them. ADRs are superseded, not edited.

## Cross-cutting

- Auth: none; local files only.
- Configuration: none. Skills read `${CLAUDE_PLUGIN_ROOT}` paths.
- Observability: none; CI results only.
- Deployment: tagging a release in GitHub; users update through the marketplace.

## Decisions

| ADR | Decision | Status |
| :- | :- | :- |
| 0001 | Elicitation-first interview rules in every skill | accepted |
| 0002 | Templates and stacks live inside the plugin directory | proposed |
| 0003 | Import only short docs from CLAUDE.md | proposed |
| 0004 | ADRs immutable except the status line | superseded by 0011 |
| 0005 | Repository named claude-context-kickstart | proposed |
| 0006 | Skills only in v0.1; no hooks or MCP servers | superseded by 0017 |
| 0007 | List book-derived rule skills as a pinned, optional plugin | proposed |
| 0008 | Suggest model step-downs; never set or suggest a larger model | proposed |
| 0009 | Activate from ordinary prompts, with a gate and a visible tag | proposed |
| 0010 | Draft-first interviews with default domain research | superseded by 0020 |
| 0011 | Documents in English, conversation in the user's language | accepted |
| 0012 | One reply per phase; drafts until no open question remains | proposed |
| 0013 | Ship a secret-guard hook | proposed |
| 0014 | A free-tier MVP path | proposed |
| 0015 | Secret guard v2 | proposed |
| 0016 | Ship read-only analysis scripts | proposed |
| 0017 | Allow narrow local executables; no MCP servers, no network | proposed |
| 0018 | Backend REST+SQL pack, feature contracts and implement skill | proposed |
| 0019 | Organize stack packs by archetype and add shared data-modeling rules | proposed |
| 0020 | A small core plugin, a build add-on, and a one-pass kickoff | proposed |

## Open Questions

- [ ] Should `context-sync` have a non-interactive CI mode? (raised in architecture, 2026-11-30)
- [ ] Plugin evals (`claude plugin eval`) for scripted interviews (raised in architecture, 2026-11-30)
