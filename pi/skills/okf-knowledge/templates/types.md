# Concept types

There is no central OKF type registry; the `type` value is free text. The
table below lists commonly useful types, the body sections that fit each, and
an illustrative Concept ID. Pick the row that matches the concept you are
writing; if none fits, invent a short descriptive type (never reuse a similar
one for a different responsibility). When the target bundle already exists,
reuse the `type` values it already uses.

| `type` value                                                                                    | Use for                                                                           | Recommended body sections                                 | Example Concept ID                                         |
| ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | --------------------------------------------------------- | ---------------------------------------------------------- |
| `Business Domain`                                                                               | A subject area of the product                                                     | Overview, Key entities, Rules that apply, Relationships   | `domains/<domain>`                                         |
| `Glossary Term`                                                                                 | One domain term                                                                   | Short definition paragraph + links                        | `glossary/<term>`                                          |
| `Business Rule`, `Rule`, `Validation Rule`, `Retrieval Rule`, `Permission Rule`, `Display Rule` | One constraint / gating / scoring / presentation rule                             | Current Behavior, Rules, Exceptions, Relationships        | `rules/<status-transitions>`, `rules/<dedup-rule>`         |
| `Workflow`                                                                                      | An end-to-end flow                                                                | Trigger, Preconditions, Steps, Outcomes, Failure handling | `workflows/<import-flow>`, `workflows/<notification-flow>` |
| `Calculation`                                                                                   | Formulas and derived metrics                                                      | Formula, Inputs, Edge cases, Precision, Relationships     | `calculations/<metric>`                                    |
| `Data Contract`                                                                                 | Schema / payload invariant shared across layers                                   | Contract, Fields, Invariants, Consumers                   | `data-contracts/<entity-hierarchy>`                        |
| `Integration`                                                                                   | An external boundary (messaging, queues, identity providers, third-party APIs, …) | Contract, Auth, Payloads, Failure modes                   | `integrations/<external-system>`                           |
| `Architectural Layer`, `Service`, `API Surface`                                                 | System structure / request pipeline / presentation surface                        | Overview, Current behavior, Ordering / layering rules     | `architecture/<request-pipeline>`, `api-surface/<surface>` |
| `Reference`, `Runbook`                                                                          | Meta documentation, operating playbooks                                           | Whatever fits; keep it navigable                          | `AGENTS` (bundle conventions guide)                        |

Granularity rules (apply before choosing a type):

- One concept = one stable unit of knowledge (a rule, a flow, an entity, a
  contract). Never one concept per source file.
- Split when parts have different identity, lifecycle, or canonical resource;
  merge only when they are fragments of one concept.
- Prefer `Business Rule` for a single invariant; use the more specific
  `Validation Rule` / `Display Rule` / … only when the distinction is itself
  the knowledge.
