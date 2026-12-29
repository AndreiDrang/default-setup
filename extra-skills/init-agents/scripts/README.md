# Read-only inspection helper

Use Python 3.10+; no packages, Git, network, or project commands required. Set `SKILL_DIR` to the absolute directory containing this skill's `SKILL.md` and `ROOT` to the trusted project root. `-I` isolates imports from the workspace; `-B` avoids writing bytecode. The helper does not edit the project.

```sh
python3 -I -B "$SKILL_DIR/scripts/agents.py" scan "$ROOT"
python3 -I -B "$SKILL_DIR/scripts/agents.py" check "$ROOT"
python3 -I -B "$SKILL_DIR/scripts/agents.py" check "$ROOT" \
  --profile override-first --budget 32768 --cwd . --cwd services/api/src --cwd apps/web
```

Substitute actual existing directories. `--cwd` takes a root-relative directory without `..`; repeat for multiple previews. It limits **chain output**, not file checks. Without it, `check` previews the root and every discovered instruction directory.

- `scan` lists paths and byte counts for exact `AGENTS.md` and `AGENTS.override.md` filenames, plus hints such as alternate instruction files, manifests and CI. It does not print contents or infer commands. An empty inventory is normal for new repositories.
- `check` reads instruction files, checks UTF-8 and nonempty content, and prints each chain in parent-first order. `portable` uses only `AGENTS.md`. `override-first` chooses a nonempty `AGENTS.override.md` over `AGENTS.md` at the same level. Neither preview loads home files, fallbacks, external parents, or client settings. Empty files are reported as errors even if a client skips them.
- `--budget N` warns on combined **file bytes**, excluding separators and external context. Default `0` disables warnings. A missing root, shadowed or ignored guidance, missing final newline and possible `{{placeholder}}` tokens also produce warnings. Inspect warnings manually; legitimate template examples can match.
- Exit `0`: no structural errors (warnings possible). `1`: failed inspection, special/symlinked instruction, invalid, empty or oversized file (>1 MiB), or a preview with no applicable instructions. `2`: argument syntax error. A missing chain can be intentional for a subtree-only project; use a scoped preview rather than adding a root just to pass.

This is a filesystem walk, **not** a Git-tracked-file list. It excludes symlink directories, nested repositories with `.git`, VCS metadata, and common dependency/build/cache names (see `SKIP` in `agents.py`). Check manually for intentional source roots matching those names, unusual file names, generated instructions and custom exclusions. Do not treat printed paths as shell input. Review links, commands, contradictions, duplicates, permissions and actual client loading separately.

To run the bundled regression tests:

```sh
python3 -I -B "$SKILL_DIR/tests/test_agents.py"
```
