# kickstart

Short, verified project context for Claude Code. One message shows the exact text of
`PRODUCT.md`, `CONSTRAINTS.md` and a lean `CLAUDE.md`; you approve once and it is written.
It works on empty folders and existing code, and never overwrites an existing file.

Start with `/kickstart:kickoff`. The skills are `kickoff`, `context-sync`, `spec`, `adr` and
`claude-md`. Planning and building live in the `kickstart-build` add-on. Full documentation:
[../../README.md](../../README.md).

```text
/plugin install kickstart@context-kickstart
```
