# Parallel investigation and independent review

Only the main agent sets scope, verifies findings, writes and reports. Subagents send messages and never create files in the project.

## Decide whether to split

| Situation | Action |
| --- | --- |
| One UI with a shared layout and a handful of screens | Work locally. |
| Separate products or frontends with their own styles | One read-only scout per UI. |
| One large UI | Split by question: page shells and layout; forms, tables and data; states, interaction and copy. Don't split by folder count. |
| User asks for subagents | Do so within permissions, even on a small project, but split by question. |
| No subagents, no permission, or sensitive source | Work locally and mention any real loss of coverage. |

Two or three scouts are usually enough. Prefer fresh contexts and a read-only role with real tool limits; a prompt is not a sandbox. Scouts don't delegate further.

## Run it once

1. **Survey the shared sources first.** Find the token files, base layout and component library yourself. Run the inventory once and give each scout only the relevant lines. Otherwise every scout rediscovers the same stylesheet.
2. **Dispatch together.** Fill the [scout brief](../templates/scout.md) for each scope with an absolute root. Don't include your own conclusions.
3. **Continue meanwhile** with recorded intent or an unassigned surface.
4. **Merge by decision, not by report.** Put answers to the same question side by side, such as button hierarchy or empty states. Agreement across independent surfaces supports a project-wide rule. A difference becomes a scoped rule or an open conflict. Don't settle it by majority vote.
5. **Verify** each cited file for the rules you keep. Fill a failed scope locally or report it as uninspected.

## Review the draft

Use a fresh reviewer after parallel work, when competing styles aren't settled by a written decision, or on request. Send the [reviewer brief](../templates/reviewer.md) with the exact draft, but no scout reports, score or expected verdict. Verify every finding before acting on it, and recheck the passages you changed.

If no reviewer is available, do the same pass yourself and call it a self-check. If the user required an independent review, stop before saving and report that instead. Silence, a timeout or an unchecked area is not approval.
