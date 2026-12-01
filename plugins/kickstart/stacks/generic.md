# Stack pack: generic

Technology-neutral decision prompts. Use when no specific pack fits. Everything
here is a question to ask or a thing to check, not a fact about the project.

Section names are a contract with the skills: `Detect`, `Discover`,
`Constraints add-ons`, `Questions`, `ADR seeds`, `Architecture sections`,
`Spec prompts`, `Verify`, `Drift signals`, `CLAUDE.md conventions`.

## Detect

Always applicable as the fallback.

## Discover

No additions.

## Constraints add-ons

1. Which environments exist and how does a change reach production?
2. What is the rollback story for a bad release?
3. Is there an on-call rotation, and who is paged for what?

## Questions

These are the source of defaults for the architecture proposal. Propose them as
`(default)` items and ask at most the three with the highest cost of reversal.

1. **Shape**: one deployable (modular monolith) or several?
   Recommend one deployable unless a constraint (independent scaling,
   separate teams, different runtimes) names a reason to split. State that
   reason in the rationale.
2. **Primary data store**: relational, document, key-value, or other? Ask for
   the access patterns first and recommend from them.
3. **Synchronous vs asynchronous**: which interactions must the caller wait for?
   Everything else is a candidate for asynchronous handling.
4. **API style** at the boundary: REST, gRPC, GraphQL, messaging. Ask who the
   consumers are before recommending.
5. **Consistency**: where is eventual consistency acceptable, and what does the
   user see in the meantime?
6. **Failure**: what happens when each critical dependency is down?
7. **Authentication and authorisation**: mechanism and who enforces it.
8. **Observability**: logs, metrics, traces. What would you look at first when
   paged?

## ADR seeds

Candidates to offer as ADRs when settled: deployable shape; primary data store;
API style; authentication mechanism; messaging approach; deployment platform.

## Architecture sections

No additions beyond the template.

## Spec prompts

Edge-case checklist for specs:

- Empty, maximum and malformed input.
- The same request twice.
- A dependency that is slow or down.
- Two users acting on the same entity at once.
- A user without permission.
- Partial failure midway through a multi-step operation.
- Data that predates the feature (migration of existing records).

## Verify

What an integration test needs here: a real instance of each data store the
feature touches (a container is fine) and a stub for each external system.
Ask what the project already uses; do not choose a framework.

## Drift signals

None beyond the generic signals in the `context-sync` skill.

## CLAUDE.md conventions

Ask for: how to run the full test suite, how to run a single test, formatter
and linter commands, branch and commit conventions, and generated or vendored
directories that must not be edited.
