# Anatomy of an OKF bundle

A generic layout for a v0.3 bundle produced by this skill. Bucket names and
concept names below are illustrative placeholders: derive the real buckets
from the Pass 1 inventory of the target repository and create only the
directories that actually hold concepts. When the target bundle already
exists, its own tree is the authoritative example of local conventions —
follow it over this file.

```text
<scope-root>/okf/
├── index.md                 # root index; frontmatter: okf_version "0.3", title,
│                            #   description, x-okf-knowledge-source-root (§8.1)
├── log.md                   # newest-first update log, no frontmatter, ≤1000-line prune rule
├── README.md                # optional plain file — no frontmatter, not a concept (§3.2)
├── AGENTS.md                # optional bundle conventions guide — plain file or Reference concept
├── domains/                 # Business Domain concepts + index.md
│   └── <domain-a>.md, <domain-b>.md, …
├── glossary/                # Glossary Term concepts + index.md
│   └── <term>.md, …
├── rules/                   # Business/Validation/Retrieval/Permission/Display Rules + index.md
│   └── <rule-name>.md, …
├── calculations/            # Calculation concepts (formulas, derived metrics) + index.md
│   └── <metric-name>.md, …
├── computations/            # Attested Computation concepts, when one exists (§10) + index.md
│   └── <value-name>.md, …
├── workflows/               # Workflow concepts + index.md
│   └── <flow-name>.md, …
├── data-contracts/          # Data Contract concepts + index.md
│   └── <entity-hierarchy>.md, …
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
  `resource`, `tags`, `generated`, `sources`; `status`, `superseded_by`,
  `stale_after`, and `verified` only when genuinely known
  (`references/frontmatter.md` has the full field reference). `resource` is
  the repository URL of the canonical source file, built from the root-index
  key `x-okf-knowledge-source-root`; integrations and API surfaces may point
  at another canonical URI.
- **Provenance**: claims carry `[^id]` footnotes into `sources[]` entries;
  there is no `# Citations` section (§4.2, §5.1).
- **Links**: body links are relative to the containing file
  (`./sibling.md`, `../rules/x.md`) so they render on the repository host;
  path fields (`superseded_by`, `computation`, …) use a leading `/` from the
  bundle root (§6). Every cross-link is explained in prose.
- **Non-concept files**: a bundle-root `README.md` or `AGENTS.md` may be a
  plain `.md` file without frontmatter — it is not a concept and the bundle
  stays conformant (§3.2). Give a file frontmatter with `type: Reference`
  only when it should be addressable as a concept; a bundle-root `AGENTS.md`
  as a concept does not have to be listed in the root index.
- **Log**: no frontmatter (§9); newest-first `## YYYY-MM-DD` sections, bold
  entry verbs (Creation/Update/Move/Deprecation/Conflict/Removal/Migration), header
  carries the prune note: entries older than the cutoff are pruned, full
  history in `git log --follow -- <bundle>/log.md`.
- **Bucket indexes**: one line per concept, description taken from the
  concept's `description`; deprecated concepts of the directory go under a
  `# Deprecated` heading with their `superseded_by`.
- **Root index**: routing surface; regenerating its body must keep the
  existing frontmatter, including `x-okf-knowledge-source-root` (§8.1).

## Typical entry points for a reader

- New contributor: `index.md` → the central `domains/` concept → neighbouring
  domains.
- Implementing a feature: `workflows/` + `rules/` for the domain.
- Changing math: `calculations/`, and `computations/` when an
  `Attested Computation` exists for the value (§10).
- Changing a URL/payload: check both producers and consumers (concepts cite
  the other side, including other repositories, when the behavior crosses
  that boundary) — a test on one side alone cannot verify the other end.
