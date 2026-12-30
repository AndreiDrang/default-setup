# Refresh without losing local knowledge

Read the current file end to end before drafting. Treat the working copy, including uncommitted edits, as the baseline. Do not start from a blank template.

## Check in both directions

1. **Map → repository.** Verify named paths, entry points, component ownership, flows, diagrams, decisions, constraints and open questions. For a missing path, search for the symbol, caller, successor or moved document before declaring a removal.
2. **Repository → map.** Inspect the current workspace, entry points, integration registrations, build and deployment definitions and boundary checks. Look for changes the old text could never reveal, such as a second consumer, a new product or a removed guard. Inspect the working tree, not just committed files.

Git history can help explain moves or date a decision. A diff since the last map change is a lead, not proof of completeness. Don't require a Git history or assume that the old map was correct.

## Decide the smallest correct edit

| Finding | Action |
| --- | --- |
| Accurate and useful | Keep the wording, heading, anchors, comments and formatting. No churn for stylistic preference. |
| Moved responsibility | Follow its callers, update the owner and path, then check every flow, diagram, table and reference that names either side. |
| New significant boundary | Insert it where a reader needs it. Extend a flow only if the handoff or result changed. |
| Confirmed removal | Remove obsolete current-state claims and dangling references. Preserve relevant rationale and supported compatibility paths. |
| Guard removed but a decision still applies | Keep the policy and its source; remove the enforcement claim. If no policy exists, describe only a supported pattern. |
| Previously unknown fact now verifiable | Replace the gap with a direct statement and an anchor. Remove an empty unknowns section. |
| Conflict between intent and implementation | Keep both if material. Identify the source of the intent and the scope of the exception. Don't rewrite an ADR or choose a new design. |
| Human explanation can't be reconstructed from code | Preserve it unless contradicted. If its applicability is uncertain, distinguish historical context from current behavior. |
| Unrelated refactor, version bump or equivalent terminology | Leave the map unchanged unless it invalidates a claim or navigation anchor. |

If the architecture changed substantially, update the affected sections together. Reorganize only where the current structure would mislead; do not normalize the document to a template. If a necessary correction would undo an ambiguous local edit, ask about that conflict rather than overwriting it.

## Before finishing

Search for old names, reverse arrows, obsolete owners and references to removed sections. Check that the summary, map, flow and decision notes tell the same story. Preserve the file's existing newline convention. Compare the final edit to the working copy you started with, not just `HEAD`. If applying the same evidence again would change the document, remove the source of churn (for example a scan timestamp).
