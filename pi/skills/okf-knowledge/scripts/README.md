# okf-knowledge scripts

Standalone, stdlib-only CLI tools that build and check each part of an OKF
bundle. Run them with any Python 3.10+; PyYAML is used when installed but not
required. Examples assume the repository root as working directory;
`<skill-dir>` is the directory containing the skill's `SKILL.md`, and
`<bundle>` is the bundle directory (`<scope-root>/okf`, e.g. `okf`).

| Script               | Builds / checks                                                                                                                                                                    | Example                                                                                                                                                                                      |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `okf_new_concept.py` | A new concept document (frontmatter + body skeleton from `templates/concept.md`) and its bucket-index line                                                                         | `python <skill-dir>/scripts/okf_new_concept.py --bundle <bundle> --path rules/my-rule --type "Business Rule" --title "My rule" --description "…" --source <path/to/source-file> --tag rules` |
| `okf_validate.py`    | The whole bundle: frontmatter, reserved names, root-index version, links, duplicate resources, source_paths, index coverage, log format + 1000-line limit, AGENTS.md managed block | `python <skill-dir>/scripts/okf_validate.py --bundle <bundle> --repo-root . --check-agents-md`                                                                                               |
| `okf_prune_log.py`   | Brings `log.md` back under the line limit by pruning the oldest `## YYYY-MM-DD` sections and refreshing the header's prune note (cutoff date + `git log --follow` hint)            | `python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md --dry-run` (drop `--dry-run` to write)                                                                                    |

Typical loop after editing the bundle by hand or with the skill:

```bash
python <skill-dir>/scripts/okf_validate.py --bundle <bundle> --repo-root . --check-agents-md
python <skill-dir>/scripts/okf_prune_log.py --log <bundle>/log.md   # only needed when validate reports >1000 lines
```

Exit codes: `okf_validate.py` returns 1 on any FAIL (warnings are OK),
`okf_prune_log.py` returns 0 when the log is already within the limit.
