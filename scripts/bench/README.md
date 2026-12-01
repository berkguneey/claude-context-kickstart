# Brownfield benchmark corpus

A small, repeatable way to measure how well an inventory of an existing codebase matches
what is really there. It does not call a model and costs nothing to run. It scores
`plugins/kickstart/scripts/inventory.py`.

## What is here

| File | Purpose |
| :- | :- |
| `corpus.json` | three public repositories, each pinned by full commit SHA, with licence |
| `ground-truth/<repo>.json` | what is really in each repository, written by hand |
| `score_inventory.py` | precision and recall per category for an inventory file |
| `../test_bench.py` | unit tests for the scorer and checks on the corpus files |

| Repository | Shape | Licence |
| :- | :- | :- |
| `spring-projects/spring-petclinic` | single-module Spring Boot (Maven and Gradle) | Apache-2.0 |
| `spring-petclinic/spring-petclinic-microservices` | eight deployables and a parent pom | Apache-2.0 |
| `miguelgrinberg/microblog` | Python and Flask, so the `generic` pack is not Java-only | MIT |
| `garystafford/storefront-demo-orders` | **holdout**: Spring Boot, Gradle, Kafka and MongoDB | Apache-2.0 |

## Get the repositories

Clone into a temporary folder, never inside this repository, and never commit a clone:

```bash
mkdir -p "$TMPDIR/kickstart-corpus" && cd "$TMPDIR/kickstart-corpus"
git clone https://github.com/spring-projects/spring-petclinic.git
git -C spring-petclinic checkout 6b2ad3e46f086bcafdb102314a605e837f582e1e
```

The other commits are in `corpus.json`. (A pinned commit can disappear if an upstream
rewrites history; then the entry has to be re-pinned and its ground truth re-checked.)

## Score an inventory

```bash
python3 scripts/bench/score_inventory.py inventory.json scripts/bench/ground-truth/spring-petclinic.json
```

`inventory.json` is the output of `inventory.py` (`references/inventory-schema.md`): `modules`, `endpoints`, `messaging`,
`stores`, `http_clients`, `tests`. Items are compared as sets, so order and `evidence` do not
matter. Path parameters are normalised (`{id}`, `<int:id>`, `:id` and `*` are the same), methods
are case-insensitive. An inventory `http_clients` item is matched on its `target` (service or
host name), or on `name` when there is no `target`. Precision and recall are `n/a`, not 0 or 1,
when the denominator is empty.

## Results (2026-12-01, `inventory.py` at the commit that introduced it)

```bash
python3 plugins/kickstart/scripts/inventory.py --root <clone> > inventory.json
python3 scripts/bench/score_inventory.py inventory.json scripts/bench/ground-truth/<repo>.json
```

Every category that has anything to find scored precision 1.00 and recall 1.00 on all four
repositories (modules 1, 9, 1 and 1 items; endpoints 17, 16, 35 and 3; stores 3, 8, 4 and 1; clients
3 and 1; tests 1, 6 and 1; messaging 3). **Do not read this as accuracy.** What happened on the way:

- The extractors were developed while looking at the first three repositories, so those scores say
  the extractors work on code they were built for.
- The fourth repository was the holdout. Its ground truth was written before the inventory was run.
  The first run scored endpoints, stores and modules 1.00, and **messaging 0.00 precision and 0.00
  recall**: the topics sit behind `${...}` placeholders and one is passed through a variable. The
  extractor was then taught to resolve topic placeholders and `@Value` topics passed to `.send(...)`,
  after which messaging scored 1.00. That repository is therefore no longer a clean holdout for
  messaging, and messaging is covered by one repository and three items.
- Comparing the first inventory with the ground truth also found a mistake in the ground truth:
  `microblog` lists `psycopg2-binary`, so `postgresql` is a declared store and was added.
- A loose HTTP-client pattern (the word "requests", a `fetch(` method call) produced one false
  positive each in the first runs; both were tightened.
- Run time was 0.03 to 0.05 seconds per repository (the largest is 8.6 MB).

## Limits of this corpus

- **The ground truth was written by one person, by reading the sources.** Counts were
  cross-checked with grep (17, 16, 35 and 3 endpoints), but a human reading can still be wrong.
- **Only one repository has messaging** (Kafka, three topics), and it was used to fix the extractor.
  JMS, RabbitMQ and stream bindings are covered by unit tests, not by a real repository.
- Spring Cloud Gateway routes, Spring AI calls and datasource URLs that live in an external
  configuration repository are listed under `notes` in the ground truth and are not scored.
- Four repositories are a smoke test for extraction, not a statistic about real systems.
  Numbers from this corpus are reported as such and are never presented as a general accuracy.
