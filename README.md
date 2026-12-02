<p align="center">
  <img src="assets/logo.svg" width="128" height="128" alt="claude-context-kickstart logo: a project document with a checklist and a play button">
</p>

<h1 align="center">claude-context-kickstart</h1>

<p align="center">
  <b>Interview first. Durable project context second.</b><br>
  A Claude Code plugin that researches your domain, asks the few questions only you can answer,
  and writes product, constraints, architecture, decision records, specs and a lean <code>CLAUDE.md</code>.
  You decide, Claude writes, and only after you approve a summary.
</p>

<p align="center">
  <a href="https://github.com/berkguneey/claude-context-kickstart/actions/workflows/validate.yml"><img src="https://github.com/berkguneey/claude-context-kickstart/actions/workflows/validate.yml/badge.svg" alt="validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

A short Turkish summary is in [README.tr.md](README.tr.md). Not affiliated with Anthropic.

## Why

A coding agent is only as good as the context it starts with, and most projects start with
none: no written scope, no constraints, no recorded decisions, a `CLAUDE.md` that grew to 400
lines. This plugin does that groundwork as a short conversation. It reads up on how products
like yours work, proposes answers with their sources, asks only what nobody else can know,
and keeps the result small enough that an agent reads it on every session. Passwords and tokens
stay out of git while it does so.

## Quickstart (about 60 seconds)

In Claude Code, inside any project folder:

```text
/plugin marketplace add berkguneey/claude-context-kickstart
/plugin install kickstart@context-kickstart
/kickstart:kickoff
```

The same from a shell: `claude plugin marketplace add berkguneey/claude-context-kickstart`
then `claude plugin install kickstart@context-kickstart`. On Claude Code 2.1.275
or later one command does both (tried in an isolated profile):
`claude plugin install kickstart --marketplace berkguneey/claude-context-kickstart`.

