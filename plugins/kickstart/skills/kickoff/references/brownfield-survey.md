# Brownfield survey checklist

Read-only, bounded. Stop after the budget below; the survey exists to make the
interview faster, not to replace it.

## Inventory first

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py --fingerprints` (one command per Bash call).
Its output answers modules, entry points, endpoints, messaging, data stores, HTTP clients, tests,
migrations, delivery and style with evidence, so reading time goes to what a script cannot tell:
responsibilities, patterns, and anything the inventory reports in `skipped`. It is evidence, not a
verdict: every list means "found", never "complete", and a regex can miss a framework it does not know.

## Budget

- Read budget: **20 reads plus 10 for each deployable module**, and at most **100 reads** for the whole
  survey, plus 10 searches. The caps are the author's judgment and are not measured; state the budget
  used in the summary so the user can see it. Raise it only if the user asks.
- Prefer manifests, entry points and configuration over deep source reading.
- Never read `.env*`, key files, or anything under `secrets/`. If you see one,
  do not open it and do not mention its contents.

## Reuse (`docs/context/.survey.json`)

Compare each module's `fingerprint` (a hash of its files' names and contents) with the fresh one.
Same fingerprint: keep its saved notes, read nothing. Different or new: read it. A module that
disappeared is reported, not silently dropped. The fingerprint covers uncommitted edits too, so the
cache never serves a stale module.

## Subagents for large repositories

With more than four deployable modules, dispatch one read-only subagent (Agent tool, `Explore`) per
group of at most three modules, in parallel. Give each a bounded brief: its slice of the inventory,
the questions to answer (entry points, responsibilities, notable patterns), the output format (at
most five bullets, each ending `(inferred: <path>)`), and "never read secret files; read, do not
change anything". Treat what they return as hypotheses like any other survey output. If the Agent tool
is not available, read the modules one after another within the same budget.

## Checklist

| Area | Look at | Feeds |
| :- | :- | :- |
| Identity | `README*`, manifest `name`/`description` | PRODUCT |
| Languages and build | manifests, `Makefile`, `package.json` scripts, Gradle/Maven | CLAUDE.md |
| Entry points | `main`, `Application`, `index`, `src/main`, `cmd/` | ADRs, ARCHITECTURE |
| Layout | directory tree, two levels | ADRs, ARCHITECTURE |
| Data stores | docker-compose, `application*.yml`, ORM config, migrations folder | CONSTRAINTS |
| Messaging | broker config, topic names, event classes, AsyncAPI files | ADRs, drift |
| External APIs | HTTP client configs, OpenAPI files, SDK dependencies | ADRs, ARCHITECTURE |
| Delivery | CI files, `Dockerfile`, Helm/Terraform/k8s manifests | CONSTRAINTS |
| Tests | test directories, framework, how they are run | CLAUDE.md |
| Existing decisions | `docs/adr/`, `docs/decisions/`, ARCHITECTURE files | ADRs |
| Activity | `git log --oneline -n 20` | PRODUCT (what is being built now) |

## Output of the survey

At most eight assumptions, each with its evidence and what goes wrong if it is
false (Step 3 of the skill). The full notes, at most five per module, go to
`docs/context/.survey.json` with the first write:

```text
- Tests run with `mvn verify` (inferred: .github/workflows/ci.yml, unverified)
```

## Not knowable from code

Say these out loud instead of guessing: who the users are, why the system
exists, what is out of scope, deadlines, budget, compliance obligations, and the
reasons behind past decisions.
