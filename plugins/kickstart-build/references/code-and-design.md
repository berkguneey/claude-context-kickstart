# Code and design hygiene

Shared reference for `implement` (and optional complement to `engineering-rules`
when that plugin is not installed). Focuses on maintainable boundaries,
pragmatic design patterns and honest error handling.

## 1. Boundaries and dependency direction

- **Keep domain logic independent of frameworks and transport**: core business
  rules (pricing, eligibility, discount math, state transitions) should live in
  pure, framework-free functions or domain types that can be unit-tested
  without booting HTTP servers or databases.
- **Thin entry points**: HTTP controllers, CLI handlers and message consumers
  parse/validate input, call a domain or application service, and map the
  result or error to the boundary contract.
- Respect the module and bounded-context boundaries in
  `docs/context/ARCHITECTURE.md`: never reach directly into another module's
  internal tables or private helpers.

## 2. Design patterns without over-engineering

- **Use a pattern only when a real axis of variation exists today:**
  - *Strategy / Registry* when multiple variants share a contract (for example
    percentage vs fixed-amount campaign calculators, payment providers).
  - *Factory / Builder* when constructing complex valid domain objects with
    enforced invariants.
  - *Adapter / Port* at true external boundaries (payment gateway, catalog
    client, clock/time source) so tests can substitute deterministic stubs.
- **Avoid speculative abstraction**: do not add single-implementation
  `*ServiceImpl` interfaces, generic repository wrappers over an ORM, or
  multi-layer pass-through DTOs when a direct class or function is clearer.

## 3. Clarity, errors and observability

- Prefer small, cohesive functions with explicit inputs and return types, early
  returns over deep nesting, and names that match the `PRODUCT.md` glossary.
- **Fail loudly and specifically**: never swallow exceptions with empty catch
  blocks or return `null` on unexpected failure. Translate domain errors into
  stable, documented boundary error codes (for example RFC 9457 problem
  details).
- **Structured logging**: log once at the boundary with correlation/request ID
  and domain identifiers (`campaignId`, `orderId`); never log secrets, tokens,
  passwords or raw PII.
- Validate untrusted input at the boundary (types, ranges, lengths, allowed
  enums) and make invalid domain states unrepresentable in types where
  practical.
