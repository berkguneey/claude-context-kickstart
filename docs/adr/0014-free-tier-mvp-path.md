---
status: proposed
date: 2026-12-01
deciders: author, pending maintainer review
---

# 0014. A free-tier MVP path

## Context and problem statement

Many users are founders who want a working MVP fast and cheaply on free tiers such as
Supabase and Vercel. Pointing at a platform is not enough: free tiers carry limits, pausing
rules and terms (including whether commercial use is allowed) that change, and a fast MVP
is where security and performance get skipped.

## Decision drivers

1. Reach a live MVP quickly without giving up security, performance or a path to grow.
2. Facts about free tiers must be current, not remembered.
3. Secrets must never reach git.

## Considered options

### Only a stack pack
- Good: small.
- Bad: nobody is guided to cut scope, check terms, or build.

### A stack pack plus an `mvp` skill, routed by signals and offered at the end
- Good: research of current terms, scope cut, baselines, and an optional build step.
- Bad: a skill that can write code stretches "skills produce documents" (rule 7).

## Decision outcome

Chosen: **the `nextjs-supabase-vercel` stack pack and an `mvp` skill.** `kickoff` routes
there when the prompt says MVP, startup, prototype or free tier, or names a free-tier
platform, and offers "Fast MVP: build now" in its closing picker. The skill first reads the
current limits and terms in full and records them in a dated dossier, cuts the scope to
three to five must-haves, sets security, performance and cost baselines, does the secrets
setup before any code, and builds only if the user chooses build mode. It never commits or
pushes. Other providers are researched with the same method.

## Consequences

- Easier: a guided path from idea to a launch checklist.
- Harder: the pack names no limits, so it depends on the research step being run and read.
- Must now be true: rule 7 names `mvp` build mode as the exception; the guard hook is active.

## Links

- `plugins/kickstart/skills/mvp/SKILL.md`
- `plugins/kickstart/stacks/nextjs-supabase-vercel.md`
