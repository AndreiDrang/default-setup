# What earns space in the map?

Use these decisions to select content, not to classify every directory. Keep the reasoning in working notes; the document describes the repository, not the selection process.

## Choose the reader's starting point

Ask what a contributor is most likely to misunderstand. Choose **one** base shape by the hardest navigation problem, not the language, line count or framework.

| If the reader needs to know… | Shape | What to emphasize |
| --- | --- | --- |
| Which of several products, packages or artifact families owns a change? | Workspace | Consumers, shared contracts, dependency direction and independence. |
| How do parts of one product cooperate across meaningful boundaries? | System | Ownership, runtime handoffs, external dependencies and completion semantics. |
| Where is the entry point, what does it delegate, and what comes out? | Compact | One short path from input to outcome, plus any non-obvious constraint. |

Tie-breakers:

- A single application split into build packages is usually a **system**, not a catalog of packages. A library suite with independent public surfaces may need a **workspace** map even without deployment units.
- A small webhook that queues work for a different process can need a **system** map. A large static data set with one publication path can stay **compact**.
- For a mixed workspace, start with the shared map. Zoom into a product only to explain a consequential crossing. Don't concatenate templates.
- On refresh, keep the current layout if it answers these questions. Borrow a missing idea, not a new outline.

## Pick the details that change a contributor's next step

1. **Component or detail?** Promote a responsibility if a reader would start a change there, if it owns a contract or state, or if work crosses a significant boundary there. Otherwise name it inside its owner or leave it to local docs. Group siblings with the same role unless their differences matter.
2. **Which flow?** Start with the operation that best connects the major responsibilities. Add another only if it reveals a different trigger, ownership transfer, failure boundary or delivery path. Ten endpoints using the same pipeline need one explanation.
3. **Which constraint?** Include a rule if violating it would cross an architectural boundary or invalidate a real assumption. A naming convention or a preference for a formatter belongs elsewhere.
4. **Which shared concern?** Describe a mechanism once if changing it requires understanding multiple components. Prefer a short local note for a component-specific detail.
5. **Which uncertainty?** If two plausible answers lead a contributor to different code, owners or contracts, state exactly what is unknown. Otherwise omit the unsupported claim.
6. **Diagram or prose?** Use a diagram for fan-out, cycles or competing paths that prose obscures. A single linear flow rarely needs both a diagram and a numbered list.

## Represent a recorded architecture decision

Look for an ADR (architecture decision record), design note or rationale in the existing map. Check its scope, status, references to replacements and whether the implementation matches it. Don't infer a decision from a tool being present.

| Evidence | Treatment |
| --- | --- |
| Accepted and implemented | Summarize the choice and its lasting consequence near the affected boundary. Reference the source for alternatives and trade-offs. |
| Accepted but only partly implemented | Describe the actual boundary first, then the intended one and the observed exception. Don't mark implementation complete or assume the decision was revoked. |
| Proposed or rejected | Not current architecture. Mention only if needed to avoid confusion about a live boundary; label the status. |
| Superseded or deprecated | Follow the replacement. Keep history only if it explains a remaining compatibility path or migration. Deprecation alone doesn't mean removal. |
| Code with no recorded rationale | State the behavior. Don't attribute motives, dates, alternatives or approval status. |

A useful sentence has the form **choice → documented reason → consequence for a future change → source**. Omit unknown parts. Keep the ADR authoritative; don't create, update or reproduce decision records as part of this skill.
