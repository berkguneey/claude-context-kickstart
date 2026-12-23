# Live end-to-end test

Runs the real plugin against a real model in an empty folder and scores the result.
It costs money (a full run was about 2 dollars) and needs an authenticated `claude`.

```bash
mkdir /tmp/kickstart-trial && export KICKSTART_E2E_DIR=/tmp/kickstart-trial
scripts/e2e/run-turn.sh 1 "I want to build a campaign management app ..."   # no slash command
scripts/e2e/run-turn.sh 2 "write"                                          # answer what it asks
scripts/e2e/scorecard.py "$KICKSTART_E2E_DIR"
```

- Write the first prompt the way a user would, without naming a skill: automatic
  activation is part of what is tested.
- Answer each question yourself with the recommended option, or with a short
  realistic answer. Headless runs have no picker, so options arrive as a lettered
  list.
- `scorecard.py` checks the documents (English, line budgets, no `confirmed` with
  open questions, derived open-question count, research dossiers) and the
  conversation (receipts, tag, no research unless asked, number of replies).
  WARN is below target, FAIL is a broken promise.

Your own hooks and plugins can steer a run. To leave them out, set
`KICKSTART_E2E_ARGS="--setting-sources project,local --strict-mcp-config"`.

The plugin under test is this checkout (`--plugin-dir`), so it works before a change
is merged. It does not test installation from the marketplace.
