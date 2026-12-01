# Brownfield survey checklist

Read-only, bounded. Stop after the budget below; the survey exists to make the
interview faster, not to replace it.

## Budget

- At most 40 file reads and 10 searches.
- Prefer manifests, entry points and configuration over deep source reading.
- Never read `.env*`, key files, or anything under `secrets/`. If you see one,
  do not open it and do not mention its contents.

## Checklist

| Area | Look at | Feeds |
| :- | :- | :- |
| Identity | `README*`, manifest `name`/`description` | discover |
| Languages and build | manifests, `Makefile`, `package.json` scripts, Gradle/Maven | claude-md, architecture |
| Entry points | `main`, `Application`, `index`, `src/main`, `cmd/` | architecture |
| Layout | directory tree, two levels | architecture |
| Data stores | docker-compose, `application*.yml`, ORM config, migrations folder | architecture, constraints |
| Messaging | broker config, topic names, event classes, AsyncAPI files | architecture (stack pack) |
| External APIs | HTTP client configs, OpenAPI files, SDK dependencies | architecture |
| Delivery | CI files, `Dockerfile`, Helm/Terraform/k8s manifests | constraints |
| Tests | test directories, framework, how they are run | claude-md |
| Existing decisions | `docs/adr/`, `docs/decisions/`, ARCHITECTURE files | adr |
| Activity | `git log --oneline -n 20` | discover (what is being built now) |

## Output of the survey

Present at most 12 bullets, each with its evidence:

```text
- Java 21 / Spring Boot 3.3 service (inferred: pom.xml)
- Publishes to Kafka topics orders.* (inferred: src/main/resources/application.yml)
- Tests run with `mvn verify` (inferred: .github/workflows/ci.yml, unverified)
```

Then ask the user which bullets are wrong. Everything the user does not
correct stays marked `(inferred: ...)` until a phase confirms it.

## Not knowable from code

Say these out loud instead of guessing: who the users are, why the system
exists, what is out of scope, deadlines, budget, compliance obligations, and the
reasons behind past decisions.
