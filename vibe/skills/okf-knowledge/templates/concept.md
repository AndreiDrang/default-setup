---
type: <Concept Type> # REQUIRED, non-empty. Reuse the bundle's existing types; see templates/types.md.
title: <Human-readable title> # routing-quality, stable across code refactors.
description: <One sentence that lets a reader decide whether to open this concept.>
resource: https://github.com/acme/app/blob/main/<path/to/source-file> # canonical asset as a repository URL built from x-okf-knowledge-source-root; omit for abstract ideas; never a #L line anchor.
tags: [<tag-a>, <tag-b>] # small, stable set.
generated: { by: "<tool>/<model>", at: "<YYYY-MM-DDTHH:MM:SSZ>" } # the real actor; at changes only for meaningful content changes — not formatting, link repair, or a move.
sources:
  - id: <source-file> # stable slug of the source file name (extend with parent directories on collision); never changes once cited.
    resource: https://github.com/acme/app/blob/main/<path/to/source-file>
    title: <What exactly this source grounds, e.g. "TaxRule.gate - the effective-date check">
  # Add credibility signals (author, usage_count, last_modified, usage_window) only with real values — never invent them.
# status: draft # only when incomplete or inferred; absent means stable.
# verified: { by: "human:<id>", at: "<YYYY-MM-DDTHH:MM:SSZ>" } # only when a named person confirmed the content and asked to record it; a validator run is not a verification.
# stale_after: "<YYYY-MM-DDTHH:MM:SSZ>" # only when a real review date exists; never invent one.
# superseded_by: /<bucket>/<replacement>.md # only together with status: deprecated.
---

# <Concept Title>

<One short paragraph: what this concept is and why it matters. Domain meaning,
not implementation trivia. Ground the opening claim with a footnote whose
label is a sources id.>

## Overview

<Context a reader needs before the details.>

## Current Behavior

<The stable, observable contract — rules, schema, flow, math.>

- <Invariant or behavior 1.>[^<source-file>]
- <Invariant or behavior 2.>

## Rules

<For rules/workflows: the hard constraints.>

- <Rule.>

## Relationships

<Cross-links with a verb, not a bare "Related:" list; one clause of why.>

- Depends on [<Related concept>](./<related-concept>.md) — <why, in one clause>.

## Open Questions

<Only when uncertainty is material; draft concepts list their gaps here.>

- Unknown: <what cannot be concluded from the current evidence.>

[^<source-file>]: <Mirrors the sources entry title — what the source grounds.>

<!--
OKF v0.3 concept template. Copy with scripts/okf_new_concept.py (preferred)
or by hand: replace every <placeholder>, delete every line you cannot fill
from a real source (the commented-out frontmatter lines stay commented until
their precondition holds), and keep exactly one trailing newline.

Rules encoded here (SPEC.md v0.3):
- The Concept ID is the bundle-relative path without `.md` (kebab-case).
- Frontmatter: starts/ends with a line that is exactly `---`; no duplicate
  keys; quote values that look like numbers or booleans; when updating a
  file, do not re-serialize values you did not change and keep unknown keys.
- `generated.at` records the last meaningful content change (§5.2).
- Footnote labels are `sources[].id` join keys; no `# Citations` section
  (§4.2, §5.1). Footnote definitions sit at the end of the body.
- Body links are relative to the containing file; a leading `/` resolves
  from the bundle root (§6). Explain every link in prose.
- Conventional headings keep their meaning at any level: `# Schema`,
  `# Examples`, `# Computation` (§4.2). Add type-specific sections from
  templates/types.md; delete sections that do not apply.
-->
