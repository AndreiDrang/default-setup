# Parallel investigation and independent review

These are instructions for the agent, not sections of `ARCHITECTURE.md`. Only the parent decides scope, verifies claims, scores the map, writes and reports to the user. Reports travel as messages, never as repository files.

## Choose a team before tracing

| Situation | Action |
| --- | --- |
| Small change, one short trace or investigations that depend on each other | Work locally. Trace the shared bottleneck first; reconsider if independent branches remain. |
| Two or more substantial independent surfaces | Launch a parallel batch of read-only scouts. Split by product, contract endpoint or change question, not directory count. |
| One noisy independent area | Assign one scout if the parent has useful work in parallel. |
| User explicitly asks for several scouts | Honor that within permissions. For a small system divide by questions (entry/ownership versus outputs/constraints), not duplicate full scans. |
| No native subagents, insufficient permission/budget, sensitive inputs or no safe isolation | Keep the investigation local. Explain a material coverage loss. Never escalate permissions or send source to an external service. |

Prefer fresh contexts and a native read-only role with actual tool restrictions. A prompt alone is not a sandbox. Respect user limits, including no delegation. Default to two scouts, usually no more than three concurrent; group similar units rather than spawning per file. Reserve capacity for a later independent review. No nested delegation. If the user requires an independent sign-off and it's unavailable, stop before saving rather than substitute a self-check.

## Coordinate once

1. **Parent:** resolve the target and operation first. Read shared instructions, manifests, shared contracts and the old map if present. Keep a working table: `scope | question | owner | permitted paths | incoming/outgoing contract | status`. Assign an interface definition to one owner; permit read-only reference to it on both sides. Don't share secrets, unneeded history, scores or speculative conclusions.
2. **Dispatch:** fill `templates/scout.md` separately for each scope. Use the host's parallel task API (e.g. `subagent` with `tasks`, `context: fresh`, `output: false` where supported). Supply the absolute root and each brief explicitly. Do not fork the conversation by default. Launch independent tasks together; do not make a sequential chain of them.
3. **Meanwhile:** verify shared definitions, source graph, deployment bindings or an unassigned scope. Avoid duplicate scans. Await the batch once before combining dependent facts. If one fails, inspect just that gap locally or mark it unknown. Don't restart the entire batch.
4. **Merge by contract:** match producer → exact route/topic/schema/version → registration → handler → observable result. Verify cited symbols, branches and high-impact assertions in the current files yourself. Separate source imports from runtime messages. A missing match is a gap, not an implied link. Resolve contradictions with source, not a vote. Check for changes to relevant files since dispatch and discard stale findings.
5. **Draft centrally:** retain facts that help navigation. Do not paste reports, internal task names, line-number citations, scores or transcripts into the map. Preserve existing knowledge on refresh.

## Challenge the draft before saving

Use a separate fresh reviewer after parallel investigations, on consequential policy/implementation conflicts or major ownership changes, or whenever requested. Pass the exact draft in the message (for a large refresh, affected passages plus enough surrounding context and access to the existing map). Use `templates/reviewer.md`; don't pass scout conclusions, the parent's score or suggested verdict. Do not create a temporary draft file in the project.

Verify each finding against source. Correct confirmed errors in all affected views; narrow or remove unverified claims. Recheck the affected paths after revisions. Re-request a focused review if a disputed material boundary changed and budget permits. Reviewer absence, timeouts and uninspected scopes never count as approval. When optional review is unavailable, perform the same counterexample pass locally and disclose that it was a self-check. Apply the quality rubric centrally, even on an unchanged map.

## Example split

For a storefront and a pricing service, one scout traces checkout → price request and another traces route registration → calculation. The parent checks the gateway and shared contract. If a client uses `/rates` but the handler registers `/quotes`, verify whether a rewrite connects them. A reviewer should check alternate registrations before accepting a gap. If no rewrite is visible, document the observed endpoints and the missing connection, not a production outage.
