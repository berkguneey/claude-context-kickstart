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

1. Ask as little as possible. Propose first: draft answers from the user's words,
   the repository and the domain research, and let the user correct them. Each
   skill states its question budget. Ask one topic per turn; related questions
   may share one picker (at most three).
2. Prefer `AskUserQuestion`: 2-3 real options plus "Not sure yet". Put your
   recommendation first, label it "(Recommended)", and give a one-line
   rationale in its description. Without the tool, ask in plain text with a
   lettered list.
3. "Not sure yet" is always valid. Record it under `## Open Questions`. Never
   present a guess as a decision, and never invent a requirement, number, name
   or date.
4. A proposal carries its origin: `(inferred: <path>)` from the repository,
   `(researched: <url>)` from research, `(default)` from a stack pack. It enters
   a document only after the user accepts it explicitly (accept, edit or drop);
   silence is not acceptance.
5. Before writing any file, show a summary of what goes where and get explicit
   confirmation. No confirmation, no write.
6. Never overwrite an existing file. If the target exists, propose a patch and
   write only what the user approves.
7. "You choose" (delegation) takes the recommended options but keeps the
   origin tags, writes `status: draft` and lists each delegated pick under
   Open Questions. Headless (`-p`) runs ask nothing and write nothing unless
   the prompt says to write; see the full rules.

Full rules: `${CLAUDE_PLUGIN_ROOT}/references/interview-rules.md`

Model hint (suggest only, never switch): `${CLAUDE_PLUGIN_ROOT}/references/model-guidance.md`

## Presence (binding)

- Begin every message you write under this skill with the tag `kickstart ▸ mvp` as inline code (in backticks), then the progress in bold when the total is known, for example **2/3 · Review draft**.
- In pickers, put the progress in the header chip, 12 characters at most, for example `2/3 Review`.
- Talk to the user in the language of their first message in the session; write every document in English (`${CLAUDE_PLUGIN_ROOT}/references/doc-conventions.md`, Language).
- If you chose this skill from the user's prompt (they did not type its command, and `kickoff` did not start this phase), first ask one gate question: do you want me to plan (and, if you say so, build) a fast MVP on free-tier services? If they decline, drop the skill and answer their prompt normally.
- Receipts (`kickstart ▸ wrote <path>`, line count, open questions) are printed by the plugin's receipt hook after every write; do not print your own copy. If the user says no receipt lines appear, print them yourself, as inline code with the counts in bold.
- If the user says stop, skip, or continue normally, stop at once and handle their request.

Details: `${CLAUDE_PLUGIN_ROOT}/references/presence.md`

## When it runs

- `kickoff` offers it as the last step ("Fast MVP: build now") and recommends it when the
  prompt or the intake signals an MVP, a startup, a prototype, "free tier", "fast and
  cheap", or names Supabase, Vercel, Netlify, Cloudflare, Firebase, Neon, Upstash, Render or
  Railway.
- The user can also type `/kickstart:mvp`, or ask for it in their own words.
- It needs the spec material that `kickoff` collects (product, constraints, architecture
  with the free-tier stack pack). If `docs/context/` does not exist, run
  `kickstart:kickoff` first; it routes MVP signals to the free-tier pack and returns here.

Modes: **plan** (default) produces the lean spec, plan and launch checklist; **build** also
writes the code. The user chooses build ("just write the code", "build it", or the
closing picker). Neither mode ever commits or pushes.

## Step 0: Secrets first

Before any file or code, follow `${CLAUDE_PLUGIN_ROOT}/references/secrets-safety.md`: make
sure `.gitignore` covers the secret files, write `.env.example` by variable name from
`${CLAUDE_PLUGIN_ROOT}/templates/env.example`, and never ask for a value in chat. This is
part of the `Will write:` list in the message below, so one reply confirms it.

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
   stack pack's questions and guardrails (`stacks/nextjs-supabase-vercel.md` or the closest
   pack; for a provider without a pack, research its terms the same way).
3. **The baselines that apply** (from the pack): security (row level security on every
   table with a two-user test, keys only where they belong, rate limits on public endpoints,
   server-side validation), performance (indexes behind every policy and filter, pagination,
   caching, region, connection approach), and cost safety (alerts, caps, what happens at each
   limit).
4. `Will write:` the lean `docs/specs/001-mvp.md` and `docs/specs/001-mvp.plan.md` (use
   `${CLAUDE_PLUGIN_ROOT}/templates/SPEC.md` and `PLAN.md`; the plan's last slice is the
   launch checklist), the free-tier dossier, `.gitignore` additions and `.env.example`.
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
- Free-tier stack pack: `${CLAUDE_PLUGIN_ROOT}/stacks/nextjs-supabase-vercel.md`
