# Worked decisions

These are fictional fixtures, not commands or paths to copy. Adapt the templates to the evidence, not the other way around.

## Small library: root only

`Makefile` defines `verify-parser` and `regen`. CI runs both from the repository root. `src/table.py` names `grammar.csv` as its input. There is no separate package workflow.

```md
# Parser maintenance

- Edit `grammar.csv`, not `src/table.py`. From the repository root run `make regen` and include the regenerated table with grammar changes.
- For parser changes run `make verify-parser` from the root. It checks the table against the grammar and exercises the parser fixtures.
```

A second `src/AGENTS.md` would repeat the same rule. A list of every source file and “always write tests” would not prevent another mistake.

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

Applies to `services/api/` and its descendants. Keep [root rules](../../AGENTS.md) except for the API-only check below.

- For API-only changes run `pnpm test:contracts` from `services/api/` instead of the root test command. Use recorded fixtures, never the live endpoint.
- Before changing a response field, read [compatibility rules](docs/contracts.md) to identify downstream clients.
```

Check the root, API, a deep API subdirectory and `apps/web/`. No web child is needed. A mixed change needs both workflows, not the API-only exception.

## Refresh: conflicting evidence

A README still says `npm run lint`, the package now defines only `check`, and CI runs `pnpm check` in `ui/`. Inspect `check` before substituting it: a type check may not replace lint. Retain the documented review gate even if CI has no matching job. Report unsupported validation separately rather than guessing.

## Other boundaries worth testing

- SSR: the build rejects browser globals in shared rendering code. Name the actual server entry and browser-only hook; don't create parallel instructions for every component.
- Generated clients: point editors to the schema and documented generator, not the output tree. Verify any required paired diff.
- A subtree with no local check or different invariant needs no file, even if it is large. An explicitly requested path-only refresh must not rewrite the root for convenience.
