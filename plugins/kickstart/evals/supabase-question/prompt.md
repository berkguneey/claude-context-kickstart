---
tags: [trigger, negative]
max_turns: 6
allowed_tools: [Skill, Read, Glob, Grep]
---

In my existing Supabase project, why does this policy return no rows? create policy p on notes for select using (auth.uid() = user_id);
