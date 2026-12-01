# Baseline: version 0.1.0

Recorded 2026-12-01 on commit `d4a4302`, Claude Code 2.1.332, Python 3.14. Counts and
failures only. This is the starting point for `docs/plans/` work; nothing was changed
before these runs.

| Check | Result |
| :- | :- |
| `python3 scripts/validate` | 0 errors, 0 warnings, 103 markdown files, 10 skills |
| `python3 scripts/test_secret_guard.py` (run directly) | 51 cases, 0 failures |
| `python3 scripts/test_receipt.py` (run directly) | 11 cases, 0 failures |
| `python3 -m unittest discover -s scripts -p "test_*.py"` | **FAILED (errors=2)** |
| `claude plugin validate . --strict` | passed |
| `claude plugin validate ./plugins/kickstart --strict` | passed |
| `claude plugin eval . --runs 1 --ablation none` | 10 of 10 cases scored 1.00, 1 run each, 76 s, $0.89 |

## Failures

- **unittest discovery cannot import the two hook tests.** `test_secret_guard.py` and
  `test_receipt.py` are plain scripts: they run their cases at import time and call
  `sys.exit`, so `unittest` reports `ImportError: Failed to import test module` for both
  (`Ran 2 tests ... FAILED (errors=2)`). Run directly they pass. CI runs them directly, so
  it is green. Fix: give each a `main()` behind `if __name__ == "__main__"` and wrap the
  cases in `unittest.TestCase`, so both commands work. **Fixed afterwards in M0:** both tests are now `unittest` classes and
  `python3 -m unittest discover -s scripts -p "test_*.py"` runs 18 tests, all passing; CI uses it.

## Trigger evals

First measurement of the ten cases (the evals README said they had not been run). Seven
positive cases started a kickstart skill and the three negative cases (`bug-fix`,
`git-question`, `rename-variable`) did not. Limits of this number:

- One run per case and no baseline arm (`--ablation none`), so it says nothing about
  variance or about what Claude does without the plugin.
- The graders check that the invoked skill name matches the expected set, not that the
  interview that follows is any good.
- The prompts are the ones written together with the skill descriptions, so they favour the
  wording the descriptions already use.
