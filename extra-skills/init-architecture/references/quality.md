# Parent quality gate

Score the proposed document, not the repository, scouts or number of sections. Use the same rubric for new maps, revised maps and an existing map that may need no edits. Keep `dimension | points | evidence or gap` in working notes. Include scores in the final reply if requested or if a material issue remains, never in the map.

## Non-negotiable checks

Stop on an unsafe target, changed baseline, unresolved merge, missing write authority or required review that cannot be performed. Do not write an unsupported material claim, a leaked secret, a known broken navigation link, a false guarantee or an invented dependency. A good total cannot override these checks.

For **each topology assertion**, locate a bootstrap, launch target or deployment binding that establishes it. Different languages don't prove different processes; matching parameter names don't establish shared infrastructure. Without wiring evidence explicitly leave process placement and connectivity unknown. Before scoring, challenge every “only”, “always”, “cannot” or “must” with a counterexample.

**Missing connection test:** if producer and consumer contracts don't match, follow each trace only as far as the visible interface. Ask whether an uninspected translator, alternative consumer or injected implementation could change the answer. If so, report “no matching connection is visible; the end-to-end outcome is unverified.” Do not claim universal success **or failure**, predict the result of a hypothetical delivery or prescribe a fix. Apply this to summaries, diagrams, decisions and the final reply too. An unverified material connection caps Evidence at 1; asserting its outcome scores 0 and blocks the draft.

Validate structure using `scripts/check.py` when available. Resolve each error or verify a false positive against the original text. Warnings require inspection, not automatic rewrites. Preserve valid legacy formatting. If tooling is unavailable, check the same items manually. Neither a clean tool run nor a reviewer verdict certifies the facts.

## Score each dimension once

| Dimension | 2 — verified | 1 — usable but incomplete | 0 — missing or misleading |
| --- | --- | --- | --- |
| Navigation | A contributor can locate the entry, owner and relevant consumer for a typical change. | An anchor requires avoidable searching. | No reliable starting point. |
| Boundaries | Responsibilities, source dependencies and relevant state or external boundaries are clear. | A secondary ownership question is unresolved. | A central boundary is omitted or reversed. |
| Behavior | A real trace explains the result and material variants, including what the caller can know. | A secondary path lacks a useful detail. | The main path or result is absent or false. |
| Evidence | Important claims have stable anchors; policy, enforcement, exceptions and uncertainty are distinguished. | An important but bounded uncertainty remains explicit. | A material claim is speculative or contradicts available evidence. |
| Maintenance | The views agree, detail earns its place and any valid local knowledge survives. | Some duplication or avoidable ambiguity remains. | Conflicting views, template residue or lost rationale. |

No automatic points for headings, diagrams, tools or extra agents. Apply the criteria to the actual shape: for a collection, trace distribution to its consumer; for a single pure function, input → return can fully explain behavior. No ADR or separate process is required.

## Decide and recheck

Target **8/10 or higher with no zero**. Below that, revisit only the weakest claims and rescore after a focused pass. Use less detail rather than inventing answers. A clearly bounded gap is better than a false promise. If a necessary fact cannot be established, report the specific missing evidence and leave the target untouched when the map cannot meet the gate. If an accurate existing map already meets it, don't edit for points. Confirm the saved bytes match the reviewed draft and check the diff against the initial working copy.

Example: `2 + 2 + 2 + 1 + 2 = 9/10` for a service whose producer is mapped but downstream delivery is owned outside the repo and unverified. Explicitly stop at publication. `2 + 2 + 0 + 2 + 2 = 8/10` still fails if the main result is missing; a high total never compensates for a zero.
