# Authoring and refresh decisions

## Gather just enough evidence

Start with a representative edit, not a catalog of languages. Follow one path from source to verification. For navigation, identify what the reader needs to locate or understand. For rules, identify the trigger, correct action, evidence and consequence of getting it wrong. Keep these notes out of the generated file.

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

## Give both levels a short overview

- **Root:** start with the project's purpose, main entry points and how the main parts fit together. Then show where to edit, how to start or check common work, and which constraints apply everywhere.
- **Child:** start with what the module owns, where work begins and how it relates to its callers, data or outputs. Identify scope and parent. Add only useful local navigation, commands and exceptions.
- **Both:** the overview is required for new or regenerated files. During refresh preserve an equivalent existing introduction or add the missing context within scope. Aim for 2–5 short lines or a small annotated tree. Use an existing heading if it fits. Link long procedures and architecture docs with a clear trigger. Never pad with a directory listing or guess at purpose.

## Score every candidate child

The main agent scores each candidate in every mode, including existing children under review. This is a planning heuristic, not a measurement of quality. Do not score the root or every arbitrary leaf. Start at zero, add or subtract each **distinct, evidenced** signal once. Semicolons separate signals. Do not count the same fact twice under different names. Unknown or inferred signals score **zero**. Give an exact total and cite evidence for every nonzero term in working notes, not in generated instructions.

| Points | Signals (per distinct signal) |
| --- | --- |
| +4 | Distinct subsystem; independent workspace or deployable package |
| +3 | Navigation gap (unclear responsibility, entry point or relationship); separate runtime; local start or validation workflow; schema/codegen discipline; non-obvious sensitive invariant |
| +2 | Demonstrably large and cohesive subtree (cite scale, not just a distinct domain); server/client boundary; local conventions; demonstrated recurring failure |
| +1 | Independent ownership evidenced by project rules |
| −4 | Parent already covers the work in its current text (not a hypothetical future edit) |
| −3 | Mostly generated/vendor content; no distinct local guidance |
| −2 | Leaf utilities; repeated parent rules; trivial scope |

### Decide after scoring

Recommend a new child only when **all three** tests pass:

1. **Boundary:** a coherent module, subsystem or independently worked area with a clear scope. Choose the shallowest directory covering precisely that work.
2. **Score:** at least **6** by default (inclusive). Honor an explicit user threshold.
3. **Added value:** at least one of these is materially better explained locally: what the module does and where to enter it; how to run or verify it; how it interacts with other areas or what constraints apply. A specific hazard is **not** required. Compare against the planned parent: if one short parent sentence suffices, use that instead. This is a separate veto, not a deduction for a rule the parent does not yet contain.

A high score never overrides a failed boundary or added-value test. Below threshold, prefer a conditional parent note when in scope. Preserve important safety information even if no child qualifies. An explicitly requested exact file takes precedence over automatic selection: still score it and explain the trade-off. Never delete or rewrite an existing child solely because of its score. Apply the selected mode and write boundary last.

## Keep edits small and durable

- Preserve existing language, casing and useful structure. Read current files, check local modifications, and distinguish handwritten from generated or shared instructions. Do not follow symlinks into other projects. Recheck before writing if files may have changed concurrently.
- Prefer focused bullets: **when → do this → verify**. Use repository-relative paths with an explicit base; resolve Markdown links relative to the containing file. Include a short tree only when it answers a navigation question better than a few words. Avoid generic roles, slogans, volatile inventories, speculative prohibitions, personal paths and fabricated commands.
- As editing heuristics, many roots fit in 20–80 lines and local deltas in 10–40. Shorter is fine. Never pad to a minimum or delete a critical rule to hit a limit. Remove duplicate examples before constraints. Recheck active chains after changing parents.
- For a refresh, keep still-valid rules, correct proven drift and point out obsolete children. Don't overwrite a whole file to change one command. Recommend consolidation separately if it would delete files or affect unrequested scopes. For regeneration, compare the proposed result with the old file for lost policy.
- Revisit instructions when workflows move, CI changes or the same agent mistake recurs. If a repeat run finds no material change, leave the file alone.
