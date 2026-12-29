# Worked decisions

These are fictional fixtures, not commands or paths to copy. Adapt the templates to the evidence, not the other way around.

## Small library: root only

`Makefile` defines `verify-parser` and `regen`. CI runs both from the repository root. `src/table.py` names `grammar.csv` as its input. There is no separate package workflow.

```md
# Parser maintenance

This library parses expressions using a lookup table generated from `grammar.csv`.
`src/parser.py` reads the table; the fixtures exercise the public parser.

- Edit `grammar.csv`, not `src/table.py`. From the repository root run `make regen` and include the regenerated table with grammar changes.
- For parser changes run `make verify-parser` from the root. It checks the table against the grammar and exercises the parser fixtures.
```

`src/` scores **−4** (parent already covers this workflow). A second `src/AGENTS.md` would repeat the same rule. A list of every source file and “always write tests” would not prevent another mistake.

## Workspace: one local exception

The root manifest and CI use `pnpm test`. The API job instead runs a hermetic contract check from `services/api/`. Its maintainer guide prohibits live service calls. The web app uses the normal workflow.

Root excerpt:

```md
## Checks

- From the root, use `pnpm test` for workspace changes. For API-only work follow [the API checks](services/api/AGENTS.md) instead; the root suite skips contracts.
```

`services/api/AGENTS.md`:

```md
# API changes

This service exposes order data to the web app. Follow requests from
`src/routes/` to the response serializers in `src/views/`.

Applies to `services/api/` and its descendants. Keep [root rules](../../AGENTS.md) except for the API-only check below.

- For API-only changes run `pnpm test:contracts` from `services/api/` instead of the root test command. Use recorded fixtures, never the live endpoint.
- Before changing a response field, read [compatibility rules](docs/contracts.md) to identify downstream clients.
```

The API scores **7** (+4 independent service, +3 distinct contract check). Check the root, API, a deep API subdirectory and `apps/web/`. The web app scores **0** (+4 independent app, −4 parent covers its workflow). No web child is needed. A mixed change needs both workflows, not the API-only exception.

## Navigation alone can justify a child

`lib/bridge/` is a distinct import subsystem (+4). A registry selects adapters indirectly and feeds a separate normalization step; entry points and relationships aren't apparent from the parent or folder names (+3 navigation gap). **7 points:** create a child even though commands and rules are inherited. Do not add +2 for size without evidence that the subsystem is large.

```md
# Import bridge

`lib/bridge/` translates vendor records into the shared order format.
Start at `registry.py` to see which adapter handles a vendor. The runner
passes its output to `normalize.py` before handing records to the order store.

- For a new input field, follow its adapter in `adapters/` and the matching fixture in `fixtures/`.
- Use the [root checks](../../AGENTS.md) for this subtree.
```

## Threshold and counterexamples

- **6, accept:** a subsystem (+4) has local conventions (+2) for mapping fixtures to scenarios that need a short explanation. The parent cannot describe the mapping in one sentence.
- **5, defer:** an independent package (+4) has separate owners (+1) but currently needs only a short ownership pointer. Keep it at the parent.
- **7, reject:** an independent app (+4) uses a separate runtime (+3), but a single parent note naming the runtime covers the only local difference. Do not subtract 4 if the parent does not yet contain that note. A score alone does not justify a file.
- **Existing child below threshold:** in refresh mode, preserve useful material and suggest consolidation. Do not remove the file.

## Refresh: conflicting evidence

A README still says `npm run lint`, the package now defines only `check`, and CI runs `pnpm check` in `ui/`. Inspect `check` before substituting it: a type check may not replace lint. Retain the documented review gate even if CI has no matching job. Report unsupported validation separately rather than guessing.

## Other boundaries worth testing

- SSR: the build rejects browser globals in shared rendering code. Name the actual server entry and browser-only hook; don't create parallel instructions for every component.
- Generated clients: point editors to the schema and documented generator, not the output tree. Verify any required paired diff.
- A subtree with no local check or different invariant needs no file, even if it is large. An explicitly requested path-only refresh must not rewrite the root for convenience.
