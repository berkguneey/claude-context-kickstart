# Brownfield benchmark corpus

A small, repeatable way to measure how well an inventory of an existing codebase matches
what is really there. It does not call a model and costs nothing to run. The inventory
script that it will score (`WP1.1` in `docs/plans/`) does not exist yet; today the scorer
and the ground truth are ready and tested.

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

## Get the repositories

Clone into a temporary folder, never inside this repository, and never commit a clone:

```bash
mkdir -p "$TMPDIR/kickstart-corpus" && cd "$TMPDIR/kickstart-corpus"
git clone https://github.com/spring-projects/spring-petclinic.git
git -C spring-petclinic checkout 6b2ad3e46f086bcafdb102314a605e837f582e1e
```

The other two commits are in `corpus.json`. (A pinned commit can disappear if an upstream
rewrites history; then the entry has to be re-pinned and its ground truth re-checked.)

## Score an inventory

```bash
python3 scripts/bench/score_inventory.py inventory.json scripts/bench/ground-truth/spring-petclinic.json
```

`inventory.json` follows the schema in the plan: `modules`, `endpoints`, `messaging`,
`stores`, `http_clients`, `tests`. Items are compared as sets, so order and `evidence` do not
matter. Path parameters are normalised (`{id}`, `<int:id>`, `:id` and `*` are the same), methods
are case-insensitive. An inventory `http_clients` item is matched on its `target` (service or
host name), or on `name` when there is no `target`. Precision and recall are `n/a`, not 0 or 1,
when the denominator is empty.

## Limits of this corpus

- **The ground truth was written by one person, by reading the sources.** Counts were
  cross-checked with grep (17, 16 and 35 endpoints), but a human reading can still be wrong.
- **No repository here has messaging.** The `messaging` category scores `n/a` for all three,
  so Kafka and JMS extraction cannot be measured until a repository with messaging is added.
- Spring Cloud Gateway routes, Spring AI calls and datasource URLs that live in an external
  configuration repository are listed under `notes` in the ground truth and are not scored.
- Three repositories are a smoke test for extraction, not a statistic about real systems.
  Numbers from this corpus are reported as such and are never presented as a general accuracy.
