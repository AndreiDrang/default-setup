---
name: okf-knowledge
version: "0.3.0"
description: Creates, updates, audits, and maintains repository-grounded Open Knowledge Format (OKF) v0.3 bundles with stable concept identities, recorded provenance, retrieval-oriented navigation, and validating scripts. Use for any okf/ bundle init, refresh, concept authoring, move/deprecation, or audit.
---

# Skill: OKF Knowledge Documentation

## Purpose

Create, update, audit, or maintain a project-local knowledge bundle based on
the Open Knowledge Format (OKF) v0.3: human-readable, agent-traversable,
diffable in Git, grounded in repository evidence, organized around stable
domain concepts — never source-file summaries. Use it to initialize a bundle;
document repository knowledge as concepts; refresh, enrich, or reorganize an
existing bundle from current evidence; audit conformance, links, identities,
or structure; or reconcile stale concepts with current code.

## Skill layout

```text
<skill-dir>/                   # directory containing this SKILL.md
├── SKILL.md                  # this file: core rules and workflow
├── templates/                # concept.md, types.md, root-index.md, directory-index.md, log.md, agents-md-block.md
├── scripts/                  # okf_new_concept.py, okf_validate.py, okf_prune_log.py, README.md
│   └── vendor/               # pinned upstream v0.3 validator, unmodified
└── references/               # conformance.md, checklist.md, frontmatter.md, bundle-anatomy.md
```

Read the support file for the artifact you are building; do not guess its
shape. When the target bundle already exists, its own files are the
authoritative examples of local conventions (bucket names, `type` values,
tags). `<skill-dir>` = this SKILL.md's directory; `<bundle>` =
`<scope-root>/okf` relative to `<repository-root>` (e.g. `okf`).

## Parameter and scope, write boundary

Exactly one optional parameter: `[root_directory]` (e.g. `okf-knowledge
src/`); no other flags. `<repository-root>` = `git rev-parse --show-toplevel`,
else workspace root, else cwd; a given `root_directory` must exist and
becomes `<scope-root>`, else `<scope-root>` = `<repository-root>`.

Permitted writes: `<scope-root>/okf/**`, plus the managed block in an
existing `<repository-root>/AGENTS.md`. Never create a root `AGENTS.md`,
never touch product code/tests/config/unrelated docs; UTF-8; one trailing
newline; atomic writes; symlinks must not escape `<scope-root>`. A `.md`
file without frontmatter or `type` is not a concept and does not break
conformance (§3.2): a bundle-root `README.md` may be a plain file; a
bundle-root `AGENTS.md` may be plain or a `Reference` concept.

## Standards model (three levels)

1. **OKF v0.3 conformance** — format errors per SPEC v0.3 §11.1, enforced by
   the pinned upstream validator vendored under `scripts/vendor/`. Condensed
   rules: `references/conformance.md`.
2. **Producer profile** — this skill's quality bar: stable IDs, recorded
   provenance, indexes, explained links, log, no accidental breakage;
   checklist split vendored / skill / judgment: `references/checklist.md`.
3. **Skill conventions** — additions beyond the spec: repository-URL
   `resource` and `sources[]` built from the root-index key
   `x-okf-knowledge-source-root`, source `id` slugs, bucket layout, log and
   managed-block conventions. Own keys are named `x-<producer>-<name>`
   (§4.1); preserve unknown frontmatter keys; never invent values.

## Concept identity

- Concept ID = bundle-relative path without `.md`, lowercase kebab-case
  (`rules/order-limit`). Paths are persistent public identifiers; rename
  only when materially misleading, then follow the move procedure below.
- One concept = one stable unit of knowledge (rule, flow, entity, contract).
  Not one-per-file; split on different identity/lifecycle/canonical resource,
  merge only true fragments of one concept.
- Before writing, build an internal ledger (ID, type, resource, sources,
  links in/out, status, action: keep/update/create/move/deprecate); match
  candidates to existing concepts by canonical `resource` first, then domain
  identifier, then sources, then title/purpose. Never duplicate an active
  concept under a new name; treat ambiguous matches as unresolved.

## Code sources are repository URLs

The root `index.md` frontmatter carries the extension key
`x-okf-knowledge-source-root: <repository URL ending in />`. Code `resource`
and `sources[].resource` values are that root plus the repository path, and
the part after the root is the repo path:
`https://github.com/acme/app/blob/main/src/rules/tax.py` is the local file
`<repo-root>/src/rules/tax.py` — open it to check a claim. Never add `#L…`
line anchors (the branch moves). Another repository's content uses that
repository's own root URL.

## Evidence and provenance

Priority on conflict: executable schemas/contracts/architecture tests →
entrypoints, source, migrations, config → tests → authoritative generated
artifacts → current docs → naming conventions. Executable evidence wins over
stale docs; note the conflict in the concept and `log.md`.

- Ground every concept in `sources[]` (`references/frontmatter.md` has the
  field reference). Each entry needs `resource`; always add a stable `id`
  and a `title` saying what it grounds; credibility signals (`author`,
  `usage_count`, `last_modified`, `usage_window`) only with real values.
- Attribute a claim with a footnote whose label is the sources `id`
  (`…as configured.[^tax-rules]`). Footnotes replace citation lists: there is
  no `# Citations` body section (§4.2, §5.1).
- Inferred content is not asserted: mark the concept `status: draft` and
  collect material gaps under `# Open Questions`; never present inference as observed.

## Trust, lifecycle, and actors

- `generated: { by, at }` records how the current content was made. `by` is
  the real actor: `<tool>/<model>` for agent work, `human:<id>` for people,
  `team:` / `process:` per §7. Never invent an actor; actors like
  `okf-knowledge/legacy` mark content converted from an older format: when
  you change such a concept, replace it with the real actor and time.
