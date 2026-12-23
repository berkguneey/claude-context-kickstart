# Trigger evals

Do the skills start from ordinary prompts, and stay out of the way otherwise?
Each case sends a prompt that does not name a skill and checks, with a free
`tool_used` grader, whether a kickstart skill was invoked. Positive cases expect
one of the listed skills; negative cases (`bug-fix`, `rename-variable`, `supabase-question`,
`git-question`) expect none.

```bash
cd plugins/kickstart
claude plugin eval . --runs 1 --ablation none   # cheap first pass
claude plugin eval .                            # 3 runs per arm, with and without the plugin
```

First measurement, 2026-12-01 (`--runs 1 --ablation none`): 12 of 12 passed, $1.10. One run per
case and no no-plugin baseline arm, so it says little about variance. The `implement-slice` case
was added after that measurement and has not been run yet. If a positive case fails, adjust the skill's description and run again; if a negative case fails, make
the description more specific.

That measurement predates 0.3.0. Since then `record-mistake` was added, `implement-slice` and
`mvp-free-tier` moved to `plugins/kickstart-build/evals/`, and nothing has been run again.
