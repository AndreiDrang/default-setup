# <Bundle Title> Update Log

Newest first. Logs only what the okf-knowledge skill creates, updates, or
discovers during a run — never fabricated history, never formatting-only
edits. Entries older than <YYYY-MM-DD> are pruned to keep this file under
1000 lines; the full history remains in git
(`git log --follow -- <bundle>/log.md`, add `-p` to see the removed content).

## 2026-12-14

- **Creation**: [Concept title](/rules/concept-id.md) — what was added and why.
- **Update**: [Concept title](/workflows/concept-id.md) — what changed; cite the evidence (code, migration, test) in one clause.
- **Move**: `old/concept-id` → `new/concept-id`; incoming links and the bucket index updated; a deprecated stub with `superseded_by` kept at the old path.
- **Deprecation**: [Concept](/old.md) — marked `status: deprecated`, `superseded_by: /new.md`.
- **Conflict**: executable evidence and documentation disagreed; the executable behavior was documented. Details in the concept's body.
- **Removal**: deleted file(s); their references now point to …

## 2026-12-10

- **Update**: [Older entry](...) — …

<!--
Rules:
- log.md has NO frontmatter (§9) — it is a reserved file, not a concept.
- In a new bundle, the cutoff in the header is the date of the first section.
- Sections are `## YYYY-MM-DD`, strictly newest first, one section per run day.
- Entry verbs: Creation / Update / Move / Deprecation / Conflict / Removal /
  Migration (one entry for a whole format migration)
  (bolded), followed by a link to the affected concept and one clause of
  what happened. Group several changes to the same concept into one entry.
- PRUNING RULE: if this file exceeds 1000 lines, prune whole oldest
  `## YYYY-MM-DD` sections (never the newest one, never the header) until
  it is back under the limit, then update the `<YYYY-MM-DD>` cutoff in the
  header. Run `uv run --no-project --with pyyaml python
  <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md` (use --dry-run first). The header must always state
  how to recover pruned entries via git, as above.
- `<bundle>` is the bundle path relative to the repository root (e.g. `okf`).
-->
