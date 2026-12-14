# OKF v0.1 conformance (Level 1 — format requirements)

These are the *format* requirements of the Open Knowledge Format. Violations
are errors. This file is the condensed spec; the skill applies the stricter
producer profile in `references/checklist.md` on top.

1. A bundle is a directory tree containing Markdown files.
2. Every non-reserved `.md` file is a **concept document**.
3. Every concept document has parseable YAML frontmatter.
4. Every concept frontmatter contains a non-empty `type` field.
5. `index.md` and `log.md` are **reserved filenames** and are not concept
   documents.
6. A directory `index.md`, when present, follows the index-file format
   (see `templates/directory-index.md`).
7. A `log.md`, when present, follows the newest-first chronological format
   (see `templates/log.md`, including the 1000-line pruning rule).
8. Only the **bundle-root** `index.md` may contain frontmatter, and only to
   declare `okf_version` (e.g. `okf_version: '0.1'`).

## Consumer tolerance (what readers must accept)

Consumers of an OKF bundle are expected to tolerate:

- unknown `type` values;
- unknown additional frontmatter fields;
- missing optional fields;
- missing optional index or log files;
- broken links.

Tolerance for consumers does not license the producer to emit low-quality or
accidentally broken bundles — see `references/checklist.md`.

## Levels of rules

| Level | Meaning | Where defined |
|---|---|---|
| 1 — OKF v0.1 conformance | Format requirements; violations are errors | This file |
| 2 — Producer profile | Quality bar this skill produces: stable IDs, provenance, indexes, links, log, checks | `references/checklist.md` |
| 3 — Project extensions | Producer-defined fields (`source_paths`, `confidence`, `status`, `owners`, `superseded_by`, `resource`, `tags`, `timestamp`) | `templates/concept.md`; preserve unknown fields on update, never invent values |
