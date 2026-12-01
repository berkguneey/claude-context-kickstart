# Concurrency, thread safety and resilience

Shared reference for `architecture` and `implement`. Apply whenever code handles
concurrent requests, background workers, shared state, locks or outbound I/O.

## 1. Thread safety and shared state

- **Avoid shared mutable state** across requests or threads. Prefer immutable
  objects, request-scoped instances and pure domain functions.
- When shared in-memory state is unavoidable (for example a cache or rate
  limiter), use the runtime's concurrent primitives (`ConcurrentHashMap`, atomic
  counters, channels, actor/mutex guards) and never rely on unsynchronised
  read-modify-write.
- **No check-then-act races**: across pods or processes, in-memory locks do not
  protect shared limits (campaign budgets, stock, balances). Enforce those
  invariants in the data store (atomic conditional `UPDATE`, `UNIQUE`
  constraints, optimistic version checks).

## 2. Locks, pools and backpressure

- **Never hold a database transaction or row lock across a network call**
  (outbound HTTP, broker publish, remote RPC). Commit or release first, or use
  an outbox.
- **Consistent lock ordering**: if a transaction must lock multiple rows,
  always acquire them in a deterministic order (for example ascending primary
  key) to prevent deadlocks.
- **Bound every queue and pool**: never create unbounded thread pools,
  unbounded in-memory queues, or unbounded fan-out tasks. Configure explicit
  max pool sizes (HTTP clients, DB connections, worker threads) and define what
  happens when full (reject fast with `429`/`503` or shed load).
- **Graceful shutdown**: stop accepting new work, drain in-flight requests and
  worker tasks within a bounded timeout, then close pools cleanly.

## 3. Outbound I/O resilience

- **Every outbound call needs explicit timeouts** (connect + read/overall
  deadline). Never rely on infinite or framework-unspecified defaults.
- **Retry only safe operations**: retry idempotent calls or calls carrying an
  `Idempotency-Key`, on transient failures only (network errors, `429`,
  `502`/`503`/`504`), with **exponential backoff plus jitter** and a small max
  attempt cap. Never retry `400`/`401`/`403`/`404`/`422`.
- **Circuit breakers and bulkheads**: isolate slow or failing dependencies so
  one degraded downstream cannot exhaust all request threads or DB connections.

## 4. Verification

- Cover shared invariants (usage caps, optimistic locking, idempotency keys)
  with a **parallel-request integration test** against a real store container,
  not only sequential unit tests.
- Test timeout and transient-failure paths with a fault-injecting stub.
