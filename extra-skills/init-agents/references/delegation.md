# Delegating module analysis

Use subagents for **read-only evidence gathering**, not for managing the tree. The main agent owns scope, shared context, scoring, policy decisions, edits, verification and the final answer. These are instructions for running this skill, not text to put in generated `AGENTS.md` files.

## Decide before spawning

| Situation | Approach |
| --- | --- |
| One package, small patch, obvious entry points, or a few commands to check | Inspect directly. Starting another agent costs time and tokens. |
| Multiple modules share a build graph, schema or runtime and each answer depends on the last | Trace the shared path centrally first. Keep sequential work local; group tightly coupled areas. |
| Two or more independent, substantial scopes with distinct entry points or test workflows | Delegate disjoint scopes in parallel if their short reports will be cheaper to combine than reading everything centrally. |
| One unusually noisy, self-contained investigation alongside other useful work | Use one scout to summarize it while the main agent continues independent checks. Avoid delegating an immediate blocking question. |
| Tool unavailable, user disallows it, required consent missing, budget too small or boundaries cannot be enforced | Work locally. Never bypass permissions or assume that a prompt creates a sandbox. |

A large directory count alone is not a reason to delegate. If the user explicitly requests delegation, respect that preference within available permissions. Do not grant broader access, change runtime configuration or install tools to enable it.

## Run a bounded pass

1. **Map once.** Read shared instructions and root manifests centrally. Define a concrete question and success criterion per scope. Assign a shared interface to one owner; a scout reports an external dependency rather than exploring another scout's tree.
2. **Choose the smallest useful batch.** Prefer a native read-only explorer/scout and a fresh context with the minimum relevant parent rules. Start with one or two scouts, normally no more than three at once, always respecting stricter platform and user limits. This is a conservative skill default, not a client limit. Batch similar packages. No recursive delegation.
3. **Send a self-contained assignment.** Fill `templates/module-brief.md` relative to the skill. Supply root, permitted paths, exclusions, evidence needed, output limit and stop condition. Do not assume workers inherit instructions, history or skills. Use read-only tool restrictions where available; do not delegate sensitive material on the strength of a prompt alone.
4. **Do useful work concurrently.** Launch independent investigations together. Review shared CI, parent guidance or an unassigned module while they run. Avoid polling loops, repeated scans and duplicate investigations. Wait for relevant summaries before deciding on dependent scopes.
5. **Verify and merge.** Check cited files, command definitions, working directories and consequential claims against source. Reconcile contradictions centrally. If evidence is weak or a scout fails, inspect the specific gap locally or mark it unresolved. Do not treat silence as proof that no local guidance is needed. Stop redundant work and do not retry an entire batch blindly.
6. **Apply one rubric.** Score candidates centrally after deduplicating findings. Only the main agent writes files. Report material coverage gaps, not transcripts.

Example: for `apps/web`, `services/api` and `packages/schema`, the main agent can inspect the shared schema and CI while two scouts independently trace the UI and API workflows. If the task is just to correct the API test command, inspect its definition directly instead.

## Guidance behind these choices

- [OpenAI Codex: subagents](https://developers.openai.com/codex/subagents/) — parallel exploration, coordination costs, permissions and keeping decisions on the main thread.
- [LangChain Deep Agents: subagents](https://docs.langchain.com/oss/python/deepagents/subagents) — isolated context, specific assignments, tool limits and concise handoffs.
