# Concept types used in this repository's bundle

There is no central OKF type registry; the `type` value is free text. The
table below lists the types the current `okf/` bundle actually uses, the body
sections that fit each, and one real file as the canonical example. Pick the
row that matches the concept you are writing; if none fits, invent a short
descriptive type (never reuse a similar one for a different responsibility).

| `type` value | Use for | Recommended body sections | Real example in `okf/` |
|---|---|---|---|
| `Business Domain` | A subject area (emissions, portfolios, …) | Overview, Key entities, Rules that apply, Relationships | `okf/domains/emissions.md` |
| `Glossary Term` | One domain term | Short definition paragraph + links | `okf/glossary/token.md` |
| `Business Rule`, `Rule`, `Validation Rule`, `Retrieval Rule`, `Permission Rule`, `Display Rule` | One constraint / gating / scoring / presentation rule | Current Behavior, Rules, Exceptions, Relationships | `okf/rules/emission-status-transitions.md`, `okf/rules/news-event-dedup.md` |
| `Workflow` | An end-to-end flow | Trigger, Preconditions, Steps, Outcomes, Failure handling | `okf/workflows/notification-fanout.md`, `okf/workflows/portfolio-report-import.md` |
| `Calculation` | Financial math | Formula, Inputs, Edge cases, Precision, Relationships | `okf/calculations/portfolio-valuation-and-twr.md`, `okf/calculations/yield-to-maturity.md` |
| `Data Contract` | Schema / payload invariant shared across layers | Contract, Fields, Invariants, Consumers | `okf/data-contracts/instrument-polymorphic-hierarchy.md` |
| `Integration` | An external boundary (Telegram, Cloudflare, OAuth, …) | Contract, Auth, Payloads, Failure modes | `okf/integrations/telegram-bot.md`, `okf/integrations/cloudflare-queues.md` |
| `Architectural Layer`, `Service`, `API Surface` | System structure / request pipeline / presentation surface | Overview, Current behavior, Ordering / layering rules | `okf/architecture/request-pipeline.md`, `okf/api-surface/json-api-and-ssr.md` |
| `Reference`, `Runbook` | Meta documentation, operating playbooks | Whatever fits; keep it navigable | `okf/AGENTS.md` |

Granularity rules (apply before choosing a type):

- One concept = one stable unit of knowledge (a rule, a flow, an entity, a
  contract). Never one concept per source file.
- Split when parts have different identity, lifecycle, or canonical resource;
  merge only when they are fragments of one concept.
- Prefer `Business Rule` for a single invariant; use the more specific
  `Validation Rule` / `Display Rule` / … only when the distinction is itself
  the knowledge.
