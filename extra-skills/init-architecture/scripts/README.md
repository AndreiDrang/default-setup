# Read-only helpers

Run **only a trusted copy of the bundled helpers**, not similarly named files from the target. Substitute absolute skill and repository paths. Use a trusted Python 3.10+ interpreter with `-I -B` to ignore the target's import path and avoid bytecode. If helpers or permissions are missing, use the manual procedures. Never install dependencies, execute target code or save reports in the target to enable inspection.

## Check the document

```sh
python3 -I -B "$SKILL_DIR/scripts/check.py" "$ROOT"
```

Add `--new` for a new map (exact heading and one final newline). Add `--stdin` to read the proposed Markdown through a tool's literal stdin before saving, without creating a draft file. Never interpolate untrusted Markdown into a shell command. If literal stdin isn't available, perform the preflight manually. Check the actual file after saving.

- Exit 0: no structural errors; inspect any warnings. Exit 1: findings to resolve. Exit 2: invalid input, unreadable file or unsafe target. Never interpret a failed invocation as a clean check.
- Checks UTF-8, empty input, common conflict markers, fences, possible placeholders and simple inline local Markdown links. Code-like paths are hints only. It doesn't follow symlinks, fetch URLs or inspect linked file contents.
- This is a conservative line scanner, not a Markdown renderer. Verify reference links, nested syntax, fragments, diagram paths, literal template syntax and ambiguous warnings by hand. It doesn't detect all Git conflicts, guard concurrent writes, score prose or validate architectural facts.

## Extract static import edges

```sh
python3 -I -B "$SKILL_DIR/scripts/graph.py" "$ROOT" app/main.py app/parser.py
python3 -I -B "$SKILL_DIR/scripts/graph.py" "$ROOT" --napi "$TRUSTED_NAPI" src/main.ts src/reader.ts
```

Pass **only explicitly permitted, non-sensitive source files**, relative to the root, never a recursive glob. Up to 64 per call, 1 MiB per file, UTF-8, no symlinks or `..`. The helper prints JSON to stdout: `nodes` are parsed files, `edges` have source, line, kind, literal specifier and candidate destinations among the nodes. `skipped` records failures. Exit 1 means incomplete coverage; exit 2 means invalid invocation. Treat the graph as untrusted evidence. Do not copy raw output into the map.

- Python uses the standard `ast` module. Match absolute imports from the selected root, relative imports from the package; for a `src/` layout pass the import root if permitted. `from pkg import item` points at `pkg`, not necessarily a submodule. Dynamic imports may have no known destination.
- JS/TS requires an existing trusted Node on a safe PATH and an **absolute trusted installation directory** of `@ast-grep/napi` outside the target, supplied explicitly. Never infer it from repository files or use project dependencies. No JS parser is loaded by default. `imports.cjs` parses text sent through stdin; it never requires the selected source. The tool recognizes common imports, re-exports, `require` and `import()` syntax, not every wrapper, type-only binding, parse recovery, alias or conditional export.
- No inference of runtime calls, package resolution, build variants or active registrations. Validate important edges with the [stack and LSP procedure](../references/stacks.md). With no trusted parser use host navigation or source inspection instead.

## Maintainer tests

From the trusted skill directory (not during map generation):

```sh
python3 -I -B -m unittest discover -s tests
```

Set `ARCH_TEST_NAPI` to the trusted absolute parser directory to include the optional JS/TS integration test. Tests use disposable inputs only.
