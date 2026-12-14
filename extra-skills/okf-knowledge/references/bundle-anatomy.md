# Anatomy of this repository's bundle (`okf/`)

83 Markdown files: 1 root index, 1 log, 1 `AGENTS.md` (itself a Reference
concept), 10 bucket directories with their own `index.md`, and 70 concept
documents. Use it as the worked example for every template and script.

```text
okf/
├── index.md                 # root index; frontmatter declares okf_version: '0.1'
├── log.md                   # newest-first update log, ≤1000-line prune rule
├── AGENTS.md                # bundle conventions — a concept of type Reference
├── domains/                 # Business Domain concepts + index.md
│   ├── emissions.md, portfolios.md, securities-and-instruments.md,
│   ├── companies-and-issuers.md, news-and-events.md, second-market.md,
│   ├── custom-deposits.md, precious-metals.md
├── glossary/                # Glossary Term concepts + index.md
│   └── token.md, emission.md, accrued-interest.md, yield-to-maturity.md, …
├── rules/                   # Business/Validation/Retrieval/Permission/Display Rules + index.md
│   └── emission-status-transitions.md, portfolio-transaction-validation.md, …
├── calculations/            # Calculation concepts + index.md
│   └── portfolio-valuation-and-twr.md, yield-to-maturity.md, …
├── workflows/               # Workflow concepts + index.md (13 flows)
│   └── portfolio-report-import.md, emission-ingestion.md, authentication.md, …
├── data-contracts/          # Data Contract concepts + index.md
│   └── instrument-polymorphic-hierarchy.md, bond-coupon-rate-contract.md, …
├── integrations/            # Integration concepts + index.md
│   └── telegram-bot.md, cloudflare-queues.md, oauth-providers.md, …
├── architecture/            # Architectural Layer / Service concepts + index.md
│   └── request-pipeline.md, backend-application.md, presentation-layering.md, …
└── api-surface/             # API Surface concepts + index.md
    └── json-api-and-ssr.md
```

## Conventions observed in the real bundle (follow them)

- **Concept ID** = bundle-relative path without `.md`, kebab-case
  (`rules/emission-status-transitions`).
- **Frontmatter** consistently uses: `type`, `title`, `description`,
  `resource`, `tags`, `timestamp`, `source_paths`, `confidence`; `status` /
  `owners` only when meaningful. `resource` is usually the canonical source
  file (`src/tbel/...`) but may be a URL or route for integrations/API.
- **Links**: `/rules/x.md` from anywhere (bundle root), `./sibling.md` inside a
  bucket; every cross-link is explained in prose.
- **Citations**: last section, `[n] \`path\` — what exactly supports the claim`;
  Worker-repo contracts are cited as sibling-repo paths in prose.
- **Log**: newest-first `## YYYY-MM-DD` sections, bold entry verbs
  (Creation/Update/Move/Deprecation/Conflict/Removal/Fix/New), header carries
  the prune note: entries older than the cutoff are pruned, full history in
  `git log --follow -- okf/log.md`.
- **Bucket indexes**: one line per concept, description taken from the
  concept's `description`.

## Typical entry points for a reader

- New contributor: `okf/index.md` → `domains/securities-and-instruments.md` →
  `domains/emissions.md`.
- Implementing a feature: `workflows/` + `rules/` for the domain.
- Changing math: `calculations/`.
- Changing a URL/payload: check both producers and consumers (bundle concepts
  also cite the other repository's side when the behavior crosses that
  boundary) — a test on one side alone cannot verify the other end.
