<!--
OKF concept template — generic skeleton.
Copy with scripts/okf_new_concept.py (preferred) or by hand, then delete the
HTML comments. Real examples in this repository: every file under okf/ —
e.g. okf/rules/emission-status-transitions.md, okf/workflows/notification-fanout.md,
okf/glossary/token.md, okf/AGENTS.md (a Reference concept).

Rules encoded here:
- The Concept ID is the bundle-relative path without `.md` (kebab-case).
- Frontmatter is mandatory; `type` is the only required field, the rest are
  producer-profile fields this repository uses consistently.
- Leading-`/` links resolve from the bundle root (okf/), `./` links from the
  containing document. Never link to a path that does not exist.
- `# Citations` goes last and cites real sources only.
-->

---
# type: <Concept Type>            # required, non-empty. See templates/types.md for the types used in this bundle.
# title: <Human-readable title>   # routing-quality, stable across code refactors.
# description: <One sentence that lets a reader decide whether to open this concept.>
# resource: <canonical asset this concept describes — repo path, URL, or route; omit if none>
# tags: [tag-a, tag-b]             # small, stable set; inline list or block list both parse.
# timestamp: <ISO 8601 of the last meaningful content change, e.g. 2026-12-14T00:00:00Z>
# source_paths:                    # repo-relative (scope-root-relative) files that ground the concept.
#   - src/tbel/modules/...
#   - tests/modules/...
# confidence: observed             # observed | inferred | unknown — never label speculation as observed.
# status: current                  # current | deprecated | unknown (omit when not meaningful)
# owners: [module-or-team]         # only when observable; never invent.
# superseded_by: /rules/new.md     # only for deprecated concepts with a known replacement.
---

# <Concept Title>

<One short paragraph: what this concept is and why it matters. Domain meaning,
not implementation trivia.>

# Overview            # optional on short concepts; keep for anything non-obvious

<Context a reader needs before the details.>

# Current Behavior    # the stable, observable contract — rules, schema, flow, math

- <Invariant or behavior 1.>
- <Invariant or behavior 2.>

```text
<Small fenced block for an enum, a payload shape, a path, a formula — only when
it aids retrieval.>
```

# Rules               # for rules/workflows: the hard constraints

- <Rule.>

# Relationships       # cross-links with a verb, not a bare "Related:" list

- Depends on [Related concept](/rules/related-concept.md) — <why, in one clause>.
- See also [Neighbor](./sibling.md).

# Open Questions      # only when uncertainty is material; use confidence wording

- Unknown: <what cannot be concluded from the current evidence.>

# Citations           # always the LAST section; real sources only, numbered

[1] `src/tbel/modules/...` — what exactly in this file supports the claim.
[2] [External or first-class reference](https://example.com/spec) — when one exists.
