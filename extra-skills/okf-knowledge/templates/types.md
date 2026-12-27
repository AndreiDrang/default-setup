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
| `Calculation`                                                                                   | Formulas and derived metrics documented without an executor                       | Formula, Inputs, Edge cases, Precision, Relationships     | `calculations/<metric>`                                    |
| `Attested Computation`                                                                          | A sanctioned computation an agent may run with declared parameters only (SPEC §10) | Computation (exactly one fenced block), Rules, Relationships | `computations/<value-name>`                                |
| `Data Contract`                                                                                 | Schema / payload invariant shared across layers                                   | Contract, Fields, Invariants, Consumers                   | `data-contracts/<entity-hierarchy>`                        |
| `Integration`                                                                                   | An external boundary (messaging, queues, identity providers, third-party APIs, …) | Contract, Auth, Payloads, Failure modes                   | `integrations/<external-system>`                           |
| `Architectural Layer`, `Service`, `API Surface`                                                 | System structure / request pipeline / presentation surface                        | Overview, Current behavior, Ordering / layering rules     | `architecture/<request-pipeline>`, `api-surface/<surface>` |
| `Reference`, `Runbook`                                                                          | Meta documentation, operating playbooks                                           | Whatever fits; keep it navigable                          | `AGENTS` (bundle conventions guide)                        |

`Attested Computation` preconditions — all must hold (SPEC.md v0.3 §10;
the sanctioned-source rule follows the official `okf-generate` skill):

- The computation comes from a sanctioned source (an approved query file,
  model, or the owner) and is copied exactly, then cited in `sources`. Never
  write or edit the computation yourself; the agent only fills `parameters`.
- `runtime` is required for this type (§10.2); it defines what `parameters`
  mean.
- Without an `executor` or `attester`, omit those fields and state in the
  body that the computation cannot be attested yet — do not point at files
  that do not exist. Consumers must not show a value as attested without
  `runtime` and `attester` (§10.2).
- Keep descriptive formulas as `Calculation`: converting an existing
  `Calculation` is only warranted when a sanctioned, executable computation
  with a real executor/attester path exists.

Granularity rules (apply before choosing a type):

- One concept = one stable unit of knowledge (a rule, a flow, an entity, a
  contract). Never one concept per source file.
- Split when parts have different identity, lifecycle, or canonical resource;
  merge only when they are fragments of one concept.
- Prefer `Business Rule` for a single invariant; use the more specific
  `Validation Rule` / `Display Rule` / … only when the distinction is itself
  the knowledge.

Deprecated concept left at the old path after a move (§5.4). Keep the
original `type`, `generated` and `verified`, list the file under
`# Deprecated` in its index, and point all other links at the new path:

```markdown
---
type: Business Rule
title: Order limit
description: Moved to the order-size-limit rule.
generated: { by: "<tool>/<model>", at: "2026-06-17T00:00:00Z" }
status: deprecated
superseded_by: /rules/order-size-limit.md
---

# Order limit

Moved to [Order size limit](order-size-limit.md), because the rule limits the
size of one order, not the number of orders.
```
