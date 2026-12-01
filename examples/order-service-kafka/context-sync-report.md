# Example context-sync report (fictional)

What `/kickstart:context-sync` prints after the first feature. The service and
the commit hashes are invented. Nothing is changed until the developer answers
each finding.

```text
context-sync: baseline a1b2c3d (2026-04-20) .. HEAD 9e8d7c6, 14 commits
Uncommitted changes: none

Checked: ARCHITECTURE.md, CONSTRAINTS.md, CLAUDE.md, spec 001
Not checked: PRODUCT.md (intent, review by asking)

 # Doc               Section            Drift          Evidence                                    Confidence
 1 ARCHITECTURE.md   Messaging contracts missing       new topic order.order.cancelled.v1 in        high
                                                       src/main/resources/application.yml (commit 7f3a1b2)
 2 ARCHITECTURE.md   Containers         stale          Dockerfile now builds from a distroless      medium
                                                       image; doc says "Spring Boot app" only
 3 CLAUDE.md         Commands           stale          Makefile target `it` replaced the docker     high
                                                       compose command (commit 5c2d9e0)
 4 spec 001          status             stale          AC-1..AC-6 each have a passing test          medium
                                                       (PlaceOrderIT); status is still approved
 5 ADR 0006          decision           decision       connector replaced by polling relay in       high
                                                       commit 9e8d7c6, reversing ADR 0006

Dismissed as false positives:
- pom.xml: test-only dependency added (testcontainers), docs do not list test tools.

Finding 1 of 5
  Proposed patch to docs/context/ARCHITECTURE.md (Messaging contracts):
  + | `order.order.cancelled.v1` | orderId | order-service | Fulfilment | Avro, `OrderCancelled` | 7 days |
  Apply / edit / skip / record as open question?
```

Finding 5 is the one ADRs exist for: the skill does not edit ADR 0006. It offers
`/kickstart:adr supersede 6` so the reversal is recorded with its reason, and
only then changes ADR 0006's status line.
