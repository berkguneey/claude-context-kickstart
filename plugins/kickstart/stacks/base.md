# Base fallback: stack-neutral questions

Internal fallback used when none of the five archetype packs (`backend-rest-sql`,
`event-driven`, `frontend-web`, `mobile-app`, `fullstack-mvp`) fits — for
example CLI tools, libraries, SDKs, data pipelines, desktop apps or embedded
systems. Everything here is a question to ask or a thing to check, not a fact
about the project.

Section names are a contract with the skills: `Detect`, `Discover`,
`Constraints add-ons`, `Questions`, `ADR seeds`, `Architecture sections`,
`Spec prompts`, `Verify`, `Drift signals`, `CLAUDE.md conventions`.

## Detect

Internal fallback only; never selected when a specific archetype pack fits.

## Discover

No additions.

## Constraints add-ons

1. Which environments or distribution channels exist, and how does a release
   reach users?
2. What is the rollback or backward-compatibility story for a bad release?
3. Who maintains or operates it once shipped?

## Questions

These are the source of defaults for the architecture proposal. Propose them as
`(default)` items and ask at most the three with the highest cost of reversal.

1. **Shape**: one deployable/package or several? Recommend one unless a
   constraint (independent scaling, separate teams, different runtimes) names a
   reason to split.
2. **Primary data store (if any)**: relational, document, key-value, embedded,
   or stateless? If relational SQL, apply
   `${CLAUDE_PLUGIN_ROOT}/references/data-modeling.md`.
3. **Public interface and compatibility**: CLI flags, library API, HTTP/gRPC,
   or file formats; versioning and deprecation policy.
4. **Synchronous vs asynchronous**: which interactions must the caller wait for?
5. **Consistency and failure**: what happens when a critical dependency or I/O
   operation fails partway through?
6. **Authentication, authorisation and secrets**: mechanism, boundary, and where
   credentials live.
7. **Observability**: logs, metrics, traces or exit codes. What would you check
   first when something breaks?

## ADR seeds

Candidates to offer as ADRs when settled: deployable/package shape; primary
data store; public interface and versioning; authentication mechanism; failure
handling; distribution/deployment platform.

## Architecture sections

No additions beyond the template.

## Spec prompts

Edge-case checklist for specs:

- Empty, maximum and malformed input.
- The same operation or request run twice (idempotency).
- A dependency or I/O target that is slow or unavailable.
- Concurrent execution on the same entity or resource.
- Caller without permission.
- Partial failure midway through a multi-step operation.
- Existing data or configuration that predates the feature.

## Verify

What integration tests need here: a real instance of each store or runtime
boundary the feature touches and a stub for each external system. Ask what the
project already uses; do not choose a framework.

## Drift signals

None beyond the generic signals in the `context-sync` skill.

## CLAUDE.md conventions

Ask for: how to run the full test suite, how to run a single test, formatter
and linter commands, branch and commit conventions, and generated or vendored
directories that must not be edited.
