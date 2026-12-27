# okf-knowledge scripts

CLI tools that build and check each part of an OKF v0.3 bundle. Run them with
Python 3.10+ and PyYAML; the runner below provides both without touching the
project environment. Examples assume the repository root as working directory;
`<skill-dir>` is the directory containing the skill's `SKILL.md`, and
`<bundle>` is the bundle directory (`<scope-root>/okf`, e.g. `okf`).

| Script                 | Builds / checks                                                                                                                                                                          | Example                                                                                                                                                                                                                     |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `okf_validate.py`      | The whole bundle: the vendored upstream validator first (strict), then local checks — links, source URLs vs the root-index source root, duplicate resources, superseded_by, index coverage (deprecated under `# Deprecated`), log format + 1000-line limit, AGENTS.md managed block, v0.1/v0.2 leftovers | `uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_validate.py --bundle <bundle> --repo-root . --check-agents-md`                                                                                             |
| `okf_new_concept.py`   | A new concept document (v0.3 frontmatter + body skeleton) and its bucket-index line (inserted in title order, `-` and `*` lists both)                                                     | `uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_new_concept.py --bundle <bundle> --path rules/my-rule --type "Business Rule" --title "My rule" --description "…" --by <tool/model> --resource <repo-path> --source <repo-path> --tag rules` |
| `okf_prune_log.py`     | Brings `log.md` back under the line limit by pruning the oldest `## YYYY-MM-DD` sections and refreshing the header's prune note (cutoff date + `git log --follow` hint)                    | `uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md --dry-run` (drop `--dry-run` to write)                                                                                  |

`vendor/` holds a pinned, byte-for-byte copy of the upstream
`okf-generate` validator plus its license and provenance (`UPSTREAM.md`);
`okf_validate.py` runs it first and folds its findings into one report
(upstream errors and warnings are failures, except W120 for files that are
not concepts; upstream info is not). Never edit
the vendored file; update steps live in `vendor/UPSTREAM.md`, and a sha256
check guards it in `tests/scripts/test_okf_knowledge_skill.py`.

Create the root `index.md` with `x-okf-knowledge-source-root` before the first
concept: `okf_new_concept.py` needs that key to turn a repository path into a
source URL.

Typical loop after editing the bundle by hand or with the skill:

```bash
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_validate.py --bundle <bundle> --repo-root . --check-agents-md
uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md   # only when validate reports >1000 lines
```

Exit codes: `okf_validate.py` and the upstream validator return 1 on any
failure (0 = clean), `okf_new_concept.py` returns 1 on a refused write, and
`okf_prune_log.py` returns 0 when the log is already within the limit.
