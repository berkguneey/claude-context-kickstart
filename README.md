<p align="center">
  <img src="assets/logo.svg" width="128" height="128" alt="claude-context-kickstart logo: a project document with a checklist and a play button">
</p>

<h1 align="center">claude-context-kickstart</h1>

<p align="center">
  <b>Short project context you have actually read.</b><br>
  A Claude Code plugin that drafts your product brief, constraints and a lean <code>CLAUDE.md</code>,
  asks only what no file can answer, shows the exact text, and writes it after one approval.
</p>

<p align="center">
  <a href="https://github.com/berkguneey/claude-context-kickstart/actions/workflows/validate.yml"><img src="https://github.com/berkguneey/claude-context-kickstart/actions/workflows/validate.yml/badge.svg" alt="validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

A short Turkish summary is in [README.tr.md](README.tr.md). Not affiliated with Anthropic.

## Why

A coding agent starts each session without knowing what the project is for, what is off
limits, or why past decisions were made. `/init` can summarise code; it cannot know intent.
The opposite failure is just as common: a long generated file nobody read. This plugin keeps
the documents short, keeps guesses marked as guesses, and checks them against the code later.

## Quickstart

In Claude Code, inside any project folder:

```text
/plugin marketplace add berkguneey/claude-context-kickstart
/plugin install kickstart@context-kickstart
/kickstart:kickoff
```

To plan and build features too:

```text
/plugin install kickstart-build@context-kickstart
```

You do not have to type the command: an ordinary sentence such as "I want to build an
internal tool for sharing shell snippets" should start `kickoff`, which first asks whether
you want it.

To offer the marketplace to everyone who clones your repository, commit
[starter/.claude/settings.json](starter/.claude/settings.json) as `.claude/settings.json`.

## How it works

```mermaid
flowchart LR
  idea([Idea or existing repo]) --> kick[kickoff<br/>one message, one approval]
  kick --> docs[(PRODUCT, CONSTRAINTS,<br/>CLAUDE.md, ADRs)]
  docs --> spec[spec]
  spec --> plan[plan and implement<br/>add-on, test-first]
  plan --> sync[context-sync]
  sync -. drift .-> docs
```

One `kickoff` message carries, in order: at most three questions, then the exact text of
every file, then one picker. You answer and approve in one reply, for example
`write, 1A 2 unknown`.

- **Your words and facts from the repository** are written as they are.
- **Anything Claude proposed** ends with `(assumed)` until you confirm it.
- **Unknowns** go under `## Open Questions`; nothing is invented to fill a section.
- **Existing files** are never overwritten; you get a diff.

In an existing repository it reads the code first and states assumptions with their evidence
and what breaks if they are wrong. It does not write a tour of your codebase into files that
load every session. `ARCHITECTURE.md` is written only when you ask for it, and the web is
searched only when you ask for research.

## Skills

| Skill | What it does |
| :- | :- |
| `/kickstart:kickoff` | drafts `PRODUCT.md`, `CONSTRAINTS.md`, `CLAUDE.md` and ADRs for decisions you stated |
| `/kickstart:spec` | a feature spec with Given/When/Then criteria and, when needed, an HTTP and data contract |
| `/kickstart:adr` | records a decision; a change supersedes, never edits |
| `/kickstart:claude-md` | audits or trims `CLAUDE.md`; records a mistake the agent keeps making |
| `/kickstart:context-sync` | finds where the documents no longer match the code and proposes patches |

Add-on `kickstart-build`:

| Skill | What it does |
| :- | :- |
| `/kickstart-build:plan` | breaks a spec into vertical slices |
| `/kickstart-build:implement` | builds one approved slice test-first; never commits or pushes |
| `/kickstart-build:mvp` | reads the providers' current free-tier terms, plans, and builds if you say so |

Stack packs (`backend-rest-sql`, `event-driven`, `frontend-web`, `mobile-app`,
`fullstack-mvp`, and a `base` fallback) supply the questions and drift signals for a kind of
system. A fictional finished example is in
[examples/order-service-kafka/](examples/order-service-kafka/README.md).

## Secrets stay out of git

Free-tier projects fail most often on one mistake: a key in a commit. Besides the rules in
[secrets-safety.md](plugins/kickstart/references/secrets-safety.md) (placeholders in documents,
real values in git-ignored files or the host's settings, public prefixes such as
`NEXT_PUBLIC_` never carry a secret), a `PreToolUse` hook enforces it:

| It blocks | It allows |
| :- | :- |
| a recognisable secret written into a file git does not ignore | the same value in a git-ignored `.env.local` |
| reading `.env`, private keys, key stores, `credentials*.json`, and config files that hold a secret | `.env.example`, config files with `${PLACEHOLDER}` values |
| Grep on a secret file, `printenv TOKEN`, `echo $API_TOKEN` | `echo $HOME`, `printenv PATH` |
| `git add` of secret files or of content with a secret, `git commit` of such content | a Supabase anon key (public by design) |
| a secret on a command line (token formats, `curl -u`, bearer) | placeholders such as `[YOUR-PASSWORD]` |

