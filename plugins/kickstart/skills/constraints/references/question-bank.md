# Constraints question bank

Use this bank only for items you cannot propose from the intake, the
repository or the domain brief. Draft first; ask only what is left, grouped in
one picker of at most three questions.

Options are starting points. The recommended option comes first and its
rationale must cite this project's earlier answers. Never offer a numeric
target as an option; offer buckets and let the user state the number.

## 1. Deadline and milestones

- Options: fixed external date / soft internal target / no deadline / Not sure
  yet.
- Probe for fixed date: "What happens if it slips by a month?" The consequence
  is the constraint, the date is just the trigger.

## 2. Team

- Ask: "Who builds and runs this?" Capture size, roles, on-call expectations,
  and skills the team lacks.
- Probe: "Is anyone expected to learn a new technology on this project?" That
  is a delivery risk worth writing down.

## 3. Deployment target

- Options: managed cloud / Kubernetes you operate / VMs or on-prem / Not sure
  yet.
- Follow-ups, one at a time: environments (dev, staging, prod), release
  cadence, who approves production changes.

## 4. Scale and load

- Options as order-of-magnitude buckets for the dimension being asked (users,
  requests per second, events per second, stored volume): small / medium /
  large / Not sure yet. Define the buckets in the question in the user's
  units, not yours.
- Always ask for the **peak** shape as well: steady, daily peak, or bursty.

## 5. Availability and latency

- Ask whether there is an agreed target or only an aspiration.
- If a target exists: metric, number, window, measurement tool. If not: Open
  Question, and note that no SLO exists yet.

## 6. Data

- Ask what classes of data are stored: none sensitive / personal data /
  payment data / health data / other.
- Follow-ups: retention period, deletion obligations, residency.

## 7. Compliance and security

- Ask which regimes apply: GDPR, PCI DSS, SOC 2, HIPAA, ISO 27001, sector
  rules, none, Not sure yet. Multi-select.
- Follow-ups: authentication mechanism required (SSO, mTLS, API keys), where
  secrets live, audit logging obligations.
- Do not claim compliance of the project; record obligations only.

## 8. Budget

- Ask whether there is a ceiling on infrastructure or licences. Record the
  ceiling as the user states it, with currency and period.

## 9. Integrations and mandates

- Ask: "Which existing systems must this talk to, and which technologies are
  mandated or banned?"
- Record each with the reason the user gives. A mandate without a reason is
  recorded as such.

## Hard constraint vs preference

For every item, make sure the document says which it is. If the user is not
sure, ask: "If this were violated, would the project be blocked or merely
worse?"

## Brownfield variant

Pre-fill from evidence and ask to confirm: CI provider and steps, container
base images, IaC directory, runtime versions, health-check endpoints, existing
alert rules. Mark each `(inferred: <path>)`.
