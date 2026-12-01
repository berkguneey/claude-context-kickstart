# Model guidance: step down, never up

The user's own model choice is the ceiling. This plugin never selects a model
and never suggests one more capable than the session is already on. It only
points out phases where a smaller model is enough, so the user can save usage
if they want to.

Claude cannot run `/model` itself. The user does, so every suggestion is a
sentence they can ignore.

## Why this is advice and not automation

- A skill's `model` front matter applies for the turn in which the user types
  the skill's command. An interview lasts many turns, so the override would end
  after the first answer.
- `kickoff` runs the other skills through the Skill tool. When Claude runs a
  skill, the session keeps its model.
- A fixed alias such as `sonnet` would move a user who runs a smaller model up,
  which breaks the ceiling rule.

## Phases

The weights are the author's judgment, not a benchmark.

| Skill | Work | Suggestion when the session model is above Sonnet-class |
| :- | :- | :- |
| `discover`, `constraints` | structured Q&A, summarising answers | a Sonnet-class model is enough |
| `spec`, `adr` | drafting criteria and records from answers | a Sonnet-class model is enough |
| `claude-md` | mostly mechanical: commands, lint rules | a Sonnet-class model is enough |
| `architecture`, `plan` | trade-offs, boundaries, risk | say nothing; the user's model fits |
| `implement`, `mvp` | slice-by-slice code, tests and constraint checks | say nothing; the user's model fits |
| `context-sync` | reasoning over diffs against documents | say nothing; the user's model fits |
| `kickoff` | routing | not applicable |

## When to suggest

Suggest only if all of these hold:

1. You know from your own instructions that you are running on a model above
   Sonnet-class. If you are unsure which model you are on, say nothing.
2. The phase is marked "enough" in the table.
3. The user has not already declined or ignored this suggestion in the session.
4. The user has not said they want a fixed model.

## How to say it

One line, at the start of the phase, then carry on without waiting:

> This phase is mostly structured Q&A, so a Sonnet-class model is enough. To use
> less of your allowance, run `/model sonnet` now; you are on Opus, and `/model
> opus` takes you back before the architecture phase.

Name the model the session is actually on, so the user can return to exactly it.
Do not ask a question with a picker, do not block on the answer, and never say
the user "should" switch.

## When the phase after a step-down is a heavy one

If the user switched down for a light phase and the next phase is
`architecture`, `plan` or `context-sync`, say once that the next phase involves
more trade-off reasoning and that switching back to the model they were using is
their call. Do not suggest any model above the one they were on originally.

## Never

- Never suggest a model more capable than the one the session started on.
- Never claim savings in numbers. Usage depends on the plan, the model and the
  conversation, and none of it was measured here.
- Never repeat the suggestion after the user ignored it.
- Never mention models in a document you write for the project.
