# Writing acceptance criteria

## Shape

```gherkin
AC-3
Given a customer with an open cart containing two items
When they submit the order with a valid payment token
Then the order is stored with status PLACED
And an OrderPlaced event is published exactly once per order id
```

- **Given**: the state that must exist. Use only what matters to the outcome.
- **When**: one action or event. If you need two, you have two criteria.
- **Then**: what an outsider can observe. `And` adds further observations of the
  same outcome.

## Good and bad

| Bad | Why | Better |
| :- | :- | :- |
| Then the service calls the repository | internal detail | Then the order can be read back with status PLACED |
| Then it is fast | not observable | Then the response arrives within the target in CONSTRAINTS.md (NFR-2) |
| When the user places an order and pays and receives an email | three actions | three criteria |
| Then an error is shown | which error | Then the response is 409 with code `ORDER_ALREADY_PLACED` (only if the user chose that code; otherwise Open Question) |

## Coverage prompts

For every behaviour, ask whether these apply and add a criterion for the ones
the user cares about, or an Open Question for the ones they defer:

- Invalid input and boundary values.
- The same request sent twice.
- Dependency unavailable or slow.
- Permissions: who may and who may not.
- Concurrent actions on the same entity.
- Partial failure midway through.
- Behaviour under the constraints in CONSTRAINTS.md that this feature touches.

The stack pack adds its own prompts (for example duplicate and out-of-order
messages for event-driven stacks).

## Numbering

`AC-n` numbers are stable identifiers: plans, tests and commits refer to them.
After approval add new numbers; never renumber or reuse a number of a dropped
criterion (mark it `dropped` instead).

## Open questions in specs

A question is `blocking` when a criterion cannot be written or tested without
the answer. Mark those explicitly so `plan` can refuse to proceed silently.
