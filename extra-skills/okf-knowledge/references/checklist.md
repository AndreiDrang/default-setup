# Producer validation checklist (Levels 2 + 3)

Run after any bundle write:

```bash
python <skill-dir>/scripts/okf_validate.py --bundle <bundle> --repo-root <repository-root>
```

`<skill-dir>` is the directory containing `SKILL.md`; `<bundle>` is
`<scope-root>/okf`.

`okf_validate.py` automates the rows marked **[auto]**. The rest are
judgment checks the agent performs during Pass 2 — the script cannot see
meaning. A bundle is releasable when all [auto] rows pass and the judgment
rows have been considered.

## Conformance (Level 1)

- [auto] Every non-reserved `.md` under the bundle has parseable YAML
  frontmatter.
- [auto] Every concept has a non-empty `type`.
- [auto] Only the bundle-root `index.md` has frontmatter, declaring
  `okf_version` and nothing else.
- [auto] `index.md` / `log.md` are never used as concept documents
  (guaranteed by the reserved-name rule; the script verifies no _other_
  file is named that way outside indexes/logs).
- [auto] `log.md` sections are `## YYYY-MM-DD`, newest first.

## Producer quality (Level 2)

- [auto] Writes stayed inside `<scope-root>/okf/` (the only other permitted
  write is the managed block in an existing root `AGENTS.md`).
- [auto] All internal links resolve: `/…` from the bundle root, `./…` /
  `../…` relative to the containing file. No self-links, no duplicate links in
  one file.
- [auto] No duplicate `resource` values across active concepts.
- [auto] Every `source_paths` entry exists relative to `<scope-root>` and is
  material to the concept.
- [auto] Directory indexes list exactly their immediate children (concepts
  and subdirectories), each once.
- [auto] `log.md` is ≤ 1000 lines and its header carries the prune note with
  the cutoff date and the `git log --follow` recovery command
  (run `okf_prune_log.py` when over the limit).
- [auto] Root `AGENTS.md` (with `--check-agents-md`): exactly one
  `<!-- okf-knowledge:start -->` … `<!-- okf-knowledge:end -->` pair, block
  matches `templates/agents-md-block.md` with `<bundle>` substituted.
- Concepts are domain-oriented, not one-per-source-file summaries.
- Stable Concept IDs were preserved; moves updated all incoming links, the
  indexes, and `log.md`.
- Unknown frontmatter fields were preserved; no invented owners/resources/
  timestamps/statuses.
- Relationships are explained by surrounding prose, not bare link lists.
- Index descriptions route without duplicating concept bodies; the root index
  does not require loading the whole bundle.
- No accidental orphan concept; orphans are not linked artificially.
- Deprecated concepts name a `superseded_by` when known.
- `# Citations` is the last section and cites real sources.
- `inferred` / `unknown` claims are not presented as `observed`.
- No empty directories; product code and unrelated files untouched.

## Graph review (after Pass 2, before finalizing)

- Compute outgoing/incoming links; flag hubs with excessive unrelated links
  and isolated concepts (a few intentional leaves are fine — e.g. a glossary
  term linked from many places but linking out little).
- Confirm indexes provide a route to every important concept.
- Confirm the root index is a routing surface, not a dump.
