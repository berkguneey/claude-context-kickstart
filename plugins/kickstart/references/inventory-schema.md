# Inventory schema (version 1)

`scripts/inventory.py` prints one JSON document. It is a read-only, repeatable scan of a
repository, and evidence for a survey, not a verdict: each list means "found", never "complete".
Rules it follows (ADR 0016): standard library only, no network, no writes, never runs anything from
the repository, never follows symlinks, skips secret files, never prints a configuration value (key
names and URL schemes only), and limits size, file count and time.

```text
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/inventory.py [--root DIR] [--fingerprints]
        [--max-file-bytes N] [--max-files N] [--time-limit SECONDS]
```

| Field | Item shape | Notes |
| :- | :- | :- |
| `version`, `root`, `commit` | | `commit` is read from `.git` directly; `null` without git. |
| `modules` | `path`, `build` (maven, gradle, npm, pip), `artifact`, `deployable` | `.` is the root. A pom with `pom` packaging is never deployable. Deployable means a Spring Boot main class or plugin, a start script, or a web entry file. |
| `endpoints` | `module`, `method`, `path`, `evidence` | Spring MVC, JAX-RS, OpenAPI files, Flask (with blueprint prefixes), FastAPI and Express as basic patterns. `ANY` when a mapping lists no method. Feign interfaces are clients, not endpoints. |
| `messaging` | `kind`, `direction`, `topic`, `module`, `evidence` | Kafka, RabbitMQ, JMS listeners and sends, stream bindings, AsyncAPI channels. A `${key}` topic is resolved from config keys named like a topic, queue or destination; otherwise it stays as the key. |
| `stores` | `type`, `module`, `evidence` | From JDBC schemes and URL schemes in config, driver and client dependencies, Python requirements. The type name only, never a URL or credentials. |
| `http_clients` | `module`, `target`, `kind`, `evidence` | `target` is the service or host name (from `@FeignClient` or a URL literal in a file that uses an HTTP client library). Local and example hosts are ignored. Routes in gateway configuration are not clients. |
| `config_keys` | `key`, `evidence` | Leaf key names ending in url, uri, endpoint or host. Names only. |
| `toggles` | `key`, `evidence` | `feature.*`, `toggle.*`, `*.enabled` keys and `@ConditionalOnProperty` names. |
| `migrations` | `tool` (flyway, liquibase, alembic), `path`, `count` | |
| `delivery` | `kind`, `path` | Dockerfile, compose, Helm, Jenkinsfile, GitHub Actions, Bitbucket, GitLab CI, CircleCI, Procfile. |
| `tests` | `module`, `framework`, `evidence` | junit5, junit4, testng, pytest, unittest, jest, mocha, vitest. |
| `style` | `kind`, `path` | checkstyle, spotless, editorconfig, eslint, prettier, ruff, flake8, pre-commit. |
| `fingerprints` | module path to SHA-1 | Only with `--fingerprints`. Covers file names, sizes and contents, uncommitted edits included. Secret files do not count. |
| `totals` | list name to count | Only for lists longer than 100: those hold the first 100, taken from the modules in turn. Read the code for the rest. Endpoints and HTTP clients found in test files are left out. |
| `skipped` | `path`, `reason` | symlink, outside root, too large, binary, unreadable, file limit, time limit. Say these out loud in the survey. |

## Limits worth knowing

- Extractors are regular expressions. They miss frameworks they do not know, meta-annotations,
  generated code, routes registered dynamically, and anything in a file that was skipped.
- YAML is read as block mappings only (no anchors, flow style or multi-document handling).
- On failure it prints `{"version": 1, "error": "...", "skipped": []}` and a message on stderr, exit
  code 0, so a survey can fall back to the manual checklist.
- Accuracy is measured on `scripts/bench` (a small corpus whose extractors were developed while
  looking at three of its four repositories); quote only numbers from there.
