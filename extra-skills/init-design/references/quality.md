# Quality gate

Judge the document, not the quality of the product's design. Apply it to new, patched and unchanged documents. Keep the score in working notes; report it if asked or if something important remains open.

## Blocking checks

Don't save a document with any of these:

- an invented token, component, breakpoint, audience or brand value;
- a legacy or one-off style presented as the standard;
- a value that differs from its source, or a copied palette without a named source;
- a “must” or “never” that a current shared page contradicts without explanation, or that only rests on something being absent;
- a canonical example that doesn't exist or doesn't show what the text says;
- a claim of accessibility compliance based on source alone;
- lost human rationale, a leaked secret or an unsafe or changed target.

Run `scripts/check.py`. Fix every error in a new document or in passages you changed, and inspect every warning; missing-path warnings usually mean a wrong example. On `refresh`, don't rename headings or restructure just to clear an error that was already there. Report it. A clean run says nothing about whether the rules are true.

## Try the document

Choose two realistic requests for this product: one small edit to an existing screen and one new screen or state. For example, “add a status filter to the orders list” and “show an error when the export fails”. Using **only the draft**, answer:

1. Which file do I open first, and which component do I reuse?
2. What should it look like next to its neighbors, including emphasis and spacing?
3. What happens when it is empty, invalid or slow?
4. What would be an obvious mistake here?

Open the named files and check the answers. A question the project itself doesn't answer is a gap to state, not a rule to invent.

## Score

| Dimension | 2 | 1 | 0 |
| --- | --- | --- | --- |
| Evidence | Rules match current source; exceptions and unknowns are visible. | A minor claim is broader than its proof. | A central rule is unsupported or false. |
| Decisions | Both trial requests can be answered specifically. | One needs avoidable searching. | Mostly description or generic advice. |
| Examples | Paths resolve, are typical and say what to copy. | One is weak or a main surface lacks an example. | Missing, broken or legacy examples. |
| Coverage | The main surfaces, states and themes that exist are addressed. | A secondary one is missing. | A main surface or theme is ignored. |
| Economy | Each line earns its place and rules appear once. | Some repetition or detail that will age. | A class dump, catalog or filler. |

Require **8/10 with no zero** and no blocking finding. Revise the weakest part and check again; don't add text for points. For a small UI, a short document can score 10.

For the no-evidence fallback skip the score. Check that the search covered the likely locations and that the text claims nothing else. If the gate can't be met, leave the target untouched and report what is missing.
