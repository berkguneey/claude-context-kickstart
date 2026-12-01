# Trigger evals

Do the skills start from ordinary prompts, and stay out of the way otherwise?
Each case sends a prompt that does not name a skill and checks, with a free
`tool_used` grader, whether a kickstart skill was invoked. Positive cases expect
one of the listed skills; negative cases (`bug-fix`, `rename-variable`,
`git-question`) expect none.

```bash
cd plugins/kickstart
claude plugin eval . --runs 1 --ablation none   # cheap first pass
claude plugin eval .                            # 3 runs per arm, with and without the plugin
```

These cases have been written but not run yet. The first run is the first
measurement. If a positive case
fails, adjust the skill's description and run again; if a negative case fails, make
the description more specific.
