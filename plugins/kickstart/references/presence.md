# Presence: visible, and never in the way

Two goals. The user can tell the plugin is active, and a skill that Claude chose
from an ordinary prompt never takes over the conversation.

## Look: tag, progress, chip, receipt

Claude Code draws messages as Markdown, so the look uses Markdown only. It does
not use ANSI colour codes, which this plugin has not tested and which may appear
as raw characters. Inline code is drawn in the theme's code colour and bold is
drawn bold, so those two carry the look.

```text
`kickstart ▸ discover` **2/3 · Review draft**
```

- **Tag**: `kickstart ▸ <skill>` as inline code (in backticks), as the **very
  first characters on line 1** of every message written under a skill — never
  put a greeting, transition or hand-off sentence before it (even when
  `kickoff` transitions into the next phase). The message that ends your turn
  must start with it; a one-line note between tool calls may leave it out.
- **Progress**: in bold right after the tag when the total is known, as
  `n/N · Topic`. `kickoff` shows phases: **phase 2/4 · Constraints**. When the
  total is not known, show the topic only.
- **Picker chip**: the interface highlights the `header` of a question. Put the
  progress there, 12 characters at most, for example `2/3 Review`.
- **Receipt**: the tag and path as inline code, then the counts in bold:
  `kickstart ▸ wrote docs/context/PRODUCT.md` 58 lines · **3 open questions**.
- One glyph (`▸`) everywhere, no emoji, and at most those two styles in a
  message. The exact colours depend on the user's theme and terminal.

Stop using the tag when the skill finishes or the user leaves it.

## Language

Messages follow the language of the user's first message; the receipt line and the
tag stay as written. Documents are always English
(`doc-conventions.md`, Language).

## Activation gate

Skills are chosen by Claude from the user's prompt, so no slash command is
needed. If you chose the skill yourself (the user did not type its command), your
first message is a gate, before any interview question or file read beyond what
you needed to decide:

1. The tag line.
2. One sentence saying why you started it, in the user's terms: "You described a
   new project, so I'm offering the kickoff interview."
3. One question with `AskUserQuestion`: header `Kickstart`, options
   `Yes (Recommended)` with a one-line reason, `Just continue without it`,
   `Not now`.

Outcomes:

- Yes: continue with the skill.
- Just continue, or Not now: leave the skill, write nothing, and answer the
  user's original prompt normally. Do not offer the same skill again in this
  session unless the user asks.

Skip the gate when the user typed the command, and when `kickoff` started the
phase (the kickoff gate covered it).

Gate wording per skill (`Do you want me to ...`):

| Skill | Purpose phrase |
| :- | :- |
| `kickoff` | run a short kickoff interview that writes project context docs |
| `discover` | run a short interview to define the problem, users and scope |
| `constraints` | run a short interview to capture constraints and NFRs |
| `architecture` | run an architecture interview that writes ARCHITECTURE.md and ADRs |
| `adr` | record this decision as an ADR |
| `spec` | run a short interview to write a feature spec |
| `plan` | break the spec into a plan of slices |
| `implement` | implement the planned slices test-first against the spec, contract and ADRs |
| `claude-md` | audit or generate a lean CLAUDE.md |
| `context-sync` | check the docs against the code for drift |
| `mvp` | plan (and, if you say so, build) a fast MVP on free-tier services |

## Receipts

A receipt is one line per file written or patched:

```text
`kickstart ▸ wrote docs/context/PRODUCT.md` 58 lines · **3 open questions**
```

The plugin prints it with a `PostToolUse` hook (`hooks/receipt.py`), because in two live
runs the model left out the receipt for every document it wrote. The hook reports for
the files this plugin writes (`docs/context`, `docs/adr`, `docs/research`, `docs/specs`,
`docs/plans`, and `CLAUDE.md` once the state file exists), counts the unticked
`- [ ]` items, and never blocks. So the model does not print receipts itself, which would
double them. If the user says no receipt lines appear (the hook needs `python3`, and
`KICKSTART_RECEIPTS=off` switches it off), print them yourself in the same format.

If the user chose not to write: `kickstart ▸ nothing written`. When the skill
ends: `kickstart ▸ done`.

## Leaving

If the user says stop, skip, just code, or continue normally, at any time: reply
`kickstart ▸ stopped, nothing further written`, then handle their request
normally. A stopped skill is not restarted until the user asks.

## Stay out of the way

Do not start a skill for bug fixes, refactors, small edits, single-file tasks,
or questions about how a command works. If you are unsure whether the prompt
calls for a skill, do not start it: say in one sentence that a kickstart skill
exists for it and carry on with the request.

## Limits

The tag and the gate are instructions that Claude follows, not enforced behaviour.
Claude may occasionally leave one out, and after a long conversation is compacted only
the start of a skill is kept. The receipt is the exception: it comes from a hook, which
is verified to emit in a headless run (`claude -p`, stream-json event
`system/informational`); how an interactive session draws it was not tested. The hook
ships beside the secret guard (ADR 0013).
