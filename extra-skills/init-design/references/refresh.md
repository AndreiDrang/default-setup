# Refresh without losing design intent

Read the whole working copy first, including uncommitted edits. Someone may have written the reasons down only here. Patch it; don't rebuild it from a template.

## Check in both directions

1. **Document → repository.** Verify named files, components, tokens, values, theme behavior and prohibitions. If a path is gone, look for its successor before removing the rule.
2. **Repository → document.** Look for what the text can't reveal: a new shared component, a second theme, a replaced style entry point, a surface type that didn't exist before. Compare the current tree, not only a Git diff.

## Decide the smallest correct edit

| Finding | Action |
| --- | --- |
| Accurate and useful | Leave the wording, heading and order alone. |
| File or component moved | Update every mention. Check that the example still shows what the text claims. |
| Token value changed at the source | Update the copy, or replace it with a pointer if it keeps drifting. |
| Token renamed | Update references and prose together. |
| Rule contradicted by one page while others follow it | Keep the rule and treat the page as an exception. Mention it only if agents may copy it. |
| Rule contradicted by most current pages, or by the only page it describes | Check for recorded intent. If the rule is written policy, keep it and describe the gap. If it only described practice, correct it. |
| Migration under way | Say which style new work uses and where the old one remains, if evidence settles that. |
| Human rationale, audience or brand note | Keep it unless contradicted. Source code can't confirm or refute it. |
| Generic filler | Remove it if it guides no decision. Don't remove a specific rule because its evidence is hard to find; report it as unverified. |
| Useful rule missing | Add it where a reader would look. |
| No UI found any more | Don't replace the document with a fallback. Report it and ask. |

Don't rename headings, add front matter or reorder sections to match the public format unless asked to convert. When converting, carry every valid rule over and report anything dropped.

A request to “rewrite” or “regenerate” an existing file permits a new structure, not loss of knowledge. Keep still-valid rules and rationale, and list what was removed in the reply.

## Before finishing

Search for old names and values. Check that examples, tokens and rules tell the same story. Keep the newline convention. Compare against the working copy you started with, not `HEAD`. If a second refresh would change the text again without new evidence, remove the cause, such as a date or a count.