It knows well-known formats only, runs locally with `python3`, never touches the network, and
fails open if it breaks, with one notice per session so you know. A shell can always be made to
read a file in a way no simple parser predicts, so a determined bypass exists. It does not see
commits you make outside Claude Code, so also turn on secret scanning on your remote. Verified
live: a token written to `README.md` and to an unignored `.env.local` was blocked, and so was a
Grep on `.env`. `KICKSTART_SECRET_GUARD=off` disables it, `KICKSTART_GUARD_LOG=<path>` logs
blocks without the values ([ADR 0013](docs/adr/0013-ship-a-secret-guard-hook.md),
[ADR 0015](docs/adr/0015-secret-guard-v2.md)).

## Optional: book-derived engineering rules

The same marketplace lists a second plugin, `engineering-rules`:

```text
/plugin install engineering-rules@context-kickstart
```

It is **third-party**. The skills come from
[ciembor/agent-rules-books](https://github.com/ciembor/agent-rules-books)
(MIT), where a maintainer distilled well-known programming books into short
rule sets for coding agents. They are that maintainer's interpretation, not
written or endorsed by the books' authors, and this project is not affiliated
with them. The kickstart interviews produce project context; these skills guide
how code and designs are written once you build.

| Skill | Book | Author | Reach for it when |
| :- | :- | :- | :- |
| `clean-code` | Clean Code | Robert C. Martin | everyday implementation and review |
| `refactoring` | Refactoring | Martin Fowler | restructuring working code safely |
| `clean-architecture` | Clean Architecture | Robert C. Martin | boundaries, dependency direction |
| `a-philosophy-of-software-design` | A Philosophy of Software Design | John Ousterhout | module and API design, complexity |
| `domain-driven-design-distilled` | Domain-Driven Design Distilled | Vaughn Vernon | bounded contexts, subdomains |
| `designing-data-intensive-applications` | Designing Data-Intensive Applications | Martin Kleppmann | consistency, replication, events, schema evolution |
| `release-it` | Release It! | Michael Nygard | timeouts, retries, failure isolation |
| `working-effectively-with-legacy-code` | Working Effectively with Legacy Code | Michael Feathers | changing code without tests |

How it is wired, and what is and is not claimed:

- Nothing is copied into this repository. The marketplace entry points at the
  upstream repository **pinned to one commit** (`893a88a`), so upstream changes
  do not reach you until the pin is bumped after review
  ([ADR 0007](docs/adr/0007-list-book-derived-rule-skills-pinned-not-vendored.md)).
  `scripts/validate` fails if an external source is not pinned to a full SHA.
- At that commit the repository holds Markdown, a licence file and one image; no
  scripts, hooks or manifests.
- `claude plugin details engineering-rules` estimates about 380 tokens always-on
  for the eight descriptions. Each skill also loads its rule file when it fires;
  upstream publishes the sizes in its own README.
- There is no database-schema skill in this set. `designing-data-intensive-applications`
  covers data systems (consistency, replication, partitioning, schema evolution),
  not table and index design.
- Whether these rules improve the code Claude writes has not been measured here.

## Borrowed ideas

Read on 2026-12-23. All are MIT licensed; the ideas are reused, the text is our own.

- [BMAD project-context](https://github.com/bmad-code-org/BMAD-METHOD): never ask what a scan
  can answer, keep overviews out of always-loaded files, record observed mistakes.
- [GSD](https://github.com/open-gsd/gsd-core): state assumptions with evidence, ask for corrections.
- [spec-kit](https://github.com/github/spec-kit): a coverage check before asking, and comparing
  code with intent.
- [OpenSpec](https://github.com/Fission-AI/OpenSpec): document what you are about to change.
- [Agent OS](https://github.com/buildermethods/agent-os): look for what is unusual, then ask why.

## How this differs

Much of this exists elsewhere: Claude Code's `/init` (with `CLAUDE_CODE_NEW_INIT=1` it also
asks questions), [superpowers](https://github.com/obra/superpowers),
[spec-kit](https://github.com/github/spec-kit), OpenSpec and BMAD. Use them if they fit. This
one is a small set in its own style: exact text before writing, assumptions marked, decisions
that are superseded and not edited, and a drift check.

Whether it helps has not been measured. A
[study of repository context files](https://arxiv.org/abs/2602.11988) found that they did not
generally raise task success and did raise cost, and that repository overviews did not help.
That is why the documents here are short and hold intent and rules, not descriptions of code.

## Verification status

- `scripts/validate`, the unit tests and `claude plugin validate --strict` on the marketplace
  and both plugins pass.
- Headless live runs of the 0.3.0 `kickoff`: an empty folder and a small synthetic
  repository. Fixes made after the synthetic-repository run were re-checked on an empty folder only.
- **Not run in a live model session:** `spec`, `context-sync`, `claude-md record`, the add-on
  skills and a real existing codebase. The trigger evals have not been run since 0.3.0.
- Runs made with earlier versions are in [docs/verification.md](docs/verification.md).

## Repository layout

```text
.claude-plugin/marketplace.json   marketplace "context-kickstart"
plugins/kickstart/                core: skills, references, templates, stacks, hooks
plugins/kickstart-build/          add-on: plan, implement, mvp
examples/order-service-kafka/     fictional finished output
docs/adr/                         decisions about the plugin
scripts/                          validator, tests, end-to-end scripts
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Security issues: [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
