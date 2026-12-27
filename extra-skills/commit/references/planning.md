# Planning commits

## Defaults

- Grouping: **intent → type → scope** (fixed).
- At most **10** commits.
- A group is *large* at ≥ 10 files or ≥ 400 changed lines; a large group may be
  split further by module when that keeps each commit meaningful.

## Grouping rules

1. Group by intent.
2. Split by type if needed.
3. Split by scope if needed.
4. Split large groups by module.
5. Enforce the 10-commit limit only if semantic integrity is preserved.

### Reducing the commit count

Allowed merges:

- `style + docs` → `chore`
- `ci + build` → `chore`
- `perf + refactor` → `refactor`

Forbidden merges:

- unrelated `feat` scopes
- unrelated `fix` groups
- application code with dependency bumps, unless tightly coupled

If staying within 10 commits would force a misleading merge, do not commit:
show the best semantic plan, say it exceeds the limit and suggest running the
skill again with `include` / `exclude` on part of the changes.

## Commit order

`test` → `fix` → `feat` → `refactor` → `perf` → `ci` → `build` → `chore` →
`docs` → `style`. When intent grouping implies a different order for
coherence (e.g. a changelog commit describing the previous ones goes last),
semantic order wins.