You do not have to type `/kickstart:kickoff`; see
[Automatic, and visible](#automatic-and-visible).

Optional book-derived coding and design rules are in the same marketplace; see
[Optional: book-derived engineering rules](#optional-book-derived-engineering-rules).

`kickoff` checks whether the folder has code. Empty folder: greenfield
interview. Existing code: brownfield mode, which reads the repo, shows what it
thinks it found, and asks you to confirm or correct. It never overwrites an
existing file.

To make the marketplace show up for everyone who clones your repo, commit
[starter/.claude/settings.json](starter/.claude/settings.json) as
`.claude/settings.json`. Claude Code applies marketplace entries from a project
settings file only after the contributor trusts the folder. The starter
registers the marketplace but does not enable the plugin, because enabling
runs whatever the marketplace serves at install time. If you want automatic
enablement, add `"enabledPlugins": { "kickstart@context-kickstart": true }` and
pin the marketplace source to a release tag with `"ref": "v0.1.0"` once that
tag exists, so a later change on the default branch does not reach your team
unreviewed.

## How it works

The end-to-end flow — from idea (or existing repo) through context, contracts, test-first
implementation and drift sync, plus the fast path for free-tier MVPs:

```mermaid
flowchart TB
  classDef start fill:#E06D44,stroke:#B8522E,color:#FFFFFF,font-weight:bold
  classDef phase fill:#2D3359,stroke:#586399,color:#F4F5F7
  classDef build fill:#1E4E5F,stroke:#4E96AE,color:#F4F5F7
  classDef guard fill:#3A2838,stroke:#9C5C8E,color:#F4F5F7
  classDef accent fill:#E06D44,stroke:#F29B79,color:#FFFFFF

  idea([Your idea or existing repo]):::start --> intake[Intake & archetype pack<br/>5 archetypes + data-modeling]:::phase
  intake --> research[(Domain research<br/>docs/research/)]:::build

  subgraph kickoff ["1 · Kickoff — Durable Project Context (one reply per phase)"]
    direction LR
    d1["1 discover<br/>PRODUCT.md"]:::phase --> d2["2 constraints<br/>CONSTRAINTS.md"]:::phase
    d2 --> d3["3 architecture<br/>ARCHITECTURE.md + ADRs"]:::phase
    d3 --> d4["4 claude-md<br/>lean CLAUDE.md"]:::accent
  end

  subgraph delivery ["2 · Feature Delivery Loop"]
    direction LR
    sp["spec + contract<br/>SPEC.md & .contract.md"]:::build --> pl["plan<br/>vertical slices"]:::build
    pl --> imp["implement<br/>RED→GREEN per slice"]:::accent
    imp --> sync["context-sync<br/>drift check"]:::guard
  end

  research --> d1
  d4 --> sp
  sync -. "drift found" .-> d3

  idea -. "startup · free tier · MVP" .-> mvp["mvp fast path<br/>live free-tier limits + build"]:::accent
  mvp --> sp

  style kickoff fill:#16192E,stroke:#3E4675,color:#D8DCF0
  style delivery fill:#132630,stroke:#2F667A,color:#D4EEF5
```

Who does what across the plugin — actors on the sides, grouped by workflow:

```mermaid
flowchart LR
  classDef actor fill:#E06D44,stroke:#B8522E,color:#FFFFFF,font-weight:bold
  classDef ext fill:#244B5A,stroke:#5BA4BC,color:#F4F5F7
  classDef core fill:#2D3359,stroke:#586399,color:#F4F5F7
  classDef hook fill:#3A2838,stroke:#9C5C8E,color:#F4F5F7

  dev([Developer]):::actor
  web([Public web sources]):::ext
  git([Git history & remote]):::ext

  subgraph sys ["kickstart plugin"]
    direction TB
    subgraph g1 ["Project context"]
      direction LR
      kick(kickoff):::core --> disc(discover):::core
      kick --> cons(constraints):::core
      kick --> arch(architecture):::core
      kick --> cmd(claude-md):::core
      arch --> adr(adr):::core
    end
    subgraph g2 ["Feature delivery"]
      direction LR
      spec(spec + contract):::core --> plan(plan):::core --> impl(implement):::core --> sync(context-sync):::core
    end
    subgraph g3 ["Fast path & guardrails"]
      direction LR
      mvp(mvp):::core
      res(domain research):::hook
      guard(secret guard & receipts):::hook
    end
  end

  dev --> kick
  dev --> spec
  dev --> mvp
  dev --> sync
  disc -.-> res
  mvp -.-> res
  res --> web
  guard --> git

  style sys fill:#16192E,stroke:#3E4675,color:#D8DCF0
  style g1 fill:#1E223D,stroke:#495285,color:#D8DCF0
  style g2 fill:#162936,stroke:#366C85,color:#D4EEF5
  style g3 fill:#261C29,stroke:#7A4970,color:#F0D8EC
```

One phase is one reply from you. Decisions come first, then the draft, then what will be written;
two local hooks enforce secret safety and receipts so nothing depends on a model remembering:

```mermaid
sequenceDiagram
  autonumber
  actor D as Developer
  participant C as Claude + skill
  participant G as Secret guard (PreToolUse)
  participant F as Your repo
  participant R as Receipt hook (PostToolUse)

  rect rgb(30, 34, 61)
    Note over D,C: Research & one-reply draft review
    D->>C: "I want to build X" (no slash command)
    C->>D: gate: run the kickoff? (only when auto-selected)
    C->>C: domain research (generic search terms only)
    C->>D: decisions first (max 3), draft, "Will write", picker
    D->>C: write, 1A 2B
  end

  rect rgb(22, 45, 56)
    Note over C,R: Guarded write & automatic receipt
    C->>G: Write docs/context/PRODUCT.md
    G-->>C: allow (blocked if a secret is detected)
    C->>F: file written
    F-->>R: PostToolUse
    R-->>D: kickstart ▸ wrote PRODUCT.md, 58 lines, 3 open questions
    C->>D: next phase, same message
  end
```

## Automatic, and visible

No slash command needed. Claude picks a skill when your prompt matches its
description, so ordinary sentences should start the right one:

| You write | Skill Claude should pick |
| :- | :- |
| I want to build an internal tool for sharing shell snippets. Where do we begin? | `kickoff` |
| We decided to use MongoDB instead of PostgreSQL. Write that down. | `adr` |
| Write a spec with acceptance criteria for password reset. | `spec` |
| My CLAUDE.md is 400 lines and Claude ignores half of it. | `claude-md` |
| I just merged the billing feature. Are our docs still accurate? | `context-sync` |

This is the intended routing, not a measurement; see Verification status.

What looks different from a normal session:

- Every message from a skill starts with a tag line: `kickstart ▸ discover`,
  followed by bold progress such as **2/3 · Review draft**. The tag is inline
  code, so it is drawn in your theme's code colour, and question pickers carry
  the progress in their highlighted header chip. Only Markdown is used, no
  colour escape codes, so the exact colours depend on your theme.
- When Claude chose the skill itself, the first thing you get is a gate
  question: yes, just continue without it, or not now. "Just continue" answers
  your original prompt normally, and the skill is not offered again that session.
- Few questions: it drafts from your description, your repository and optional
  domain research, and you accept, edit or drop. Every proposal shows where it
  came from, and there is always a "not sure yet".
- A summary before any file is written, and a receipt after, printed by a hook so it
  does not depend on the model remembering:
  `kickstart ▸ wrote docs/context/PRODUCT.md` 58 lines · **3 open questions**.

Say stop, skip or "just code" at any point and the skill leaves. It is meant to
stay out of bug fixes, renames, small edits and questions about commands.

Limits, stated plainly:

- Matching is Claude's judgment from the skill descriptions. It can miss, or
  start when you did not want it; the gate exists so a start is never a surprise.
- The tag and the gate are instructions Claude follows, not enforced behaviour
  ([ADR 0009](docs/adr/0009-automatic-activation-with-a-gate-and-a-visible-tag.md)).
- The plugin ships two small hooks (they need `python3`, run locally, never touch the
  network, and fail open): a **receipt** hook that prints one line per document written
  (`KICKSTART_RECEIPTS=off` disables it), and a **secret guard** that blocks writing a
  recognisable secret into a file git does not ignore, reading `.env`-style files, and
  committing secrets (`KICKSTART_SECRET_GUARD=off` disables it). The guard knows only
  well-known formats; it is a seat belt, not a vault
  ([ADR 0013](docs/adr/0013-ship-a-secret-guard-hook.md)). The receipt was verified in a
  headless run; how an interactive session draws it is not tested.
- Claude Code's `skillOverrides` setting does not apply to plugin skills. To stop
  automatic activation altogether, disable the plugin in `/plugin`.
- Domain research starts by itself after the intake and sends generic search terms
  (never project names or code) to the web; "skip research" stops it. Web tools are not pre-approved by this plugin, so Claude Code
  may ask permission for them; allow them in your own settings to avoid prompts.
  Fetched pages are treated as untrusted data.
- Skill descriptions share a listing with a character budget of 1% of the context
  window; with many skills installed, Claude Code drops descriptions of the least
  used, which hurts matching. This marketplace's two plugins add 19 skills.
  `/doctor` estimates the cost.
- Thirteen trigger cases are written under
  [plugins/kickstart/evals](plugins/kickstart/evals/README.md): nine positive
  phrasings (one Turkish) and four negative. One run of each of the first twelve passed (12 of 12);
  that is one run per case without a no-plugin baseline, so it says little about variance. The
  `implement-slice` case was added afterwards and has not been run.

## What you get

```text
your-project/
  CLAUDE.md                      lean, at most 100 lines
  docs/
    context/
      PRODUCT.md                 problem, users, scope, non-goals, metrics
      CONSTRAINTS.md             NFRs, team, deployment, compliance, deadlines
      ARCHITECTURE.md            C4-lite, bounded contexts, stores, event flows
      .kickstart.json            resume state and last-synced commit
    adr/0001-...md               decision records, supersede never edit
    research/001-topic.md        evidence behind the context docs, with sources
    specs/001-feature.md         Given/When/Then acceptance criteria
    specs/001-feature.contract.md optional HTTP endpoints and SQL data model
    specs/001-feature.plan.md    vertical slices, test strategy, risks
```

Documents are drafts (`status: draft`) until you say a document is final, and open questions
are capped and ranked, so a long list never hides the one that matters.

A complete fictional set is in [examples/order-service-kafka](examples/order-service-kafka/README.md).

## Demo: `kickoff` on a new idea

Condensed and translated from a recorded headless run (a Turkish prompt for a campaign
engine on Java, Spring Boot and PostgreSQL); wording is shortened, the shape is real. The run
used 5 replies, 14 searches and 12 pages read, wrote 5 research dossiers, 4 context
documents and 7 ADRs, and ended with 14 open questions.

```text
> We want a campaign management app: ratio (buy N pay M) and percentage campaigns
> applied to a cart. Java 21, Spring Boot, PostgreSQL, Maven.

`kickstart ▸ kickoff`
New project. Run a short kickoff interview? Generic web research comes first; nothing
about your project leaves the machine. Say "skip research" to stop.
> a

Research: 14 searches, 12 pages read, 1 only partly. Vendors disagree on stacking:
one applies two percentages to the original amount, another compounds them.
Turkey's reference-price rule rests on one ministry notice; the gazette text was not read.

`kickstart ▸ discover` **1/4 · Draft review**
Decisions (answer in one reply: `write, 1A 2A 3B`)
1. Who owns the cart?  A) Stateless pricing API (Recommended)  B) Cart lives here  C) Not sure
2. Who defines campaigns?  A) Marketing, through an admin API (Recommended)  B) Developers
3. Which market?  A) Turkey  B) EU  C) UK  D) Other  E) Not sure   (no recommendation: only you know)
Draft: problem, users, jobs, first-release scope, non-goals (coupons, shipping discounts),
metrics without invented targets, riskiest assumption, market context (see docs/research/001, 004)
Will write: docs/context/PRODUCT.md (about 70 lines, status: draft) + 5 research dossiers
> write, 1A 2A 3A

`kickstart ▸ wrote docs/context/PRODUCT.md` 80 lines · **6 open questions**
`kickstart ▸ wrote docs/research/001-landscape.md` ...   (one line per file, from the hook)
`kickstart ▸ constraints` **2/4 · Draft review**
Decision: deployment target?  A) Docker image, platform later (Recommended)  B) Single VM
Not asked: team size, deadline, scale; they became one merged open question.
```

What it shows: Claude researched and drafted instead of interviewing, the questions came first
and each one decided something, every proposal carried its origin, "not sure" became an open
question instead of a guess, and nothing was written until the user said "write".

## Skills

Invoke as `/kickstart:<name>`.

| Skill | Use it to | Writes |
| :- | :- | :- |
| `kickoff` | run the whole flow; detects greenfield or brownfield; resumes | state file, calls the others |
| `discover` | define problem, users, scope, non-goals, metrics | `docs/context/PRODUCT.md` |
| `constraints` | capture NFRs, team, deployment, compliance, budget, deadlines | `docs/context/CONSTRAINTS.md` |
| `architecture` | C4-lite, bounded contexts, stores, integrations, event flows; loads the stack pack | `docs/context/ARCHITECTURE.md`, ADRs |
| `adr` | record, supersede, deprecate or list decisions | `docs/adr/NNNN-*.md` |
| `spec` | specify one feature with Given/When/Then criteria (plus optional HTTP/SQL contract) | `docs/specs/NNN-slug.md`, `NNN-slug.contract.md` |
| `plan` | turn a spec and contract into vertical slices, tests and risks | `docs/specs/NNN-slug.plan.md` |
| `implement` | execute a plan slice by slice, test-first against ACs, contracts and ADRs | code, tests, plan checkboxes |
| `claude-md` | generate, lint or audit a lean `CLAUDE.md` | `CLAUDE.md` (diff for existing files) |
| `context-sync` | find drift between code and docs, propose patches; run after each feature | patches you approve |
| `mvp` | take a startup or free-tier idea (Next.js, Vercel, Supabase and similar) to a plan, then a secure build; reads the providers' current free-tier terms first | `docs/research/NNN-free-tier-limits.md`, plan, code |

`mvp` is invoked directly or picked from a prompt that names free-tier services. `kickoff` routes
MVP signals (MVP, startup, prototype, "free tier", or a provider name such as Supabase or Vercel)
to the free-tier pack and ends with an offer: spec and plan, **fast MVP: build now**, or stop. It
writes dated free-tier limits from live research, never from memory. In a live run a prompt about a
Next.js, Vercel and Supabase booking app chose the `nextjs-supabase-vercel` pack, read both
providers' current free-plan terms, and turned "do paying customers use it from day one" into a
question; the one-line announcement of the routing did not appear in that run.

Stack packs live in [plugins/kickstart/stacks](plugins/kickstart/stacks), organised by
architectural archetype (technology-agnostic), paired with on-demand shared engineering
references (zero always-on token cost):
[data-modeling.md](plugins/kickstart/references/data-modeling.md) (1NF–3NF normalization,
polymorphic tables, DB constraints, indexes, lock-safe migrations),
[concurrency-and-resilience.md](plugins/kickstart/references/concurrency-and-resilience.md)
(thread safety, lock ordering, bounded pools, timeouts, jittered retries, circuit breakers),
[performance-basics.md](plugins/kickstart/references/performance-basics.md) (N+1 prevention,
pagination, streaming/batching, cache stampede rules),
[code-and-design.md](plugins/kickstart/references/code-and-design.md) (domain boundaries,
pragmatic design patterns, structured errors/logs),
[security-checklist.md](plugins/kickstart/references/security-checklist.md) (authZ/IDOR,
injection/SSRF/CSRF, safe errors, rate limits),
[review-checklist.md](plugins/kickstart/references/review-checklist.md) (Critical/Important/Minor
end-of-feature audit rubric), and
[secrets-safety.md](plugins/kickstart/references/secrets-safety.md):

- `backend-rest-sql`: HTTP/REST services backed by a relational SQL database
  (PostgreSQL, MySQL, SQL Server, Oracle, SQLite) in any language: exact money
  and percentage types, concurrency control, RFC 9457 errors, idempotency keys,
  pagination, append-only migrations, transaction boundaries, real-DB tests.
- `event-driven`: microservices and async messaging (Kafka, RabbitMQ, SQS/SNS,
  NATS, Pulsar) in any language: transactional outbox, idempotent consumers,
  schema evolution, AsyncAPI, sagas, observability.
- `frontend-web`: SPA/SSR web apps (React, Next.js, Vue, Angular, SvelteKit):
  rendering strategy, typed API contracts, server-state caching, session/CSP
  security, WCAG accessibility, Core Web Vitals, component and E2E tests.
- `mobile-app`: iOS/Android apps (Flutter, React Native/Expo, Swift, Kotlin):
  trusted server boundaries, Keychain/Keystore auth, backward compatibility
  with released store binaries, offline sync/conflicts, deep links, push, OTA
  and store release channels.
- `fullstack-mvp`: free-tier and BaaS MVPs (Supabase, Firebase, Neon, Convex,
  Vercel, Cloudflare, Netlify): row level security, serverless connection
  pooling, live-researched commercial-use and pausing limits, abuse limits,
  secret separation, upgrade triggers.

For projects outside these archetypes (CLI tools, libraries, SDKs, pipelines),
`kickoff` uses the internal `base` fallback (`stacks/base.md`), states plainly
that no archetype fits, and carries your stack notes into architecture.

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
| `git add` of secret files, `git commit` of staged secrets | a Supabase anon key (public by design) |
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

## Research and language

- **Research by default.** When you describe what you want to build, the plugin reads
  up on how such products work in the real world before it drafts: the market and
  who builds this, how existing products define the core concepts and where they
  disagree, money and security pitfalls, the regulation topics that touch the product
  (general awareness only, no legal texts chased), and typical
  architectures. It is thorough by default (at least 12 searches and 6 pages read in full, a stated
  coverage tally) and
  says what it actually read in full, what came from search summaries, and what it
  could not verify (an empty page, an undecodable PDF). It does not invent market
  figures and it calls out vendor-written sources.
- **Depth without bloat.** The evidence is saved as dossiers under `docs/research/`
  after you confirm. `PRODUCT.md` and `CONSTRAINTS.md`, which `CLAUDE.md` imports in
  every session, only carry a short market-context and regulatory-topics section that
  points at the dossier; architecture alternatives and proposed extensions go in
  `ARCHITECTURE.md`.
- **You still decide.** Researched items are proposals tagged `(researched: ...)`
  until you accept them. Generic search terms are all that leave the machine, and
  "skip research" stops it.
- **Documents in English, chat in your language.** Every generated document is in
  English. The conversation follows the language of your first message. Existing
  non-English documents are translated only through patches you approve
  ([ADR 0011](docs/adr/0011-documents-in-english-conversation-in-the-users-language.md)).

## Cost-aware: step down, never up

Your model choice is the ceiling. The plugin never selects a model and never
suggests one more capable than the session is on. It only helps you spend less
where a smaller model is enough.

- Phases that are structured Q&A or drafting (`discover`, `constraints`, `spec`,
  `adr`, `claude-md`) are marked as fine on a Sonnet-class model. If you run
  something larger, Claude says so once at the start of the phase, tells you
  which model you are on, and gives the `/model` command for stepping down and
  for coming back. The architecture, plan and sync phases are left on your model.
- You keep the switch. Claude cannot run `/model`, and if you ignore the hint it
  is not repeated.
- There is no automatic switching on purpose. Claude Code applies a skill's
  `model` front matter only for the turn in which you type its command, an
  interview spans many turns, and a fixed alias would move a user on a smaller
  model up. Details: [model-guidance.md](plugins/kickstart/references/model-guidance.md)
  and [ADR 0008](docs/adr/0008-suggest-model-step-downs-never-set-a-model.md).
- Claude Code also has a built-in `opusplan` alias (Opus in plan mode, Sonnet for
  execution) that you can use independently.
- Context is kept small by design: skill descriptions are about 750 tokens
  always-on by Claude Code's own estimate, and reference files load only when
  read.

The phase weights are the author's judgment, and no usage saving has been
measured.

## Philosophy

1. **Ask less, propose more.** Claude drafts each document from your
   description, your repository and optional domain research, then you accept,
   edit or drop. Every proposal shows its origin (`inferred`, `researched`,
   `default`) and enters a document only after you accept it. Unknowns become
   `## Open Questions`; nothing is guessed. A phase is one reply from you, with at most
   three questions, and a question is asked only if its answer changes a document or an
   ADR and no default will do. Every skill carries the same interview rules, and
   `scripts/validate` fails the build if a skill is missing them.
2. **You approve every write.** Summary, then confirmation, then write. Existing
   files are never overwritten; changes arrive as patches.
3. **Lean, layered context.** `CLAUDE.md` is held to 100 lines. Claude Code loads
   an `@import` at launch together with the file importing it, so imports
   organise content but do not save tokens. The plugin therefore imports only
   the two short always-relevant docs and lists everything else as plain paths
   that Claude reads when relevant.
4. **Living context.** `context-sync` maps changed files to the docs that
   describe them (through each doc's `covers` globs) and proposes patches.
   ADRs are never edited; a changed decision gets a new ADR that supersedes the
   old one, and only the old record's status line changes.
5. **Brownfield is first-class.** Reverse-engineer, label everything inferred,
   ask the human to confirm.

## How this differs

Several projects cover parts of this ground, and the overlap is real.

- [github/spec-kit](https://github.com/github/spec-kit) is a much larger
  toolkit for spec-driven development: a CLI, many supported coding agents,
  and a constitution, specify, plan, tasks, implement loop with extensions. If
  you want a multi-agent CLI toolkit, use it. This plugin focuses on Claude
  Code only, starting from project-level context (`kickoff`) through `spec` +
  optional HTTP/SQL contract, vertical-slice `plan`, user-confirmed slice
  execution (`implement`), and `context-sync`.
- Starter repositories such as
  [centminmod/my-claude-code-setup](https://github.com/centminmod/my-claude-code-setup)
  and
  [lightpointventures/claude-code-starter](https://github.com/lightpointventures/claude-code-starter)
  ship `CLAUDE.md` templates, memory-bank layouts and ready-made skills. They
  give you files to edit. This plugin asks you questions and writes the files
  from your answers.
- Interview-to-PRD plugins (for example
  [jcmaker/prd-maker](https://github.com/jcmaker/prd-maker) and
  [joanseg/specmanager](https://github.com/joanseg/specmanager)) interview for a
  PRD or a feature pipeline. They are described that way in their own
  repositories; this comparison is based on those descriptions, not on testing
  them.

What this plugin adds, as design choices rather than measured advantages:

- Project-level context before feature specs: constraints, architecture and
  ADRs, not only a PRD.
- The same interview rules in every skill, checked mechanically, including
  "never overwrite" and "unknown stays unknown".
- Drift detection after the fact (`context-sync`) and ADR supersession as the
  only way a decision changes.
- A brownfield mode that reverse-engineers and asks, instead of assuming a blank
  repository.
- A first-class set of technology-agnostic architectural archetype packs plus a shared relational data-modeling reference.

It has not been benchmarked against any of the above.

## Repository layout

```text
.claude-plugin/marketplace.json      marketplace "context-kickstart"
plugins/kickstart/
  .claude-plugin/plugin.json
  skills/<name>/SKILL.md + references/
  references/                        process rules + engineering guides (data-modeling,
                                     concurrency-and-resilience, performance-basics,
                                     code-and-design, security-checklist,
                                     review-checklist, secrets-safety)
  templates/                         document skeletons the skills fill in
  stacks/                            backend-rest-sql, event-driven, frontend-web,
                                     mobile-app, fullstack-mvp (+ internal base fallback)
  hooks/                             secret_guard.py, receipt.py, hooks.json
assets/                              logo and social preview (SVG and PNG)
examples/order-service-kafka/        complete fictional output
docs/                                this repository's own context (see below)
scripts/validate                     repository checks, run in CI
scripts/test_*.py                    hook tests, run in CI
scripts/e2e/                         headless end-to-end run and scorecard
starter/.claude/settings.json        auto-enable the plugin for a team
```

Templates and stacks live inside the plugin directory because Claude Code copies
only the plugin directory to its install cache; a skill can reach them through
`${CLAUDE_PLUGIN_ROOT}` but not siblings of the plugin.

## Verification status

Checked on Claude Code 2.1.332:

- `claude plugin validate . --strict` and `claude plugin validate ./plugins/kickstart --strict` pass.
- Installing from the local marketplace works in an isolated profile.
  `claude plugin details kickstart` reported an always-on cost of about 750 tokens
  (measured before `mvp` and `implement` were added; an estimate).
- Every `${CLAUDE_PLUGIN_ROOT}` path used by a skill exists in the installed copy.
- `scripts/validate` passes: front matter, skill size, links, placeholders, document budgets,
  ADR chains, spec, contract and plan coverage, path safety, language.
- Both hooks have tests (`scripts/test_secret_guard.py`, `scripts/test_receipt.py`)
  that run in CI alongside `test_inventory.py`, `test_bench.py` and `test_validate.py`, and both hooks were exercised in a headless model session.
- Three scripted headless end-to-end runs (`scripts/e2e`) of a full `kickoff` on an empty
  folder. The last one scored 0 failures on the scorecard: English documents, line budgets,
  draft status, research minimums, a receipt for every file, the tag on every turn, at most
  8 open questions per document, 5 replies in total.
- **Live end-to-end run — `backend-rest-sql` (Python, FastAPI, PostgreSQL campaign service, 10 turns, 0 slash commands):**
  Every phase triggered from ordinary Turkish prompts: `kickoff` → `discover` → `constraints` →
  `architecture` → `adr` (5 ADRs) → `claude-md` (44 lines) → `spec` (18 Given/When/Then ACs) +
  `.contract.md` (117 lines: half-open `[starts_at, ends_at)` UTC windows, `CHECK` constraints
  with explicit `IS NOT NULL`, immutability triggers, RFC 9457) → 6-slice `plan` → `implement`
  Slice 1. During `implement`, it caught Python's `round()` banker's rounding trap, implemented
  framework-free integer HALF_UP math in frozen dataclasses, ran genuine RED (8/8 fail) → GREEN
  (8/8 pass on Python 3.12 + `ruff` clean), and refused to tick DB/endpoint tasks while the local
  Docker daemon was stopped.
- **Live end-to-end run — `frontend-web` (React, TypeScript, Vite marketing panel behind a same-domain BFF, 6 turns / 5 replies, 0 slash commands, `v0.2.2`):**
  Scored **0 FAIL** on `scripts/e2e/scorecard.py` (6/6 line-1 tags, 16/16 derived open questions,
  100% hook receipts, 47-line `CLAUDE.md`, zero leakage from `~/.claude/CLAUDE.md`). Before
  recommending an OpenAPI client generator, it checked the upstream repos live, caught that
  `openapi-typescript` is in maintenance mode and recommended Orval instead, flagged OWASP CSRF
  requirements beyond `SameSite` cookies, and proposed a read-only listing slice first to de-risk
  BFF cookie/proxy wiring before forms.
- `engineering-rules` installs from the local marketplace in an isolated profile, lists 8
  skills, and the cached copy is the pinned commit with no executable files. Its skills were
  not exercised in a model session.

Not verified here: how an interactive session draws the receipt, automatic activation from
natural prompts beyond one run of twelve scripted prompts (the `implement-slice` eval was added
afterwards), the `mvp` build mode, `context-sync` and a live Docker PostgreSQL integration pass
under `implement`, the `event-driven`, `mobile-app` and `fullstack-mvp` packs in a live run, and
a run with an existing codebase (brownfield). The answers in the headless runs were scripted,
so they show the flow, not what a stranger would answer. Reports from real sessions are the
most useful contribution right now. The AsyncAPI example parses as YAML but was not linted
with the AsyncAPI CLI.

## Roadmap

Ideas for v2, none promised:

- More provider packs for the free-tier path (Cloudflare, Firebase, Neon).
- A `SessionStart` hook that prints a short context summary and open-question
  count (hooks are documented at code.claude.com/docs/en/hooks).
- More stack packs: TypeScript and Node services, Python and FastAPI, Go
  services, mobile apps, data pipelines.
- A `context-sync` check that runs in CI and fails on high-confidence drift.
- Plugin evals (`claude plugin eval`) that replay scripted interviews.
- Optional export of ADRs to other formats.

## About

This is a personal project. I am looking at how to give coding agents a better starting
context, and I try the plugin on small projects of my own before calling any version stable.
What is published is what I decided to keep and what I tested (the parts I did not test are
listed under Verification status). Reports from real sessions are welcome.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Stack packs are the easiest way in.
Security issues: [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
