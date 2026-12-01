---
status: proposed
date: 2026-12-02
deciders: author, pending maintainer review
---

# 0019. Organize stack packs by archetype and add shared data-modeling rules

## Context and problem statement

v0.1.0 mixed two taxonomies in `stacks/`: one language-agnostic archetype
(`backend-rest-sql`), three narrow vendor recipes (`java-spring-kafka`,
`expo-supabase`, `nextjs-supabase-vercel`), and a catch-all `generic` pack.
Flutter, native mobile, non-Supabase web frontends and non-Java brokers fell
back to `generic`, and relational schema normalization rules had no shared home.

## Decision drivers

1. Cover web, mobile, REST+SQL, event-driven and free-tier MVP projects cleanly
   regardless of language or vendor.
2. Share SQL normalization, polymorphic modeling and lock-safe migration rules
   across every SQL-using pack without adding an always-on skill.

## Considered options

### Five architectural archetypes + internal `base` fallback + `references/data-modeling.md`
- Good: coherent taxonomy (`backend-rest-sql`, `event-driven`, `frontend-web`,
  `mobile-app`, `fullstack-mvp`), zero extra skill tokens, `base` is an internal
  fallback instead of a marketed pack.
- Bad: renames `java-spring-kafka`, `expo-supabase`, `nextjs-supabase-vercel`
  and `generic` (breaking change -> bump to `0.2.0`).

### Keep vendor packs and add a separate DB normalization stack pack
- Good: backward-compatible names.
- Bad: `kickoff` selects one pack per project, so a DB pack collides with REST,
  event-driven and MVP packs.

## Decision outcome

Chosen: **five archetype packs + internal `base` fallback + shared
`references/data-modeling.md`**, released as `0.2.0`.

## Consequences

- Easier: any web, mobile, REST, messaging or BaaS project matches an archetype;
  relational schema design is applied consistently in `architecture` and `spec`.
- Harder: projects pinned to `0.1.0` pack names in `.kickstart.json` switch on
  upgrade to `0.2.0`.
- Must now be true: `architecture`, `spec`, `kickoff` and `mvp` reference the
  new pack names and `data-modeling.md`.

## Links

- `plugins/kickstart/stacks/`, `plugins/kickstart/references/data-modeling.md`
