# Architecture decision records

Decisions about the plugin itself, in the plugin's own format. ADRs are never
edited after acceptance; a changed decision is a new ADR that supersedes the old
one. Records marked proposed await maintainer review.

- [0001](0001-elicitation-first-interview-rules.md): Every skill follows the same interview rules (accepted)
- [0002](0002-templates-and-stacks-inside-the-plugin-directory.md): Templates and stacks inside the plugin directory (proposed)
- [0003](0003-import-only-short-docs-from-claude-md.md): Import only short docs from CLAUDE.md (proposed)
- [0004](0004-adrs-immutable-except-status-line.md): ADRs immutable except the status line (superseded by 0011)
- [0005](0005-repository-name-claude-context-kickstart.md): Repository named claude-context-kickstart (proposed)
- [0006](0006-skills-only-in-v0-1.md): Skills only in v0.1 (superseded by 0017)
- [0007](0007-list-book-derived-rule-skills-pinned-not-vendored.md): List book-derived rule skills as a pinned, optional plugin (proposed)
- [0008](0008-suggest-model-step-downs-never-set-a-model.md): Suggest model step-downs; never set or suggest a larger model (proposed)
- [0009](0009-automatic-activation-with-a-gate-and-a-visible-tag.md): Activate from ordinary prompts, with a gate and a visible tag (proposed)
- [0010](0010-draft-first-interviews-with-opt-in-domain-research.md): Draft-first interviews with default domain research (superseded by 0020)
- [0011](0011-documents-in-english-conversation-in-the-users-language.md): Documents in English, conversation in the user's language (accepted, supersedes 0004)
- [0012](0012-one-reply-per-phase-and-draft-by-default.md): One reply per phase; documents are drafts until no open question remains (proposed)
- [0013](0013-ship-a-secret-guard-hook.md): Ship a secret-guard hook (proposed)
- [0014](0014-free-tier-mvp-path.md): A free-tier MVP path (proposed)
- [0015](0015-secret-guard-v2.md): Secret guard v2 (proposed)
- [0016](0016-ship-read-only-analysis-scripts.md): Ship read-only analysis scripts (proposed)
- [0017](0017-executables-narrow-exception-no-mcp.md): Allow narrow local executables; keep MCP servers and network access out (proposed, supersedes 0006)
- [0018](0018-backend-rest-sql-contracts-and-implement-skill.md): Backend REST+SQL pack, feature contracts and implement skill (proposed)
- [0019](0019-archetype-stack-packs-and-data-modeling-reference.md): Organize stack packs by archetype and add shared data-modeling rules (proposed)
- [0020](0020-core-and-build-add-on-one-pass-kickoff.md): A small core plugin, a build add-on, and a one-pass kickoff (proposed, supersedes 0010)
