# <Directory Title>

<One sentence: what the concepts in this directory have in common.>

- [Concept title](concept-file.md) — one-sentence routing description, taken
  from the concept's `description` frontmatter when possible.
- [Another concept](another-concept.md) — …

# Deprecated

<Only when this directory holds deprecated concepts. List them here, not
among the current entries, each with its replacement.>

- [Old concept](old-concept.md) — superseded by [New concept](new-concept.md);
  kept for links and history (`status: deprecated`, `superseded_by`).

<!--
Rules:
- No frontmatter in a directory index: only the bundle-root index.md may
  have frontmatter (§8).
- List immediate child concepts (and subdirectories) ONLY; one sentence per
  entry; stable sort order (alphabetical by default).
- Entries must match the actual directory contents — okf_validate.py checks
  this, including that deprecated concepts sit under `# Deprecated`.
- Links are relative (`concept-file.md`) since entries sit next to the index.
-->
