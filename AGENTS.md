# AGENTS.md — instructions for coding agents working on this repo

This repo is a backup of the personal terminal + AI-CLI stack
(Zellij + vibe + pi coding agent + omo agent). Follow these rules when
asked to update, refresh, or extend it.

## Restoring (context — don't do this on request here)

- Install the stack: `sudo apt install zellij` (or zellij from its
  [official releases](https://github.com/zellij-org/zellij/releases)); vibe via its
  official installer (binary at `~/.local/bin/vibe`); pi via npm
  (`@earendil-works/pi-coding-agent`); omo via bun (`bun add -g omo-ai`).
- Copy each stored config to its live location per the table in `README.md`,
  fill in the sanitized tokens in `vibe/config.toml`, `pi/mcp-adapter.json` and
  `omo/mcp-adapter.json`, and re-login each MCP provider in each agent.

## Upgrading / refreshing the repo data

When live configs have changed and the backup must catch up:

1. `cp` the live configs over the repo copies (for directories, mirror with
   `rsync -a --delete` so files removed live also disappear from the repo):
   - `~/.config/zellij/config.kdl` → `zellij/config.kdl`
   - `~/.pi/agent/settings.json` → `pi/settings.json`
   - `~/.pi/agent/extensions/` → `pi/extensions/`
   - `~/.pi/agent/skills/` → `pi/skills/`
   - `~/.omo/agent/settings.json` → `omo/settings.json`
   - `~/.omo/agent/extensions/` → `omo/extensions/`
   - `~/.omo/omo.jsonc` → `omo/omo.jsonc` (omo's own config, no secrets — plain `cp`)
   - `~/.vibe/config.toml` → `vibe/config.toml`
   - `~/.vibe/skills/` → `vibe/skills/`
   - omo no longer has `models.json` (its successor `models-store.json` is a
     self-refreshing model-catalog cache — not backed up) and no custom
     `hard-planner*` skills; don't re-add `omo/models.json` or `omo/skills/`.
   - `extra-skills/` ↔ `~/.agents/skills/` (global, agent-independent skills;
     `~/.claude/skills/` and `~/.codex/skills/` may hold identical copies): sync
     bidirectionally as a union — pull live-only skills into the stash, push
     stash-only skills (e.g. `okf-knowledge`) live, newest version wins. Never
     hand-edit `~/.agents/.skill-lock.json` (managed by `npx skills`); on this
     machine only `find-skills` is tracked in it — refresh that with
     `npx skills update`, never by hand, then re-sync. All other skills in
     `~/.agents/skills/` (including the five Cloudflare ones and
     `security-audit`) are untracked copies.
   - oppi (HuggingFace `@huggingface/oppi`, run as
     `pi -e git:github.com/huggingface/oppy`) has no config to sync: pi fetches
     it on demand and caches the clone under `~/.pi/agent/tmp/extensions/` — a
     cache, never copy it into the repo. Do not add
     `git:github.com/huggingface/oppy` to `pi/settings.json` `packages` (it
     replaces pi's tools and system prompt in every session). Only update its
     README row when the upstream tag/commit noted there has moved (check with
     `git -C ~/.pi/agent/tmp/extensions/git-github.com/*/huggingface/oppy describe --tags`).
2. `pi/mcp-adapter.json` (live: `~/.pi/agent/mcp-adapter.json`),
   `omo/mcp-adapter.json` (live: `~/.omo/agent/mcp-adapter.json`) and
   `vibe/config.toml` (live: `~/.vibe/config.toml`): **never** `cp`
   the raw live files. Diff them manually and re-sanitize secrets — tokens must
   appear only as `Bearer <YOUR_ZAI_API_TOKEN>` and `<YOUR_CONTEXT7_KEY>`
   placeholders.
3. If a component version changed, update the version table in `README.md`.
4. Never commit secrets, `auth.json`, sessions, or other state files.
5. Verify after any restore/refresh: `zellij setup --check` and
   `zellij --version && omo --version`.

Skill dirs (`pi/skills/`, `vibe/skills/`, `extra-skills/`) are the exception to
the `--delete` mirror: live skill dirs have been found stale or reverted
(2026-12-15: live pi lacked 7 skills and had `okf-knowledge` v0.0.2 /
`use-railway` 1.7.1 while the repo had v0.2.0 / 1.8.0). `diff -rq` first, then
sync as a union with newest-version-wins (check `version:` frontmatter and
`skill:<name>@<version>` markers) — never `--delete` the newer side.

## Multiple machines

This repo is synced from more than one machine (the 2026-12-15 union sync was
committed elsewhere and pulled here on 2026-12-18). "Live" always means the
machine you are on: `git pull` first, and when live disagrees with the repo,
check the commit dates / `git reflog` before calling it a revert — a skill that
is "missing" live may simply never have been installed on this box.

## Mandatory: fill the change log (config changes only)

Record an entry in `log.md` **only when the stored config data changes** —
anything under `zellij/`, `vibe/`, `pi/`, `omo/`, or `extra-skills/` (including
version bumps that also touch the version table in `README.md`).

Do **not** log changes to `README.md` prose, `AGENTS.md`, `log.md` itself,
or any other non-config files — those need no changelog entry.

- Entry format: a `## YYYY-MM-DD` heading followed by a bullet list of what
  changed and why.
- Newest entries go at the top, right under the `# Changelog` title.
- If today's date already has an entry, append bullets to it instead of
  creating a duplicate heading.
