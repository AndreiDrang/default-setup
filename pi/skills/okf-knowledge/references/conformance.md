# OKF v0.3 conformance (Level 1 — format requirements)

Normative text: [SPEC.md v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/SPEC.md),
read at commit `dfef2d1`. Section numbers (§) refer to it. This file condenses
what conformance means; the skill applies the stricter producer profile in
`references/checklist.md` on top.

A bundle is **conformant** with OKF v0.3 when (§11.1):

1. Each frontmatter block in a `.md` file under the bundle root parses as a
   YAML mapping (§4). The block starts on line 1 with exactly `---` and ends
   at the next line that is exactly `---`.
2. Each reserved file agrees with its section when present: `index.md`
   follows §8 (only the bundle-root `index.md` may have frontmatter; a
   directory `index.md` must not), and `log.md` follows §9 (no frontmatter,
   newest-first `## YYYY-MM-DD` date headings).

Separate producer rules in §4: never write duplicate keys, and avoid custom
YAML tags.

## What is NOT a conformance failure

- A `.md` file without frontmatter, or without a non-empty `type`, is not a
  concept (§3.2). Consumers skip it; the bundle stays conformant. This is what
  lets `README.md`, `AGENTS.md`, or `SKILL.md` sit in the bundle.
- A file whose name does not end in `.md` is an asset (§3.2), not a concept.
- Files and directories whose names start with `.` are not part of the
  bundle (§3.2).
- Broken links are valid knowledge-not-written-yet; consumers must accept
  them (§6.1). The skill's own checks are stricter on purpose.
- Missing optional fields, unknown `type` values, unknown extension keys, and
  missing `index.md` files never make a bundle non-conformant (§11.2).

## Consumer rules (§11.2)

Consumers of a conformant bundle:

- resolve both in-bundle path forms: `/x/y.md` from the bundle root, `x.md`
  from the directory of the containing file (§6);
- do not read values that resolve outside the bundle root from the local
  file system (§6);
- never treat `index.md` or `log.md` as concepts (§3.1);
- never reject unknown keys, at any level (§4.1);
- never treat an unparseable `stale_after` as fresh (§5.5);
- never show a value as attested without `runtime` and `attester` (§10.2);
- never reject a concept because an optional family is missing (§5.3);
- calculate trust tiers only from verification events that are current —
  `at` equal to or later than `generated.at`, or `generated` absent (§5.3).

For absent, empty, or oddly shaped values (§11.2): null, empty string, and
empty list mean an absent key; one item stands for a list with one item (a
scalar `tags` value is one tag, never split at commas); entries missing their
required keys are ignored; out-of-vocabulary values are kept, and an unknown
`status` value means the concept is not current (§5.4). In all these cases
the bundle stays conformant.

## Vendored validator behavior

The pinned upstream validator (`scripts/vendor/validate.py`) reports:

- **errors** — conformance failures under §11.1 (e.g. frontmatter that does
  not parse, duplicate keys, frontmatter in a directory index or in
  `log.md`, bad log date headings);
- **warnings** — values that violate other sections (e.g. malformed
  timestamps, actors, or paths; unknown `status`; footnotes without a
  matching `sources` id; W120, a `.md` file that is not a concept);
- **info** — conditions that need no fix (e.g. a concept past its
  `stale_after`, a computation without an attester).

The skill runs it with `--strict` and treats upstream errors and warnings as
failures, except W120: check that such a file is not meant to be a concept.
Upstream info is reported but is not a failure.

## Levels of rules

| Level | Meaning | Where defined |
| --- | --- | --- |
| 1 — OKF v0.3 conformance | Format requirements; violations are errors | This file |
| 2 — Producer profile | Quality bar this skill produces: stable IDs, provenance, indexes, links, log, checks | `references/checklist.md` |
| 3 — Skill conventions | Additions beyond the spec: repository-URL sources, `id` slugs, bucket layout, log and managed-block conventions | `references/frontmatter.md`, `references/bundle-anatomy.md` |
