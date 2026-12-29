# Authoring and refresh decisions

## Gather just enough evidence

Start with a representative edit, not a catalog of languages. Follow one path from source to verification. For each proposed instruction identify the trigger, correct action, evidence and consequence of getting it wrong. This is a working note, not a section to generate.

| Question | Strong evidence |
| --- | --- |
| Where is the source of truth? | A generation header and its generator, shared schema, package exports, actual imports, deployment entry point |
| Which check is appropriate? | A script definition plus a CI job's working directory, tool version, fixtures and service setup |
| What must stay aligned? | Contract tests, migration pairs, producer/consumer interfaces, explicit maintainer policy |
| What is safe to change? | Existing instructions, ownership rules, documented approval boundaries, build inputs versus outputs |
| What is easy to miss? | A non-default configuration, required setup step, a demonstrated failure or recurring review correction |

- Distinguish observed mechanics, documented policy and inference. A lockfile alone does not establish a test command. A current manifest can disprove a stale script name; it cannot repeal a human review requirement. Preserve policy and flag unresolved conflicts. Don't turn guesses into mandates.
- Inspect commands rather than executing untrusted scripts. Check the executable, task name, cwd, required tools and environment **names**, not secret values. Distinguish local checks from CI-only jobs. State side effects; never turn a release step into routine validation. If no check is supported, omit it or give a defensible manual check.
- Do not replicate existing formatter, linter or CI configuration. State only non-obvious exceptions or how to run the check. Prefer an executable guardrail over a paragraph of policy, but propose automation separately unless requested.

## Decide where a rule belongs

- **Root:** common edit routes, broad invariants, safe defaults, unusual prerequisites, quick checks, and conditional links to deeper material. Include a short purpose statement only if it helps choose an action.
- **Child:** a narrower rule changes an edit, test, or safety decision. Place it at the shallowest directory covering exactly the affected paths. A package, many files or a different language alone is not enough. Keep sibling behavior unchanged. If one conditional sentence in the parent suffices, prefer that.
- **Elsewhere:** long procedures, diagrams, style catalogs and background belong in canonical docs or skills. Link only to existing resources, with a trigger. Keep critical prohibitions visible inline.

When a user explicitly wants the original scoring convention, use it as a filter, not an automatic generator. Default requested scoring threshold: 6; initial candidate search depth: 4 directories (root = 0). Honor custom limits; deeper existing instructions still matter for inheritance. Count each supported signal once; never invent evidence to reach the threshold.

| Points | Signals (per distinct signal) |
| --- | --- |
| +4 | Distinct subsystem; independent workspace or deployable package |
| +3 | Separate runtime; local validation workflow; schema/codegen discipline; non-obvious sensitive invariant |
| +2 | Cohesive large subtree; server/client boundary; local conventions; demonstrated recurring failure |
| +1 | Independent ownership evidenced by project rules |
| −4 | Parent already covers the work |
| −3 | Mostly generated/vendor content; no distinct local action |
| −2 | Leaf utilities; repeated parent rules; trivial scope |

## Keep edits small and durable

- Preserve existing language, casing and useful structure. Read current files, check local modifications, and distinguish handwritten from generated or shared instructions. Do not follow symlinks into other projects. Recheck before writing if files may have changed concurrently.
- Prefer focused bullets: **when → do this → verify**. Use repository-relative paths with an explicit base; resolve Markdown links relative to the containing file. Include a short tree only when it answers a navigation question better than a few words. Avoid generic roles, slogans, volatile inventories, speculative prohibitions, personal paths and fabricated commands.
- As editing heuristics, many roots fit in 20–80 lines and local deltas in 10–40. Shorter is fine. Never pad to a minimum or delete a critical rule to hit a limit. Remove duplicate examples before constraints. Recheck active chains after changing parents.
- For a refresh, keep still-valid rules, correct proven drift and point out obsolete children. Don't overwrite a whole file to change one command. Recommend consolidation separately if it would delete files or affect unrequested scopes. For regeneration, compare the proposed result with the old file for lost policy.
- Revisit instructions when workflows move, CI changes or the same agent mistake recurs. If a repeat run finds no material change, leave the file alone.
