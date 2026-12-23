# claude-context-kickstart

A Claude Code plugin (`kickstart`) that interviews developers and writes project
context docs. Markdown and JSON, plus one Python validation script.

@docs/context/PRODUCT.md
@docs/context/CONSTRAINTS.md

## Commands

- Repository checks: `python3 scripts/validate`
- Checks plus Claude Code's own validator: `python3 scripts/validate --cli`
- Validate manifests only: `claude plugin validate . --strict`, then the same for `./plugins/kickstart` and `./plugins/kickstart-build`
- Load both plugins for one session: `claude --plugin-dir ./plugins/kickstart --plugin-dir ./plugins/kickstart-build` (unverified)

## Conventions

- Two plugins (ADR 0020): `kickstart` is the core, `kickstart-build` the add-on.
  A file both need is copied; change both copies.
- `Interview rules (binding)` and `Presence (binding)` are the same in every skill
  apart from the skill name and gate question; change all. The validator checks it.
- Both sections stay near the top of each skill: compaction keeps only the start
  of an invoked skill.
- Skills reference shared files through the plugin-root variable; only files
  inside that plugin's own directory exist after install (ADR 0002).
- Templates use double-curly-brace placeholders and are the only files allowed
  to contain them; the validator fails on leftovers elsewhere.
- Date in docs and ADRs comes from `date -u +%F`.
- Commit messages follow Conventional Commits.

## Do

- Keep every `SKILL.md` under 500 lines; move detail to the skill's `references/`.
- Update the template, `examples/order-service-kafka/` and `CHANGELOG.md` when a
  skill's output changes.
- Write descriptions with trigger phrases a user would type, no angle brackets.

## Don't

- Don't edit an accepted ADR; add a new one that supersedes it (ADR 0011).
- Don't add MCP servers, network access, a `SessionStart` hook or any new hook or
  script without a new ADR (ADR 0017); the shipped hooks live in `plugins/kickstart/hooks/`.
- Don't raise the size budgets in `scripts/validate` to make a change fit; cut text.
- Don't name the plugin with a `claude-` prefix; `claude plugin validate` rejects it.
- Don't put a `CLAUDE.md` at the plugin root; it is not loaded and the validator warns.
- Don't state numbers or comparisons in docs without a way to check them.
- Don't commit, push or create the GitHub repository on the maintainer's behalf.

## Context map (read when relevant, not imported)

- `docs/context/ARCHITECTURE.md`: before changing how skills, templates and stacks fit together.
- `docs/adr/`: before reversing a past decision.
- `plugins/kickstart/references/review-and-write.md`: before touching any skill's questions.
- `examples/order-service-kafka/`: the expected shape of generated output.

## Keeping docs current

Run `/kickstart:context-sync` at the end of every feature.
