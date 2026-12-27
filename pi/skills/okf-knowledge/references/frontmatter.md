# Frontmatter field reference (OKF v0.3)

Normative text: [SPEC.md v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/dfef2d1572aba0f9a1b7d305f6cf02836b62cce1/SPEC.md),
commit `dfef2d1`; section numbers (§) refer to it. Rules marked **(spec)**
come from the spec; rules marked **(skill)** are this skill's additions on
top. `type` is the only required field (§4.1); everything else is optional,
and omitting an optional family is itself meaningful (§5, §11.2).

## Syntax (§4) — (spec)

- The file starts with a line that is exactly `---`; the block ends at the
  next line that is exactly `---`.
- The frontmatter parses as a YAML 1.2 mapping with the core schema.
- No duplicate keys.
- Quote values that look like numbers or booleans, e.g. `okf_version: "0.3"`,
  and values that contain `: ` or ` #` or start with a backtick, e.g.
  `title: 'Tax: the 2026 rule'`. Unquoted, they break the block or lose text.
- No custom YAML tags.
- When modifying an existing file, do not re-serialize values you did not
  change; keep keys you do not know (§4.1). This keeps diffs small.

## Core fields (§4.1) — (spec, except where noted)

| Field | Value |
| --- | --- |
| `type` | Required, non-empty short string. No central registry; consumers accept unknown types. Reuse the types the bundle already uses; see `templates/types.md`. |
| `title` | Display name for humans. Consumers may derive one from the filename. |
| `description` | One sentence. Index entries, search snippets, previews use it. |
| `resource` | URI of the underlying asset the concept describes; omit for abstract ideas. **(skill)** For code, a repository URL built from the root-index key `x-okf-knowledge-source-root` (see "Paths" below); never a `#L…` line anchor. |
| `tags` | YAML list of short strings. A scalar value is one tag; consumers never split at commas (§11.2). |

## Provenance: `sources` (§5.1)

`sources` records the materials a concept derives from; links and path fields
express lineage, there is no separate lineage field.

| Field | Value |
| --- | --- |
| `sources[].resource` | Required in each entry: an absolute URL, a bundle path, or a scope descriptor a consumer cannot follow (e.g. `all queries in project X`). |
| `sources[].id` | Stable key for per-claim attribution via `[^id]` footnotes. **(spec)** optional, but SHOULD be present when the body cites the source. **(skill)** always set it: a slug of the source file name, extended with parent directories on collision; it never changes once cited. |
| `sources[].title` | Label for humans; say what the source grounds. |
| `sources[].author` | Actor (§7) that produced the source; an authority signal. Only with a real value. |
| `sources[].usage_count` | Use count during `usage_window`; a liveness signal, read as alive/dead and order of magnitude, not a score. Only with a real value. |
| `sources[].last_modified` | When the source last changed; a recency signal, distinct from `generated.at`. Only with a real value. |
| `usage_window` | `{ from, to }` timestamps next to `sources`, covering every `usage_count`; one entry may override it. |

**(spec)** Attribute a specific claim with a footnote whose label is a
`sources[].id` (`…as configured.[^tax-rules]`); footnote labels are join keys,
not positions, so list order cannot mis-attribute. Do not use a citations
list in the body (§4.2). **(skill)** Write footnote definitions at the end of
the body; every concept carries at least one `sources` entry.

## Trust: `generated` and `verified` (§5.2, §5.3)

| Field | Value |
| --- | --- |
| `generated` | `{ by, at }` — how the current content was made. `by` is required in the mapping. |
| `generated.at` | Time of the last *meaningful* content change. Format, whitespace, link repair, and a move/rename do not change it. Consumers compare it with `verified[].at`. |
| `verified` | List of `{ by, at }` confirmation events; both keys required, events missing either are ignored. One event may be written as a bare mapping. Multiple events record independent checks. |

**(spec)** An event is *current* when its `at` ≥ `generated.at`, or when
`generated` is absent. Trust tier comes only from current events: none ⇒
unverified; only non-`human:` actors ⇒ machine-confirmed; at least one
`human:` ⇒ human-reviewed. Rewriting a concept after a human review drops it
out of human-reviewed until a human confirms the new text.

**(skill)** Record a `verified` event only when a named person confirmed the
content and asked to record it (`human:<id>`); never infer an id from the
machine. A validator run is not a verification. Never invent `verified`,
`stale_after`, or credibility signals — omit what you do not know.

## Lifecycle: `status`, `superseded_by`, `stale_after` (§5.4, §5.5)

| Field | Value |
| --- | --- |
| `status` | `draft` (not yet reviewed, possibly incomplete), `stable`, or `deprecated` (kept for links and history). Absent means `stable`. Any other value is not current for consumers — remove legacy values such as `current` / `active`. |
| `superseded_by` | Path (§6) to the replacing concept; meaningful only with `status: deprecated`. |
| `stale_after` | Absolute instant; the concept is stale when now ≥ it, meaning "check again", not "false". Omit when no real review date exists — never invent one. An unparseable value never counts as fresh. |

**(skill)** Use `status: draft` for inferred content, with material gaps
listed under a `# Open Questions` body section.

## Attested Computation (§10) — fields for `type: Attested Computation`

