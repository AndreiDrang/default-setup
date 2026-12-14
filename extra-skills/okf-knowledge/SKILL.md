---
name: okf-knowledge
version: "0.2.0"
description: Creates, updates, audits, and maintains repository-grounded Open Knowledge Format bundles with stable concept identities, retrieval-oriented navigation, and validating scripts. Use for any okf/ bundle init, refresh, concept authoring, move/deprecation, or audit.
---

# Skill: OKF Knowledge Documentation

## Purpose

Create, update, audit, or maintain a project-local knowledge bundle based on
the Open Knowledge Format (OKF). The bundle must be human-readable,
agent-traversable, diffable in Git, grounded in repository evidence, and
organized around stable domain concepts — never source-file summaries.

Use this skill when the user asks to: initialize a bundle; document repository
knowledge as concepts; refresh an existing bundle from current evidence;
audit conformance, links, identities, or structure; enrich or reorganize
concepts; reconcile stale concepts with current code.

## Skill layout

```text
<skill-dir>/                   # directory containing this SKILL.md
├── SKILL.md                  # this file: core rules and workflow
├── templates/
│   ├── concept.md            # annotated concept template (frontmatter + body)
│   ├── types.md              # per-type body guide + example Concept IDs
│   ├── root-index.md         # bundle-root index.md template
│   ├── directory-index.md    # bucket index.md template
│   ├── log.md                # log.md template incl. the pruning rule
│   └── agents-md-block.md    # canonical managed block for root AGENTS.md
├── scripts/
│   ├── okf_new_concept.py    # scaffold a concept + bucket-index line
│   ├── okf_validate.py       # conformance + producer-quality validation
│   ├── okf_prune_log.py      # enforce the log.md line limit
│   └── README.md             # usage examples
└── references/
    ├── conformance.md        # OKF v0.1 Level-1 rules (condensed spec)
    ├── checklist.md          # Level-2/3 validation checklist (what the script checks)
    └── bundle-anatomy.md     # generic bundle layout and its conventions
```

Read the support file for the artifact you are building; do not guess its
shape. Examples in `templates/` and `references/` use placeholder IDs and
paths; when the target bundle already exists, its own files are the
authoritative examples of local conventions (bucket names, `type` values,
tags).

Placeholders used throughout: `<skill-dir>` = the directory containing this
`SKILL.md`; `<bundle>` = `<scope-root>/okf` expressed relative to
`<repository-root>` (e.g. `okf`).

## Parameter and scope

Exactly one optional parameter: `[root_directory]` (e.g. `okf-knowledge`,
`okf-knowledge src/`). No other flags.

- `<repository-root>` = `git rev-parse --show-toplevel`, else workspace root,
  else cwd. If `root_directory` is given, it must exist and becomes
  `<scope-root>`; otherwise `<scope-root>` = `<repository-root>`.
- Evidence and writes are confined to `<scope-root>` (symlinks must not
  escape it). Sole exception: an existing `<repository-root>/AGENTS.md` may be
  edited, but only inside the managed block (below).

## Write boundary

Permitted writes: `<scope-root>/okf/**`, plus the managed block in an existing
`<repository-root>/AGENTS.md`. A bundle-root `okf/AGENTS.md` (optional) is a
`Reference` concept holding bundle-specific authoring rules; it needs
frontmatter but need not be listed in the root index. Never create a root `AGENTS.md`, never touch
product code/tests/config/unrelated docs, UTF-8, exactly one trailing newline,
preserve unknown frontmatter keys, prefer atomic writes. Bundle lives at
`<scope-root>/okf/`.

## Standards model (three levels)

1. **OKF v0.1 conformance** — format errors. Condensed spec:
   `references/conformance.md`. Hard rules: every non-reserved `.md` is a
   concept with parseable frontmatter and non-empty `type`; `index.md` and
   `log.md` are reserved; only the bundle-root `index.md` has frontmatter and
   only `okf_version`.
2. **Producer profile** — this skill's quality bar: stable IDs, provenance,
   indexes, explained links, log, no accidental breakage. Checklist:
   `references/checklist.md`.
3. **Project extensions** — fields like `source_paths`, `confidence`,
   `status`, `owners`, `superseded_by`, `resource`, `tags`, `timestamp`
   (template: `templates/concept.md`). Preserve unknown fields; never invent
   values.

## Concept identity

- Concept ID = bundle-relative path without `.md`, lowercase kebab-case
  (`rules/order-limit`). Paths are persistent public identifiers; rename
  only when materially misleading, and then update every incoming link, the
  indexes, and `log.md` in the same change.
