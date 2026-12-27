# Output formats

## 1. Classification (before planning)

```text
FILE                          → INTENT                    TYPE   SCOPE   MIXED
src/parser/lists.py           → support nested lists      feat   parser  no
tests/parser/test_lists.py    → support nested lists      feat   parser  no
src/cli/config.py             → handle empty config file  fix    cli     no
CHANGELOG.md                  → nested lists + config fix docs   -       yes
```

## 2. Commit plan (before executing)

```text
Commit 1/N: fix(cli): handle empty config file
* src/cli/config.py

Commit 2/N: feat(parser): support nested lists
* src/parser/lists.py
* tests/parser/test_lists.py

Commit 3/N: docs: record nested lists and config fix
* CHANGELOG.md
```

## 3. Completion

```text
✅ Created N commits

[1] fix(cli): handle empty config file
Hash: abc1234

[2] feat(parser): support nested lists
Hash: def5678

[3] docs: record nested lists and config fix
Hash: 9abcdef

📌 Commits created locally. NOT pushed.
```
