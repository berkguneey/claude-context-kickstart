---
name: mvp
description: Plan and build a fast MVP on free-tier services (Supabase, Vercel, Cloudflare, Netlify, Neon, Firebase and similar). Use when the user wants an MVP, prototype or startup launch quickly or cheaply, says free tier, "just build it", or names Supabase, Vercel or a similar platform. Reads the current free-tier limits and terms, sets a security, performance and secrets baseline, and can write the code.
argument-hint: "[plan|build]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - "Bash(date *)"
  - "Bash(ls *)"
  - "Bash(wc *)"
  - "Bash(git status *)"
  - "Bash(git check-ignore *)"
---

# mvp

The fast path from idea to a live MVP on free tiers, without trading away security,
performance or the ability to grow. It does not just point at a platform: it reads the
platform's current limits and terms, cuts the scope, sets the baselines, keeps secrets out
of git, and, if the user chooses, builds it.

## Interview rules (binding)

1. Propose first. Ask only what no file answers, at most three questions in one reply.
2. Never invent a requirement, number, name or date. Unknowns go to `## Open Questions`.
3. Show what will be written and wait for confirmation. No confirmation, no write.
4. Never overwrite an existing file; propose a patch.
5. What you assumed stays marked until the user confirms it.
6. "You choose" takes your recommendations, keeps the marks and writes `status: draft`.
7. Headless (`-p`) runs ask nothing and write nothing unless the prompt says to write.

## Presence (binding)

- Start every message under this skill with the tag `kickstart ▸ mvp` as inline code.
- Talk in the language of their first message in the session; write every document in English.
- If you picked this skill yourself (no command typed, no other skill started it), first ask one question: do you want me to plan, and if you say so build, a fast MVP on free-tier services? On no, answer the prompt normally.
- A hook prints a receipt line for each document written; do not print your own.
- If the user says stop or skip, stop at once and say what was not written.

## When it runs

- The user types `/kickstart-build:mvp`, or asks for a fast MVP in their own words.
- It needs `docs/context/` from the core plugin. If that is missing, run `kickstart:kickoff`
  first and return here. If the core plugin is not installed, say so and stop.

Modes: **plan** (default) produces the lean spec, plan and launch checklist; **build** also
writes the code. The user chooses build ("just write the code", "build it", or the
closing picker). Neither mode ever commits or pushes.

## Step 0: Secrets first

Before any file or code, follow `${CLAUDE_PLUGIN_ROOT}/references/secrets-safety.md`: make
sure `.gitignore` covers the secret files, write `.env.example` by variable name from
`${CLAUDE_PLUGIN_ROOT}/templates/env.example`, and never ask for a value in chat. This is
part of the message below, so one reply confirms it.

## Step 1: Read the current free-tier terms

Mandatory, before choosing anything. For every service in the proposed stack, open the
vendor's **current** pricing, limits and terms pages and read them in full (see
`${CLAUDE_PLUGIN_ROOT}/references/domain-research.md`). Write one dossier,
`docs/research/NNN-free-tier-limits.md`, with the date, covering:

- Whether the free plan allows a **commercial** product. Say plainly if a page does not
  answer.
- Inactivity: does a free project pause or sleep, and how is it woken?
- The limits that can stop an MVP: database size, bandwidth, active users, storage,
  function duration and invocations, build minutes, connections, email sending.
- What the free plan lacks: backups and recovery, uptime guarantee, support, seats, log
  retention.
- The **upgrade triggers**: the first limit a typical MVP will hit, and the cheapest next
  step.

No figure from memory. An unreadable page means "unverified", said out loud. Limits and
terms change: the dossier ends with "re-check before launch".

## Step 2: Review and write, in one message

Protocol: `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`. Budget: 1 reply, 2 if the
user edits.

1. **The MVP cut**: three to five must-have capabilities that make a first user's
   end-to-end journey work, and everything else listed as "later". Cut hard: a smaller MVP
   ships sooner and teaches more.
2. **The stack and its upgrade path**: the proposed services with the reason for each,
   what each free limit means for this product, and the cheapest next step. Use the
   stack pack's questions and guardrails (`stacks/fullstack-mvp.md` or the closest
   pack; for any provider it does not name, research its terms the same way).
3. **The baselines that apply** (from the pack): security (row level security on every
   table with a two-user test, keys only where they belong, rate limits on public endpoints,
   server-side validation), performance (indexes behind every policy and filter, pagination,
   caching, region, connection approach), and cost safety (alerts, caps, what happens at each
   limit).
4. **The exact text** of the lean `docs/specs/001-mvp.md` and `docs/specs/001-mvp.plan.md` (use
   `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` and `PLAN.md`; the plan's last slice is the
   launch checklist), of the `.gitignore` additions and `.env.example`, and a short summary
   of the free-tier dossier.
5. At most three questions: what must the first user do end to end; will paying customers
   use it from the start (this decides whether free plans are allowed); which data is
   personal or sensitive. Each with a recommendation where one exists and "Not sure yet".
6. One picker: **Plan and build (Recommended when the user already said "just build it")** /
   Plan only / Edit some / Stop here.

## Step 3: Write

After the "write" reply, without asking again: create the files (the receipt hook reports them), and continue with the build if the user chose it.

The launch checklist, the last slice of the plan, covers: environment variables set by the
user in each host's settings; authentication redirect URLs per environment; a check that one
user cannot read another's data; a backup or export plan; rate limits on public endpoints;
error tracking and an uptime check; usage and spend alerts; and a final re-check of the
free-tier limits and terms.

## Step 4: Build mode

Only when the user chose it. Work slice by slice from the plan, smallest end-to-end first:

- Test first where the project has a test setup; run the project's own checks (type check,
  tests, build) after each slice, and say what you ran and what you could not.
- Every new table gets row level security and its policies in the same migration, plus a
  test that a different user cannot read or change the row.
- Keys stay where `secrets-safety.md` says; the client never sees a secret. Add every new
  variable to `.env.example` by name.
- Paginate lists, select only needed columns, put an index behind every policy or filter
  column.
- Do not add a paid service, install a global tool, or change billing settings without
  asking. Do not commit or push; stop and say what is ready.

## Done when

- The free-tier dossier is dated and says what could not be verified.
- The spec holds three to five must-haves with Given/When/Then criteria, and "later" is
  explicit.
- Secrets are out of git: `.gitignore` and `.env.example` are in place and no document or
  file contains a value.
- The plan ends with the launch checklist.
- In build mode: the checks ran, and what is left is named.

## Additional resources

- Secrets: `${CLAUDE_PLUGIN_ROOT}/references/secrets-safety.md`
- Research: `${CLAUDE_PLUGIN_ROOT}/references/domain-research.md`
- One-reply protocol: `${CLAUDE_PLUGIN_ROOT}/references/review-and-write.md`
- Free-tier stack pack: `${CLAUDE_PLUGIN_ROOT}/stacks/fullstack-mvp.md`
