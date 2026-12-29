# Repository analysis checklist

Use this in every mode. Scale the depth to the request: a single-module refresh needs the relevant ancestors, local evidence and affected interfaces, not an exhaustive workspace survey. Keep notes internal unless the user asks for an audit or plan.

## 1. Establish boundaries — main agent

- Identify the intended root using the requested workspace and `git rev-parse --show-toplevel` when available. Resolve disagreements before editing. Check dirty files, untracked instructions, nested repositories, submodules, links and generated sources. Do not cross a repository boundary without permission.
- Inventory existing instructions, overrides, alternate names, canonical docs and applicable client settings. Check the nearest parent, siblings, local exceptions, stale references and shadowing. Treat manual policy as policy even if CI does not enforce it.
- Use the helper's `scan` output as a starting point, not the complete inventory. Check relevant paths omitted by its exclusions. Do not open secrets, bulk dumps, build artifacts or dependencies as routine context.

## 2. Establish the shared baseline — main agent

| Investigate | Inspect selectively | Capture |
| --- | --- | --- |
| Purpose and layout | README, architecture docs, workspace declarations, public entry points | What the project does, consumers, source and test roots, independently maintained areas |
| Toolchain | Manifests, version pins, lockfiles, task definitions | Languages, frameworks, runtimes, package manager, supported setup and start paths |
| Verification | CI jobs, working directories, scripts, fixtures | Focused tests, lint, formatting, types, builds, prerequisites and CI-only checks |
| Boundaries | Imports, exports, API contracts, schemas, generation headers | Who calls whom, editable sources versus outputs, shared contracts and paired updates |
| Special workflows | Migrations, infrastructure, deployment config, server/client entry points, templates | Non-default requirements, approval boundaries, SSR/hybrid responsibilities and safe checks |

Skip inapplicable rows. Trace one representative change from its entry point to validation. A lockfile or folder name alone is not proof of a command or boundary.

## 3. Identify and investigate candidates

- Start with workspace members, services, apps, domains, shared libraries, distinct runtimes, local instruction directories and areas with specialized workflows. Group trivial leaves. Default initial search depth is four directories below the root; honor user limits. Follow explicit targets, workspace declarations and existing instruction chains even when deeper, within the authorized scope.
- If two areas share the same edit path, first examine their common parent. If paths are independent and investigation is substantial, use the delegation policy. Do not spawn one agent per folder.
- For each candidate, identify its responsibility, entry point, inputs/outputs, closest relevant tests, local commands and differences from the parent. Check an actual caller or consumer before claiming a relationship. Record evidence with repository-relative paths and symbols, task names or CI job names.
- Distinguish **observed** mechanics, **documented** intent and **inferred** relationships. Surface uncertainty. If a command cannot be verified, do not invent one. Inspect definitions without running untrusted tasks.

## 4. Consolidate — main agent

Use one compact row per candidate, not a file-by-file inventory:

```text
Scope | nearest parent | unique orientation or workflow | evidence | score breakdown | decision
```

Compare the proposed parent with the local information, apply the scoring table, then re-evaluate descendants against their actual planned parent. Check that the local file adds useful context without repeating ancestors. Preserve existing files outside write scope. Identify representative root, nested and sibling launch directories for the final review.
