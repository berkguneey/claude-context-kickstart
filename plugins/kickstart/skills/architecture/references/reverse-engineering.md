# Reverse-engineering pass (brownfield)

Goal: produce a list of hypotheses about the existing structure, each with
evidence, for the user to confirm. Read-only. Respect the survey budget in
the `kickoff` skill's `references/brownfield-survey.md`.

## Steps

0. **Start from the inventory** (`kickoff` already ran `scripts/inventory.py`; run it if you were
   called alone). Its modules, stores, messaging and clients are the starting hypotheses; the steps
   below confirm and extend them, they do not redo the scan.

1. **Containers**: find deployables. Look for `Dockerfile`, `docker-compose*`,
   Helm charts, k8s manifests, multi-module build files, `main` entry points.
   One entry point is one container candidate.
2. **Data stores**: grep configuration for JDBC URLs, driver dependencies,
   Mongo/Redis/Cassandra clients, migration directories (`db/migration`,
   `migrations/`). The store type comes from config and dependencies, the
   ownership from which module reads and writes it.
3. **Integrations**: HTTP client beans or SDKs, OpenAPI client generation, base
   URLs in configuration, webhook handlers.
4. **Messaging**: broker config, topic and queue names in configuration and
   annotations, producer and consumer classes, AsyncAPI files.
5. **Boundaries**: top-level packages or modules. Treat package names as
   candidate bounded contexts, never as proof.
6. **Cross-cutting**: security config, observability dependencies (tracing,
   metrics), config sources, feature flags.
7. **Decisions already embedded**: store choice, messaging style, framework,
   delivery guarantee. Each is an ADR candidate to be recorded retroactively.

## Reporting

Present at most 15 findings grouped by the sections of ARCHITECTURE.md. Each
line has the shape:

```text
- Container: order-service, Spring Boot app (inferred: pom.xml, src/main/java/.../OrderApplication.java)
```

Ask the user, one group at a time, to confirm, correct or mark unknown. Do not
ask about each line separately unless the group is small.

## Never

- Never conclude that code is dead or a service is deprecated from the lack of
  recent commits.
- Never read environment files or secrets to find endpoints. Ask instead.
- Never write to existing files. Output is only the new docs.
