# Worked examples

These are fictional, independent repositories. Reuse the level of detail, never their facts, paths or terminology.

## Compact: a library with a thin CLI

```md
# Architecture

`report` summarizes event files in one process. Other Python callers can use the same aggregation without the command line.

## Code map

- `cli/main.py` opens files and formats output. It calls `summary.summarize`.
- `summary/` owns aggregation over an iterable of records. It returns totals rather than printing them.

## Boundary

`tests/test_imports.py` rejects direct imports of `cli` from `summary`. The public library must remain usable without terminal dependencies (`docs/adr/02.md`).
```

The handoff is already clear in the map. A separate flow diagram would repeat it.

## System: distinguish accepted from finished

```md
# Architecture

The export service accepts report jobs over HTTP. A separate worker builds the files; clients check job status rather than waiting on the original connection.

## Code map

- `api/routes.ts` registers submission and status routes. `api/jobs.ts` creates the job and publishes its ID.
- `jobs/schema.ts` defines the message shared by the API and worker.
- `worker/export.ts` consumes IDs, writes the report and records its location in the job store.

## Export lifecycle

Runtime messages between processes and external services:

    API --publishes ExportJob--> broker (external)
    worker --consumes ExportJob from--> broker (external)
    worker --uploads report to--> object store (external)

The API waits for publication, not for upload. HTTP 202 confirms acceptance but tells the caller nothing about current progress. The status route reads the job record, so a change to completion semantics spans `worker/export.ts` and `api/jobs.ts`.

## Decision

Large exports outlive the gateway timeout (`docs/adr/07.md`). Keep file generation off the request path. This is a documented policy, not a build restriction.
```

The diagram labels the interaction from each caller's perspective. The text explains what a successful submission means instead of narrating the arrows again.

## Workspace: shared source, separate products

```md
# Architecture

This workspace ships a browser editor and a standalone validator. They share the document format but neither invokes the other.

## Product and package map

| Unit | Where to start | Responsibility |
| --- | --- | --- |
| Editor | `apps/editor/src/open.ts` | Opens and edits a document in the browser. |
| Validator | `tools/check/bin.ts` | Reads local files and reports validation errors. |
| Format | `packages/format/index.ts` | Exports the parser and the shared validation rules. |

## Changing the format

Both entry points call `parseDocument` from `packages/format`. Add a syntax rule there; browser error display belongs in the editor and exit status belongs in the validator. `.github/workflows/release.yml` builds the two artifacts separately.
```

## Refresh: a removed guard and a surviving policy

Evidence: the import lint rule was removed, the accepted ADR still applies, and the CSV adapter now imports an internal parser. The existing paragraph explains a compatibility requirement.

### Before

> Adapters cannot import internal parsers. `lint.config.js` enforces this. External adapters need a stable API (`docs/adr/03.md`).

### After

> External adapters need a stable API (`docs/adr/03.md`). The ADR requires adapters to use the public parser API. `adapters/csv.ts` currently imports `parser/internal.ts` directly; `lint.config.js` no longer checks that boundary.

The edit preserves the reason, separates intent from behavior and names a concrete exception. It does not declare the ADR obsolete or suggest the code was fixed.