- One concept = one stable unit of knowledge (rule, flow, entity, contract).
  Not one-per-file; split on different identity/lifecycle/canonical resource,
  merge only true fragments of one concept.
- Before writing, build an internal ledger (ID, type, resource, source_paths,
  links in/out, status, action: keep/update/create/move/deprecate) and match
  candidates to existing concepts by canonical `resource` first, then domain
  identifier, then source paths, then title/purpose. Never duplicate an active
  concept under a new name; treat ambiguous matches as unresolved.

## Evidence and provenance

Priority on conflict: executable schemas/contracts/architecture tests →
entrypoints, source, migrations, config → tests → authoritative generated
artifacts → current docs → naming conventions. Executable evidence wins over
stale docs; note the conflict in the concept and `log.md`.

- `source_paths`: scope-root-relative, material files only, must exist.
- `confidence`: `observed` (directly evidenced) / `inferred` (conservative
  synthesis) / `unknown`. Never present inference as observed; use an
  `# Open Questions` section for material gaps.
- `# Citations` is the last body section, numbered, real sources only.
- Links: `/x/y.md` resolves from the bundle root, `./x.md` from the
  containing file. Explain each link in prose; no artificial link stuffing.

## Workflow (two passes + validation)

**Pass 0 — reconcile existing state** (when `<scope-root>/okf/` exists):
read all frontmatter, indexes, log; build the ledger; map links; detect
duplicate resources, stale source paths, malformed AGENTS.md markers. Do not
overwrite blindly; preserve valid human-written content.

**Pass 1 — deterministic inventory:** extract candidate concepts from
authoritative evidence (docs, contracts, domain code, migrations, tests,
entrypoints; ignore build output, caches, vendored code). For each: type,
source paths, resource, existing-ID match, confidence, action. No prose
writing yet. Plan the directory structure only after the inventory is
complete; create no empty directories.

**Pass 2 — write:** for each confirmed concept, create/update from
`templates/concept.md` (type-specific sections: `templates/types.md`); then
root + bucket indexes (`templates/root-index.md`,
`templates/directory-index.md`); then the `log.md` entry
(`templates/log.md`); then validate and only afterwards refresh the AGENTS.md
managed block.

Accelerate with the scripts (see `scripts/README.md`):

```bash
# scaffold a concept:
python <skill-dir>/scripts/okf_new_concept.py \
  --bundle <bundle> --path rules/my-rule --type "Business Rule" \
  --title "My rule" --description "…" --source <path/to/source-file>

# validate the bundle:
python <skill-dir>/scripts/okf_validate.py \
  --bundle <bundle> --repo-root . --check-agents-md

# enforce the log line limit:
python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md
```

## log.md rules — including the pruning rule

- Path `<scope-root>/okf/log.md`; newest-first `## YYYY-MM-DD` sections;
  entry verbs **Creation / Update / Move / Deprecation / Conflict / Removal**,
  each with a link to the affected concept and one clause of what happened.
- Log only what this run created, updated, or discovered. No fabricated
  history, no formatting-only entries.
- **Pruning rule: `log.md` must stay ≤ 1000 lines.** When a change (or an
  audit) finds it longer, prune whole oldest `## YYYY-MM-DD` sections —
  never the header, never the newest section — until it is back under the
  limit, then update the header note so it always states the cutoff date
  and how to see the old values:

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
the block only after the bundle write succeeded.

## Error handling

Abort with `Cannot generate OKF knowledge documentation: <reason>` when the
scope root is missing/unreadable, the bundle cannot be written, the scope has
no usable evidence, symlinks escape the scope, or the request requires touching
files outside the permitted writes. When only part of a bundle is safely
updatable, complete that part and report the rest as unresolved.

## Final response

```text
OKF knowledge documentation updated

Version:
- Skill 0.2.0
- OKF 0.1

Repository root:
- <repository-root>

Scope root:
- <scope-root>

Bundle:
- <scope-root>/okf/

Root AGENTS.md:
- updated | unchanged | not present | unresolved

Created/updated:
- <key paths>

Validation:
- okf_validate.py: <n> checks passed, <n> warnings, <n> failures
- log.md: <n> lines (limit 1000)

Unresolved:
- <count or none>
```

Do not dump concept documents into chat unless asked. If file writing is
unavailable, output instead: the planned bundle tree, the full root
`index.md`, the full contents of every concept to create/change, the proposed
`log.md` update, and the managed AGENTS.md block.
