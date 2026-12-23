# Contributing

Thanks for helping. The most valuable contributions right now are reports from
real interview sessions: what Claude asked, where it guessed, where it wrote
without confirmation, and where a question was missing.

## Ground rules

- The `Interview rules (binding)` block in every `SKILL.md` is the product. A change that weakens them (guessing, presenting a
  proposal as a decision, writing without confirmation, overwriting files) will not be merged.
- Every `SKILL.md` stays under 500 lines and carries the same two binding blocks;
  change all of them together. Put detail in the skill's `references/`.
- `plugins/kickstart` is the core and `plugins/kickstart-build` the add-on. A file both
  need is copied, and `scripts/validate` fails when the copies differ.
- The validator also enforces size budgets for what `kickoff` reads and for the
  core skill descriptions.
- Descriptions are trigger-oriented: say what the skill does and when to use it,
  with the phrases a user would actually type. No angle brackets in them.
- All documents are in English; only `README.tr.md` is Turkish. `scripts/validate`
  fails on Turkish letters elsewhere (ADR 0011).
- No invented numbers, claims or benchmarks in docs.
- No secrets, personal data or machine-specific paths.

## Setup

```bash
python3 scripts/validate          # repository checks
python3 scripts/validate --cli    # also runs claude plugin validate --strict
```

`pip install pyyaml` is optional; without it the validator uses a small parser.

After changing instructions, run the live scorecard (`scripts/e2e/README.md`; it
costs about 2 dollars) and say in the pull request what it showed.

Try the plugin locally:

```bash
claude --plugin-dir ./plugins/kickstart --plugin-dir ./plugins/kickstart-build
```

Edits to skills take effect at the next session start or with `/reload-plugins`.

## Adding a stack pack

1. Copy `plugins/kickstart/stacks/base.md`.
2. Keep every section heading; `scripts/validate` checks them.
3. Write prompts and checklists, not facts about the user's project. Defaults you
   recommend need a reason that can be stated from the project's own answers.
4. Version-specific property names and settings: either leave them out or tell
   the skill to ask which version the user runs.
5. Add a `Detect` section with brownfield signals.
6. Mention the pack in `kickoff`'s pack selection only if it needs custom
   detection; otherwise it is discovered by listing `stacks/`.

## Changing a skill

- Run the skill in a real session before and after, and describe the difference
  in the pull request.
- If you change a skill's `description`, run the trigger evals from
  `plugins/kickstart` (`claude plugin eval . --runs 1 --ablation none` for a
  cheap pass) and say in the pull request what passed. Positive cases must start
  the skill, negative cases must not.
- If you change what a skill writes, update the template, the example under
  `examples/order-service-kafka/`, and `CHANGELOG.md`.

## Updating the pinned `engineering-rules` source

The marketplace lists a third-party repository at one commit (ADR 0007). To
move the pin:

1. Compare the old and new commit on GitHub and read every changed file. Skills
   are instructions Claude follows, so an upstream change is a change to
   behaviour.
2. Check the new tree has no scripts, hooks or manifests you did not expect.
3. Replace `sha` in `.claude-plugin/marketplace.json` with the full 40-character
   commit hash, and update the skill list if directories were added or renamed.
4. Run `python3 scripts/validate --cli`, then install from the local marketplace
   in a throwaway `HOME` and check `claude plugin details engineering-rules`.
5. Note the new commit in `CHANGELOG.md`.

## Releasing a change to users

`plugin.json` pins `version`, and Claude Code keeps every user on the cached copy
of a pinned version until the string changes, however many commits are pushed.
So any change users should receive needs two edits in the same pull request:
bump `version` in both plugins' `.claude-plugin/plugin.json`, and give the
top entry of `CHANGELOG.md` the same version. `scripts/validate` fails if they
differ. Users then run `claude plugin update kickstart@context-kickstart` and
restart their session.

## Commits and pull requests

- Conventional Commits (`feat`, `fix`, `docs`, `test`, `chore`, `refactor`).
- One logical change per pull request. CI must pass.
- Explain the why in the description, and what you verified and what you could
  not.

## ADRs in this repository

Decisions about the plugin itself are recorded in `docs/adr/` using the plugin's
own format. Supersede, never edit.
