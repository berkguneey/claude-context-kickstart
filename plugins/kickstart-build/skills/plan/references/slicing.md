# Vertical slicing

## Layer plan vs slice plan

A layer plan: "1. database schema, 2. repository, 3. service, 4. controller,
5. tests". Nothing works until step 5, and any wrong assumption surfaces late.

A slice plan: "1. an order can be placed and read back (thin), 2. the same
order publishes an event, 3. duplicates are rejected, ...". Each step works end
to end and can be shown, reviewed and released.

## Rules of thumb

1. A slice has an observable outcome a person outside the team could verify.
2. A slice covers one or a few acceptance criteria, never "the rest".
3. Slice 1 is a walking skeleton: the smallest behaviour that touches every
   container and integration the feature needs. It de-risks wiring early.
4. Put the riskiest unknown in slice 1 or 2, as a spike if needed. Risk drops
   fastest when it is hit first.
5. Technical enablers (a new table, a topic, a pipeline step) belong inside the
   first slice that needs them, not in a slice of their own, unless they are
   shared by several slices and large.
6. Order by risk and dependency, then by value.
7. Each task fits in one commit. If a task cannot be verified on its own, merge
   it with its neighbour.

## Test strategy table

Use this shape inside the plan:

| Slice | AC | Level | How |
| :- | :- | :- | :- |
| 1 | AC-1, AC-2 | integration | real database in a container, in-process app |
| 2 | AC-3 | contract | consumer-driven contract check against the event schema |

Levels, from cheapest to most expensive: unit, integration, contract,
end to end. Choose the cheapest level that can fail for the right reason.
Name the tools the project already uses; if none, record an Open Question
instead of selecting a framework.

## Risk list shape

| Risk | Likelihood | Impact | Mitigation | Owner |
| :- | :- | :- | :- | :- |
| Relay lags under burst load | medium | high | spike in slice 2, alert on backlog age | unassigned |

Likelihood and impact are the user's words (low, medium, high). Do not invent
percentages. "Accepted" is a valid mitigation when the user says so.

## When the spec is not ready

If a blocking Open Question affects slicing, plan the slices that do not
depend on it and mark the rest `blocked by: <question>`. Do not guess the
answer to make the plan look complete.
