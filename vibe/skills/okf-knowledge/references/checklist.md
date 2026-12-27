# Producer validation checklist (Levels 2 + 3)

Run after any bundle write:

```bash
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_validate.py \
  --bundle <bundle> --repo-root <repository-root> --check-agents-md
```

`<skill-dir>` is the directory containing `SKILL.md`; `<bundle>` is
`<scope-root>/okf`.

Validation has three tiers. `okf_validate.py` runs the vendored upstream
validator first (`scripts/vendor/validate.py --json --strict`), then the
skill's own checks, and reports one combined result: exit 0 = no failures,
exit 1 = any failure. Upstream errors **and** warnings are failures, except
W120 (a Markdown file that is not a concept), which stays a warning because
§3.2 allows it. Upstream info is reported but is not a failure. The judgment rows the script cannot
see are the agent's responsibility during Pass 2. A bundle is releasable when
all automated rows pass and the judgment rows have been considered.

## Vendored: OKF v0.3 conformance + field shape

`scripts/vendor/validate.py` (pinned upstream copy) covers the conformance
rules of `references/conformance.md` and the field-shape rules of
`references/frontmatter.md`:

- [auto] Frontmatter of every `.md` under the bundle parses as a YAML
  mapping with no duplicate keys (§4, §11.1).
- [auto] Reserved files: only the bundle-root `index.md` has frontmatter; a
  directory `index.md` has none (§8); `log.md` has no frontmatter and its
  date headings are `## YYYY-MM-DD`, newest first (§9).
- [auto] Field shapes: `type` non-empty; `tags` a YAML list; `status` in
  `draft` / `stable` / `deprecated`; `superseded_by` only with
  `status: deprecated`; timestamps in RFC 3339 form; actors in
  `<producer>/<version>` or `<scheme>:<id>` form; `sources[]` entries carry
  `resource`; `usage_count` has a `usage_window` (§5, §7).
- [auto] Body references: every `[^id]` footnote label matches a `sources`
  entry id (§5.1); link targets resolve in the bundle (§6.1); path fields
  resolve, with the v0.2 bundle-root fallback flagged for pre-0.3 bundles
  (§6.2, §12.1).
- [auto] Attested Computation fields: `runtime` present; exactly one
  computation (fenced block in the `Computation` section, or `computation`
  path — not both); `parameters` entries carry `name` and `type`;
  `executor` / `attester` mappings carry `resource`, executor a `receipt`
  list (§10).

## Skill: producer-quality checks (`okf_validate.py`)

Stricter than the spec on purpose, or about conventions the spec leaves open:

- [auto] All internal links resolve (both §6 forms), and no concept links to
  itself.
- [auto] Each code `sources[]` / `resource` URL under the root-index key
  `x-okf-knowledge-source-root` exists as a local file under `<repo-root>`;
  missing ones fail as stale. `sources[]` URLs outside that root cannot be
  checked locally and give one warning per concept.
- [auto, warning] Current concepts of the same `type` that share one
  `resource`: check that they are not the same concept twice.
- [auto] `superseded_by` targets exist; a moved concept has no incoming links
  left at its old path.
- [auto] Index coverage: bucket indexes list their concepts, and deprecated
  concepts appear under a `# Deprecated` heading. Files that are not concepts
  need no index entry.
- [auto] `log.md` is ≤ 1000 lines (`--max-log-lines` to change), dates newest
  first, header carries the prune note with cutoff date and the
  `git log --follow` recovery command (run `okf_prune_log.py` when over).
- [auto] Root `AGENTS.md` (`--check-agents-md`): exactly one
  `<!-- okf-knowledge:start -->` … `<!-- okf-knowledge:end -->` pair, block
  matches `templates/agents-md-block.md` with `<bundle>` substituted.
- [auto] No leftovers of the old producer format: `timestamp`, `source_paths`,
  `confidence`, and citation lists under `Citations`, `Sources` or
  `References` must be gone, and the root index declares `okf_version: "0.3"`
  (replacements: last table of `references/frontmatter.md`).
- [auto, warning] No numbered `[n]` markers are left in the text.

## Judgment (agent, during Pass 2)

- Concepts are domain-oriented, not one-per-source-file summaries.
- Stable Concept IDs were preserved; moves followed the move procedure
  (incoming links, indexes, `log.md`, deprecated stub at the old path).
- Unknown frontmatter keys were preserved; untouched values were not
  re-serialized; no invented actors, verifications, `stale_after` values, or
  credibility signals.
- Every claim rests on a listed `sources` entry; inferred content is
  `status: draft` with material gaps under `# Open Questions`.
- Relationships are explained by surrounding prose, not bare link lists.
- Index descriptions route without duplicating concept bodies; the root index
  is a routing surface, not a dump.
- No accidental orphan concept; orphans are not linked artificially.
- No empty directories; product code and unrelated files untouched.

## Graph review (after Pass 2, before finalizing)

- Compute outgoing/incoming links; flag hubs with excessive unrelated links
  and isolated concepts (a few intentional leaves are fine — e.g. a glossary
  term linked from many places but linking out little).
- Confirm indexes provide a route to every important concept.
- Confirm the root index routes: new contributor → domain overview →
  neighbors; not every concept one click from the root.
