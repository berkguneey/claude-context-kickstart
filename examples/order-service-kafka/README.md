# Example: order-service-kafka (fictional)

**Everything in this directory is fictional.** Fernhill Market, its team, its
numbers and its decisions were invented to show what the `kickstart` skills
produce for a Java, Spring and Kafka service. Do not copy the decisions; they
are examples of the shape, not advice.

## What is here

| Path | Produced by |
| :- | :- |
| `docs/context/PRODUCT.md` | `/kickstart:discover` |
| `docs/context/CONSTRAINTS.md` | `/kickstart:constraints` |
| `docs/context/ARCHITECTURE.md` | `/kickstart:architecture` (stack pack `java-spring-kafka`) |
| `docs/context/.kickstart.json` | `/kickstart:kickoff` state file |
| `docs/adr/0001` to `0006` | `/kickstart:adr`, including one supersession (0003 replaced by 0006) |
| `docs/specs/001-place-order.md` and `.plan.md` | `/kickstart:spec`, `/kickstart:plan` |
| `docs/asyncapi/order-service.yaml` | contract named in ADR 0005 |
| `CLAUDE.md` | `/kickstart:claude-md` |
| `context-sync-report.md` | what `/kickstart:context-sync` prints |

## How it was made

This example was written to the shape of the templates in
`plugins/kickstart/templates/` and checked by `scripts/validate`, which enforces
the front matter, line budgets, ADR supersession chain, acceptance criteria
format and plan coverage. It was not produced by a live interview. For output
of a real run on a real repository, see `docs/context/` at the root of this
repository.

## Things worth noticing

- Open Questions are real gaps, not filler: the availability target and data
  residency are unknown and stay unknown.
- `CLAUDE.md` imports only `PRODUCT.md` and `CONSTRAINTS.md`; architecture, ADRs
  and specs are plain paths read on demand.
- ADR 0003 was never edited except for its status line; ADR 0006 explains why it
  was replaced.
- Every acceptance criterion in the spec appears in a slice of the plan.
