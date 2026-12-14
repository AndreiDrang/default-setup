# Anatomy of an OKF bundle

A generic layout for a bundle produced by this skill. Bucket names and concept
names below are illustrative placeholders: derive the real buckets from the
Pass 1 inventory of the target repository and create only the directories that
actually hold concepts. When the target bundle already exists, its own tree is
the authoritative example of local conventions — follow it over this file.

```text
<scope-root>/okf/
├── index.md                 # root index; frontmatter declares only okf_version: '0.1'
├── log.md                   # newest-first update log, ≤1000-line prune rule
├── AGENTS.md                # optional bundle conventions guide — a concept of type Reference
├── domains/                 # Business Domain concepts + index.md
│   └── <domain-a>.md, <domain-b>.md, …
├── glossary/                # Glossary Term concepts + index.md
│   └── <term>.md, …
├── rules/                   # Business/Validation/Retrieval/Permission/Display Rules + index.md
│   └── <rule-name>.md, …
├── calculations/            # Calculation concepts (formulas, derived metrics) + index.md
│   └── <metric-name>.md, …
├── workflows/               # Workflow concepts + index.md
│   └── <flow-name>.md, …
├── data-contracts/          # Data Contract concepts + index.md
│   └── <contract-name>.md, …
├── integrations/            # Integration concepts (external boundaries) + index.md
│   └── <external-system>.md, …
├── architecture/            # Architectural Layer / Service concepts + index.md
│   └── <layer-or-service>.md, …
└── api-surface/             # API Surface concepts + index.md
    └── <surface-name>.md, …
```

## Conventions (follow them)

- **Concept ID** = bundle-relative path without `.md`, kebab-case
  (`rules/<rule-name>`).
- **Frontmatter** consistently uses: `type`, `title`, `description`,
  `resource`, `tags`, `timestamp`, `source_paths`, `confidence`; `status` /
  `owners` only when meaningful. `resource` is usually the canonical source
  file but may be a URL or route for integrations/API surfaces.
- **Links**: `/bucket/x.md` from anywhere (bundle root), `./sibling.md` inside
  a bucket; every cross-link is explained in prose.
- **Citations**: last section, `[n] \`path\` — what exactly supports the claim`;
  contracts owned by another repository are cited as that repository's paths
  in prose.
- **Log**: newest-first `## YYYY-MM-DD` sections, bold entry verbs
  (Creation/Update/Move/Deprecation/Conflict/Removal), header carries the
  prune note: entries older than the cutoff are pruned, full history in
  `git log --follow -- <bundle>/log.md`.
- **Bucket indexes**: one line per concept, description taken from the
  concept's `description`.
- **Bundle-root `AGENTS.md`** (optional): bundle-specific authoring rules for
  agents. It is a concept (frontmatter with `type: Reference`) but does not
  have to be listed in the root index; `okf_validate.py` exempts it.

## Typical entry points for a reader

- New contributor: `index.md` → the central `domains/` concept → neighbouring
  domains.
- Implementing a feature: `workflows/` + `rules/` for the domain.
- Changing math: `calculations/`.
- Changing a URL/payload: check both producers and consumers (concepts cite
  the other side, including other repositories, when the behavior crosses that
  boundary) — a test on one side alone cannot verify the other end.
