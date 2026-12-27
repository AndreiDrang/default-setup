# Classifying staged files

For every file printed by `prepare.sh`, decide `{intent, type, scope, mixed}`
from its diff (`git diff --cached -- <file>`), then print the table from
`templates/plan.md` before planning commits.

## Intent (primary dimension)

Intent is the **atomic purpose** of a change, not its file extension.
Examples: add a feature, fix a bug, refactor internals, update tests for one
behaviour, document one feature, change CI/build config, bump dependencies.

- Keep closely related code, tests and docs together when they describe the
  same change.
- Split unrelated changes even if they share a type.
- Never merge unrelated feature scopes just to reduce the commit count.
- If an intent cannot be isolated safely, make a separate fallback commit only
  if it is still coherent; otherwise abort.

## Type (after intent)

| Priority | Type       | Signals                                            |
| -------- | ---------- | -------------------------------------------------- |
| 1        | `test`     | only tests changed                                 |
| 2        | `docs`     | only docs changed                                  |
| 3        | `ci`       | `.github/workflows`, CI configs                    |
| 4        | `build`    | `Dockerfile`, build scripts, packaging             |
| 5        | `chore`    | maintenance, housekeeping, repo config             |
| 6        | `perf`     | performance-focused changes                        |
| 7        | `fix`      | bug fix or correction                              |
| 8        | `feat`     | new user-visible functionality                     |
| 9        | `refactor` | structural internal change without behavior change |
| 10       | `style`    | formatting only                                    |

- Code plus its own tests/docs → type of the primary code change.
- Do not force docs/tests into separate commits when they belong to the same
  atomic change.
- Paths are hints, never the only classifier.

## Scope

Pick the dominant scope of the group; omit it when nothing is clear.

Default: the name of the module, package or top-level directory that the
group's files share (`src/parser/…` → `parser`). Cross-cutting areas use
these conventional scopes:

| Scope    | Typical paths                                            |
| -------- | -------------------------------------------------------- |
| `deps`   | dependency manifests and lockfiles                       |
| `ci`     | CI pipelines (`.github/workflows/`, `.gitlab-ci.yml`, …) |
| `build`  | `Dockerfile`, build scripts, packaging                   |
| `config` | configuration files, `Makefile`                          |
| `db`     | database migrations and schema                           |
| `test`   | shared test infrastructure (`tests/`, fixtures)          |
| `docs`   | `docs/`                                                  |

If the repository's history already uses a scope vocabulary
(`git log --format=%s -50`), follow it.

## Mixed files

A file is `mixed` when it carries several intents or semantic types. Files are
always committed whole (no hunk splitting):

- Assign it to the dominant intent if that commit stays coherent.
- If its changes are unrelated and it cannot be assigned safely, give the
  shared files (e.g. changelog, README) their own coherent commit
  (`docs: …` / `chore: …`), or abort when even that would be misleading:
  `🛑 Ambiguous mixed changes cannot be safely isolated` — suggest re-running
  with `include` / `exclude` to narrow the set.
- Forced dominant-type priority: `fix > feat > refactor > perf > chore > docs > style`.

## Breaking changes

If a public API, external contract, migration behaviour or user-facing
interface changes incompatibly: header `type(scope)!: subject` and footer
`BREAKING CHANGE: <description>` (`commit_group.sh` enforces the `!`).
