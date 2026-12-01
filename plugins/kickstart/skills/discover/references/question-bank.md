# Discover question bank

Use this bank only for items you cannot propose from the intake, the
repository or the domain brief. Draft first; ask only what is left, grouped in
one picker of at most three questions.

Each entry: the question, why it matters, an option set when one exists, and a
follow-up probe. Options are starting points; adapt them to earlier answers.
The recommended option is always first and must be justified from this
project's answers, never generically.

## 1. Problem

- Ask (plain text): "In one or two sentences: what problem does this solve, and
  for whom?"
- Why: everything downstream is judged against this sentence.
- Probe: "What do they do today instead, and what does that cost them?" If the
  answer is "nothing exists", ask what the closest workaround is.

## 2. Primary user

- Options (when the answer to 1 named a role): confirm the role / name a
  different primary user / "Not sure yet".
- Why: a single primary user keeps scope honest.
- Probe: "Describe the moment they would open this."

## 3. Other stakeholders

- Ask: "Who else is affected or has to say yes?" (operators, finance, support,
  compliance, other teams).
- Why: hidden stakeholders create late constraints.
- Skip if the answer to 2 already covered it.

## 4. Core jobs

- Ask: "What are the (up to three) things a user must be able to do for this to
  be worth shipping?"
- Phrase as verbs: "place an order", not "order management".
- Probe: "If only one of these worked, which one?"

## 5. First-release scope

- Present the jobs from 4 as a list. Options: keep as is / cut one / add one.
- Why: separates the first release from the dream.

## 6. Non-goals

- Present three plausible non-goals inferred from the answers so far as a
  multi-select, for example "No admin UI in v1", "No multi-tenant support",
  "No migration of legacy data". The user selects, edits or adds.
- Why: non-goals prevent the most scope creep per line written.
- If the user selects none: ask "What would you refuse if a stakeholder asked
  for it next week?"

## 7. Success metrics

- Ask per metric: name, how measured, baseline, target, by when.
- Good: "Checkout completion rate, from analytics events, 61% today, 70% by Q3".
- Weak but acceptable: "Support tickets about X go down". Record baseline and
  target as Open Questions.
- Never propose numbers. Offer to leave target open.
- Why: unmeasured goals cannot be checked by `context-sync` or a review.

## 8. Riskiest assumption

- Ask: "What is the one thing that, if it turned out wrong, would make this
  project not worth doing?"
- Options if the user is stuck: demand risk (nobody wants it), feasibility risk
  (we cannot build it), adoption risk (people will not switch), viability risk
  (it will not pay for itself), "Not sure yet".

## 9. Glossary

- Ask: "Which words would a new teammate misread?" Keep to terms with a
  meaning specific to this project. Maximum eight entries.

## Brownfield variant

For each question, first present what the repo suggests with evidence, for
example:

> README says: "A service that accepts orders and publishes order events."
> (inferred: README.md) Is that the problem statement you would sign?

Options: yes as written / edit it / Not sure yet. Do not ask the user to
retype what the README already says.
