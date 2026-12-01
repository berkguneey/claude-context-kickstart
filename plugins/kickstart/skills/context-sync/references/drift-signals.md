# Drift signals

Globs in `covers` catch "a file the doc describes changed". Signals catch
"something the doc should mention appeared or vanished". Check each signal on
the diff between the baseline and HEAD.

## Generic signals

| Signal | How to detect | Likely doc | Drift type |
| :- | :- | :- | :- |
| New or removed dependency | diff of manifests (`pom.xml`, `build.gradle*`, `package.json`, `go.mod`, `pyproject.toml`) | ARCHITECTURE (integrations, stores), CONSTRAINTS (mandates) | missing / stale |
| New deployable | new `Dockerfile`, module with an entry point, new compose service | ARCHITECTURE (containers) | missing |
| Removed deployable | deleted `Dockerfile` or module | ARCHITECTURE | stale |
| New data store or migration | new migration file, new datasource config | ARCHITECTURE (stores) | missing |
| New external endpoint | new controller/route, OpenAPI diff | ARCHITECTURE (integrations), spec contract section | missing |
| New configuration or env var | diff of config files, `.env.example` | CLAUDE.md (commands/setup), CONSTRAINTS | missing |
| Changed build, test or run command | diff of scripts, CI workflow, Makefile | CLAUDE.md | stale |
| New CI deployment target | CI diff | CONSTRAINTS (deployment) | stale |
| Renamed or moved module | `git diff --name-status` with `R` entries | every doc whose `covers` mention the old path | stale |
| New ADR-worthy change | change of store type, messaging style, framework, auth mechanism | ADRs | decision |
| Spec implemented | commits referencing the spec number or its `AC-n`; code for each criterion | spec status | stale |
| Out-of-scope work shipped | change that PRODUCT.md lists as a non-goal | PRODUCT.md | contradiction (ask) |

## How to word findings

- State the evidence first: path, commit, or diff hunk.
- Say what the document currently claims, quoted.
- Say what you believe is true now and how sure you are.
- For `contradiction` and `decision`, always phrase the resolution as a
  question: the code may be wrong, not the document.

## False positives to expect

- Test-only dependencies. Mention only when the doc lists testing tools.
- Formatting-only diffs. Skip when the diff is whitespace.
- Generated code directories. Skip paths listed under generated or build output.
- Renames that keep behaviour. Patch paths, do not rewrite prose.

State false positives explicitly in the report when you dismiss a candidate, one
line each, so the developer can disagree.

## Stack pack signals

Each pack has a `Drift signals` section with technology-specific checks (for
example new Kafka topics, changed schema compatibility mode, new outbox
tables). Run those after the generic ones.
