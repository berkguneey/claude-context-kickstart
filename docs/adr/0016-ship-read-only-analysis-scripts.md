---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0016. Ship read-only analysis scripts

## Context and problem statement

Brownfield mode asks the model to survey a repository with a fixed budget of reads and searches.
The result depends on what the model happens to open, so two runs on the same repository differ, and
a multi-module system is read shallowly. A script can list modules, endpoints, topics, stores and
clients the same way every time and give the model evidence to build on. ADR 0006 banned
executables in the plugin, ADR 0013 and 0015 made a narrow exception for hooks. This is another one.

## Decision drivers

1. The same repository should give the same inventory, run after run.
2. The script reads a user's code, so it must not leak values, escape the repository or run anything.
3. Anything that ships needs a test for the way it could go wrong, not only the happy path.

## Considered options

- Keep the model-only survey. Good: nothing executes. Bad: variable and shallow on large repositories.
- A read-only script (`scripts/inventory.py`) whose JSON the skills use. Good: repeatable, measurable
  against a ground truth. Bad: it runs on the user's machine and needs a permission.

## Decision outcome

Chosen: ship **read-only analysis scripts** under `plugins/kickstart/scripts/`, the first being
`inventory.py` (later ones for risky areas and drift get their own mention here). Constraints for
every such script: Python standard library only; no network; no writes; never executes a build tool
or anything from the repository; reads only files under the root (symlinks skipped, real paths
checked); skips secret files by the same rule as the secret guard; never prints configuration
values (key names and URL schemes only); size, file-count and time limits, with what was skipped
reported in the output. The model treats its output as evidence, tagged `(inferred: <path>)`, and the
user still confirms. Accuracy is measured on `scripts/bench`, and a number is quoted only from there.

## Consequences

- Easier: repeatable brownfield surveys and a way to see when an extractor regresses.
- Harder: another executable to maintain; extractors are regex-based and miss what they do not
  know, so the output says "found", never "complete".
- Must now be true: abuse tests (planted secrets, symlink escape, oversized files, time limit) pass,
  and the README says what the script reads.

## Links

- Extends ADR 0013 and 0015 (the other exceptions to ADR 0006).
- `plugins/kickstart/scripts/inventory.py`, `scripts/test_inventory.py`, `scripts/bench/`.