| Field | Value |
| --- | --- |
| `runtime` | Required for this type: how the computation runs (e.g. `bigquery`, `postgres`, `dbt`, `python`). Defines what `parameters` mean. |
| `parameters` | List of `{ name, type, required }`; `name` and `type` required, `required` defaults to `false`. Common types: `string`, `integer`, `number`, `boolean`, `date`, `timestamp`. |
| `computation` | Path to a file holding the computation; use instead of a fenced body block, not in addition to one. |
| `executor` | `{ resource, receipt }` — run instructions or code, and the fields a run must return (e.g. `[job_id, executed_sql, result]`). |
| `attester` | `{ resource }` — deterministic code (no LLM) that checks a receipt and returns `{ ok, reason }`. |

**(spec)** Consumers must not show a value as attested without `runtime` and
`attester`. The computation is the `computation` file, else the first fenced
block in the body section headed `Computation` (exactly one block); agents
may only supply parameter values, never write the computation (§10.3).

**(skill)** Document an `Attested Computation` only when the computation
comes from a sanctioned source, copied exactly and cited. Without an executor
or attester, omit those fields and say so in the body — do not point at files
that do not exist. See `templates/types.md`.

## Root index only (§8.1)

Only the bundle-root `index.md` may have frontmatter; a directory `index.md`
must not, and `log.md` has none (§9).

| Field | Value |
| --- | --- |
| `okf_version` | Quoted string, e.g. `"0.3"` (§12). Producers SHOULD include it (§8.1). |
| `title` | Display name of the bundle. |
| `description` | One sentence: scope of the bundle and when to use it; agents use it to select a bundle. |
| `license` | SPDX expression (e.g. `CC-BY-4.0`) or a path to a license file in the bundle. Only when actually chosen. |
| extension keys | Permitted; apply to the whole bundle (§8.1). **(skill)** `x-okf-knowledge-source-root` (see Paths). |

A producer that regenerates the root `index.md` must keep its existing
frontmatter (§8.1).

## Timestamps (§5) — (spec)

Timestamp keys: `generated.at`, `verified[].at`, `stale_after`,
`sources[].last_modified`, `usage_window.from`, `usage_window.to`. Two RFC
3339 forms only: date-time with offset (`"2026-06-30T14:00:00Z"`) or date
only (`"2026-06-30"`, the start of that day UTC). Quoted strings and
YAML-native timestamps are both accepted. Use the date-time form for
`generated.at` and `verified[].at`, because consumers compare them.

## Actors (§7) — (spec, plus skill policy)

`generated.by`, `verified[].by`, and `sources[].author` use one convention:
`<producer>/<version>` for tools and agents, or `<scheme>:<id>` with the
defined schemes `human:` (person), `team:` (group), `process:` (automated
process). Other schemes are allowed and read as non-human; only `human:`
gives the human-reviewed tier, so people must always be recorded as
`human:<id>`.

**(skill)** New content records the real agent as `<tool>/<model>`; never
invent an actor. An actor such as `okf-knowledge/legacy` marks content
converted from an older format; replace it when you change the content.

## Paths (§6) — (spec, plus the skill's source-root key)

Resolution: a value with a URI scheme is an absolute URL; a value starting
with `/` resolves from the bundle root; anything else resolves from the
directory of the containing file. Both in-bundle forms are valid; targets are
URI references (percent-encode spaces as `%20`); paths are case-sensitive.

**(skill)** Code sources are repository URLs: `<x-okf-knowledge-source-root>`
plus the repository path, e.g. with root
`https://github.com/acme/app/blob/main/` the URL
`https://github.com/acme/app/blob/main/src/rules/tax.py` is the local file
`<repo-root>/src/rules/tax.py` — open that local file to check a claim. Never
add `#L…` line anchors. Content from another repository uses that
repository's own root URL.

**(spec)** Body links work in both forms (§6); the skill writes new body
links relative to the containing file and path fields with a leading `/`.
A v0.3 consumer no longer applies the bundle-root fallback to bare paths —
that fallback applies only to bundles declaring 0.2 or earlier or no version
(§6.2, §12.1).

## Extensions (§4.1) — (spec)

Producers may add keys at any level, including inside `sources` entries,
`generated`, `verified`, `executor`, and `attester`. Consumers must keep
unknown keys and must not reject documents containing them. Future OKF
versions will not define keys starting with `x-`; name your own keys
`x-<producer>-<name>` (e.g. `x-okf-knowledge-source-root`).

## Fields from earlier versions (§12.1, Appendix B)

| Earlier form | v0.3 form |
| --- | --- |
| `timestamp` (v0.1) | `generated: { by, at }` |
| `source_paths` (producer extension) | `sources[]` entries with repository URLs |
| `confidence: observed/inferred/unknown` | omitted; inferred content becomes `status: draft` + `# Open Questions` |
| `# Citations` body list (v0.1) | `sources[]` entries + `[^id]` footnotes |
| `status: current` / `active` | omitted (= `stable`), or `draft` / `deprecated` |
| `status: unknown` | decide by hand: `draft` when the content is not confirmed |
| Other producer keys without a prefix, e.g. `owners` | Keep them: consumers must accept unknown keys. Use the `x-<producer>-<name>` form for new keys |
| Path field written from the bundle root without `/` (v0.2) | Same path with a leading `/` |
| Frontmatter in `log.md` | No frontmatter |

Consumers apply the v0.1 fallbacks (`timestamp`, `# Citations`) and the
bundle-root path fallback only when the bundle declares `okf_version` 0.2 or
earlier, or declares no version. When you convert an older bundle, use the
table above, keep every cited source, attribute nothing by guessing, and
declare `"0.3"` last.