- `generated.at` is the time of the last *meaningful* content change (§5.2).
  Formatting, whitespace, link repair, and a move or rename do not change it.
- `verified` records who confirmed content against its sources (§5.2);
  write an entry only when a named person confirmed the content and asked to
  record it (`human:<id>`); a validator run is not a verification. Never
  invent `verified`, `stale_after`, or credibility signals; `stale_after`
  only with a real review date (§5.5), omit otherwise.
- `status` is `draft` / `stable` / `deprecated` (§5.4); absent means
  stable; out-of-vocabulary values (e.g. legacy `current`) make a concept
  non-current for consumers — remove them.
- Updating a file keeps unknown keys, `verified` history, and the exact form
  of values you did not change (§4); do not re-serialize untouched frontmatter.

## Move and deprecate

- Deprecate: keep the file with its body and `verified` history, set
  `status: deprecated`; when a replacement exists set `superseded_by` to its
  path and state the reason in the body (§5.4).
- Move or rename: move the content with `generated` and `verified`
  unchanged; update every incoming link, both indexes, and `log.md` in the
  same change; keep a short deprecated concept at the old path (example in
  `templates/types.md`), so stored references keep working.

## Workflow (two passes + validation)

**Pass 0 — reconcile existing state** (when `<scope-root>/okf/` exists):
read all frontmatter, indexes, log; build the ledger; map links; detect
duplicate resources, stale sources, malformed AGENTS.md markers; preserve
valid human-written content.

**Pass 1 — deterministic inventory:** extract candidate concepts from
authoritative evidence (docs, contracts, domain code, migrations, tests,
entrypoints; ignore build output, caches, vendored code). For each: type,
sources, resource, existing-ID match, action (draft when inferred). No prose
yet; plan directories only after the inventory; create no empty directories.

**Pass 2 — write:** in a new bundle, first create the root `index.md`
(`templates/root-index.md`) with the real `x-okf-knowledge-source-root` (ask
for the URL if the repository does not state it) and the bucket indexes
(`templates/directory-index.md`). Then create/update each confirmed concept
from `templates/concept.md` (type-specific sections: `templates/types.md`)
and its index line; then the `templates/log.md` entry; then refresh the
AGENTS.md managed block; then validate.

Accelerate with the scripts (see `scripts/README.md`):

```bash
# scaffold a concept:
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_new_concept.py \
  --bundle <bundle> --path rules/my-rule --type "Business Rule" --title "My rule" \
  --description "…" --by "<tool>/<model>" --resource <repo/path/to/main-file> \
  --source <repo/path/to/source-file> --tag <tag-a> --tag <tag-b>
# validate (vendored v0.3 validator first, then skill checks):
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_validate.py \
  --bundle <bundle> --repo-root . --check-agents-md
# enforce the log line limit:
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md
```

## log.md rules — including the pruning rule

- Path `<scope-root>/okf/log.md`; no frontmatter (§9); newest-first
  `## YYYY-MM-DD` sections; entry verbs **Creation / Update / Move /
  Deprecation / Conflict / Removal / Migration**, each with a link to the affected
  concept and one clause of what happened; log only what this run created,
  updated, or discovered — no fabricated history, no formatting-only entries.
- **Pruning rule: `log.md` must stay ≤ 1000 lines.** Prune whole oldest
  `## YYYY-MM-DD` sections — never the header, never the newest section —
  then update the header note so it always states the cutoff date and how to
  see the old values:

  > Newest first. Logs only what this skill creates, updates, or discovers.
  > Entries older than `<YYYY-MM-DD>` are pruned to keep this file under
  > 1000 lines; the full history remains in git
  > (`git log --follow -- <bundle>/log.md`, add `-p` to see the removed content).

  Run `scripts/okf_prune_log.py --log <path> [--dry-run]` to do this
  mechanically; `okf_validate.py` fails when the limit is exceeded.

## Root AGENTS.md managed block

When `<repository-root>/AGENTS.md` exists, ensure exactly one
`<!-- okf-knowledge:start -->` … `<!-- okf-knowledge:end -->` pair whose
content matches `templates/agents-md-block.md` with `<bundle>` replaced by
the actual bundle path. Replace only between markers; append if absent; if only
one marker exists, leave the file unchanged and report it unresolved. Write
the block only after the bundle files are written.

## Error handling

Abort with `Cannot generate OKF knowledge documentation: <reason>` when the
scope root is missing/unreadable, the bundle cannot be written, the scope has
no usable evidence, symlinks escape the scope, or writes would leave the
permitted boundary; complete any safely updatable part, report the rest.

## Final response

```text
OKF knowledge documentation updated

Version: Skill 0.3.0; OKF 0.3 (as declared in <bundle>/index.md)
Repository root: <repository-root>   Scope root: <scope-root>
Bundle: <scope-root>/okf/   Root AGENTS.md: updated | unchanged | not present | unresolved
Created/updated: <key paths>
Validation: okf_validate.py <n> checks passed, <n> warnings, <n> failures;
  log.md <n> lines (limit 1000)
Content states (report all four):
- drafts left open (status: draft) and their # Open Questions
- concepts marked deprecated, with their superseded_by
- concepts that lost their verification (content changed after the last verified event)
- facts that could not be sourced
Unresolved: <count or none>
```

Do not dump concept documents into chat unless asked. If file writing is
unavailable, output instead: the planned bundle tree, the root `index.md`,
every concept to create/change, the `log.md` update, and the AGENTS.md block.