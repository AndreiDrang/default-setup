# Changelog

## 2026-12-28

- `pi/skills/okf-knowledge/` and `extra-skills/okf-knowledge/`: v0.2.0 → v0.3.0
  (targets OKF 0.3), mirrored from
  `~/Documents/Prog/RedPandaDev/tbel/.agents/skills/okf-knowledge/` (without
  `__pycache__`). Updated `SKILL.md`, references, templates and scripts; new
  `references/frontmatter.md`, `scripts/ruff.toml` and `scripts/vendor/` (the
  upstream `okf-generate` `validate.py` pinned at
  `dfef2d1`, sha256-verified by `okf_validate.py`). Both copies identical again.
- `okf-knowledge` v0.3.0 installed live: `~/.pi/agent/skills/` and
  `~/.agents/skills/` (also loaded by pi) upgraded from v0.2.0,
  `~/.vibe/skills/` got it for the first time. New `vibe/skills/okf-knowledge/`
  backs up the vibe copy (now 29 skills). All copies identical.
- `pi/settings.json`: re-copied from live after pi 1.10.0 → 1.12.0 —
  `lastChangelogVersion` 1.12.0, `extensionChangelogVersions` bumped
  (`pi-subagents` 0.91.0, `pi-usage-extension` 0.11.0, `pi-lens` 4.9.0).
  `pi/extensions/`, `pi/skills/` and `pi/mcp-adapter.json` (after placeholder
  substitution) verified identical to live. README version table: pi 1.12.0.
- `vibe/config.toml`: re-synced from live (vibe 3.2.3 → 3.2.9) and
  re-sanitized (`<YOUR_CONTEXT7_KEY>`) — active model `mistral-large-4-0` →
  new `mistral-5-0-flash` (`thinking = "max"`, 6 models now), new `playwright`
  stdio MCP server (`npx -y @playwright/mcp@latest`, 5 servers now).
- `vibe/skills/` → live `~/.vibe/skills/`: this machine had only the
  2026-08-06 copies of `agents-sdk`, `cloudflare`, `durable-objects`,
  `workers-best-practices`, `wrangler` and none of the other 2026-12-08
  registry skills → pushed all 29 from the repo (repo newer); removed the
  dangling live `kami` symlink (target gone, already dropped from the repo).
  Live and repo identical.

## 2026-12-18

- `pi/settings.json`: re-copied from live `~/.pi/agent/settings.json` after
  `pi update --all` — `pi-lens` 4.6.1 → 4.6.2 in `extensionChangelogVersions`,
  `hideThinkingBlock` `true` → `false`, new `cacheWarming: "idle"` key.
  `pi/extensions/` and `pi/mcp-adapter.json` verified unchanged vs live (the
  latter identical after placeholder substitution) — not touched.
- `pi/skills/`: union sync — this machine's live `~/.pi/agent/skills/` had
  never received `generate-readme`, `json-logging` and
  `supabase-postgres-best-practices` (the 2026-12-15 sync below ran on another
  machine; its commits were only pulled here today) → pushed from the repo,
  while live `use-railway` had moved on to 1.8.1 (queryable changelog /
  `railway changelog` CLI commands, CLI source refs up to v5.49.1) → pulled
  into the repo. Now 14 skills, identical on both sides.
- `extra-skills/use-railway/`: 1.8.0 → 1.8.1 from live
  `~/.agents/skills/use-railway` (the `~/.claude/skills/` and `~/.codex/skills/`
  copies were already 1.8.1 live); identical to `pi/skills/use-railway` again.
- `omo/`: `settings.json`, `extensions/` and `mcp-adapter.json` verified
  identical to live omo 5.1.141 (the latter after placeholder substitution) —
  untouched. New: `omo/omo.jsonc` (omo's own config: reflection sandbox off,
  `categories.quick` → `zai/glm-5.3-flash`; no secrets) had never been backed
  up — added. README version table 5.1.108 (senpi 2026.12.12) → 5.1.141
  (senpi 2026.12.17-3).
- `extra-skills/` ↔ `~/.agents/skills/`: union sync — pushed `okf-knowledge`
  v0.2.0 live (it had only ever been installed on the other machine); pulled
  the 8 skills that existed only live into the stash: `agents-sdk`, `cloudflare`,
  `durable-objects`, `workers-best-practices`, `wrangler` (cloudflare/skills via
  `npx skills`, 2026-08-06 — identical to the `pi/skills/` copies),
  `generate-readme` (identical to `pi/skills/`), `merge-ready`, `security-audit`
  (2026-11-09 — older lineage than the `vibe/skills/` copy and than upstream
  HEAD; `npx skills`-managed, so left for `npx skills update`), and refreshed
  `find-skills` (+`npx skills check` line). Now 11 skills, identical on both
  sides. `~/.agents/.skill-lock.json` untouched.

## 2026-12-15

- `pi/skills/`: synced as a union (newest wins) after live `~/.pi/agent/skills/`
  turned out to be reverted vs the repo — 7 skills missing live, `okf-knowledge`
  back at v0.0.2 (single `SKILL.md`), `use-railway` at 1.7.1. Live restored from
  the repo (7 skills + `okf-knowledge` v0.2.0 + `use-railway` 1.8.0); the repo
  gained the 3 skills that existed only live: `generate-readme`, `json-logging`
  (v1.2.0), `supabase-postgres-best-practices`. Now 14 skills, identical on both
  sides.
- `vibe/skills/`: live `~/.vibe/skills/` had moved to a 26-skill Cloudflare
  registry set (refreshed 2026-12-08). Pulled all 26 into the repo — the 5
  overlapping skills (`agents-sdk`, `cloudflare`, `durable-objects`,
  `workers-best-practices`, `wrangler`) replaced by the newer registry versions.
  `commit` and `security-audit` were gone live, so they were re-installed into
  live from the repo (union both ways). Dropped the `kami` symlink: its target
  `~/.agents/skills/kami` no longer exists anywhere. Now 28 skills, identical on
  both sides.
- `extra-skills/` ↔ global `~/.agents/skills/`: now synced bidirectionally
  (newest wins) instead of being a manual-only stash. Pulled `find-skills`
  (vercel-labs/skills) and `use-railway` into the stash; installed
  `okf-knowledge` v0.2.0 into `~/.agents/skills/`; upgraded `use-railway`
  1.7.1 → 1.8.0 in `~/.agents/skills/`, `~/.claude/skills/` and
  `~/.codex/skills/` (identical copies). Stash and global dir are identical
  (3 skills). `~/.agents/.skill-lock.json` left untouched (still tracks only
  `find-skills`).

## 2026-12-14

- `extra-skills/okf-knowledge/`: upgraded v0.0.2 → v0.1.0 from the tbel project
  (`.agents/skills/okf-knowledge/`). The monolithic 36 KB `SKILL.md` is now a
  10 KB `SKILL.md` plus `references/` (`bundle-anatomy.md`, `checklist.md`,
  `conformance.md`), `templates/` (6 files: concept, types, root/directory
  indexes, log, AGENTS.md block) and `scripts/` (`okf_validate.py`,
  `okf_new_concept.py`, `okf_prune_log.py`, shared `_okf_common.py` + README —
  stdlib-only CLI tools). Mirrored with `rsync -a --delete`, excluding
  `scripts/__pycache__/`.
- Global pi skill upgraded the same way: live `~/.pi/agent/skills/okf-knowledge/`
  overwritten with the `extra-skills/okf-knowledge/` copy (v0.0.2 → v0.1.0), then
  `pi/skills/` re-synced from live (`rsync -a --delete`; no other drift), so the
  `extra-skills/`, live and `pi/skills/` copies are identical again. Caveat: the
  skill's bash examples hardcode `.agents/skills/okf-knowledge/scripts/…`; used as
  a global skill, resolve `scripts/…` against `~/.pi/agent/skills/okf-knowledge/`.
- Dropped Alacritty from the stack after migrating to Zellij's own terminal
  (`zellij terminal`, the "Terminal Workspace" launcher): the `alacritty/` module
  (`alacritty.toml` + `themes/kanagawa_wave.toml`) is removed; `README.md` (title,
  version table — Alacritty and Theme rows —, stored-configs table, module notes,
  verify command) and `AGENTS.md` (stack description, install, refresh list, verify
  command, changelog scope) no longer mention it. Alacritty itself is still
  installed and configured on the machine — only the backup was dropped (old files
  remain in git history).
- `vibe/config.toml`: removed the Alacritty permission entries — `~/.config/alacritty/*`
  from the `write_file` and `edit` allowlists, `~/.config/alacritty/themes/*` and the
  `alacritty` command from the `bash` allowlist — live (`~/.vibe/config.toml`, backup
  at `~/.vibe/config.toml.bak-pre-alacritty-removal`) and mirrored here.
- `vibe/config.toml` re-synced from live per the manual diff procedure: picked up
  `auto_compact_threshold = 500000` on the `mistral-large-4-0` model, which the copy
  had missed. Copy re-verified identical to live except the `<YOUR_CONTEXT7_KEY>`
  placeholder.
- `extra-skills/okf-knowledge/`, live `~/.pi/agent/skills/okf-knowledge/` and
  `pi/skills/okf-knowledge/`: v0.1.0 → v0.2.0, re-imported from the tbel project,
  where the fix was made. v0.1.0 still carried that project everywhere (tbel =
  TokenBel): the anatomy of its real `okf/` bundle, `src/tbel/…` example paths, a
  "Real example in okf/" column, "this repository's adapted block", and script
  commands hard-coded to `.agents/skills/okf-knowledge/scripts/…`, which only
  resolves when the skill is installed inside a project (the caveat noted above no
  longer applies). v0.2.0 is project-agnostic: placeholders (`<skill-dir>`,
  `<bundle>`, `<scope-root>`), an illustrative bundle layout and concept types, a
  generic managed AGENTS.md block with `<bundle>` substituted on write; no tbel
  mentions remain. All three copies are byte-identical to tbel's copy. Verified:
  scripts parse and run; `--check-agents-md` passes with the block written for the
  real bundle path.

## 2026-12-13

- Synced `pi/` and `omo/` from live and added the new `vibe/` module; version
  table updated (zellij 0.45.1 → 0.46.1, pi 1.3.0 → 1.10.0,
  omo 5.1.33/senpi 2026.10.13 → 5.1.108/senpi 2026.12.12, vibe 3.2.3 added).
- `pi/settings.json`: changelog marker bumped to 1.10.0, default model now
  `zai/glm-5.4`, new `extensionChangelogVersions` / `radiusIntroShown` state.
- `omo/settings.json`: default model now `glm-5.4`, all four subagent overrides
  moved to `anthropic/claude-haiku-5-5`, new `extensionChangelogVersions`.
- `pi/mcp-adapter.json`: now 12 servers — added `lighthouse`, `railway`,
  `radius`; dropped `osgrep` and `drawio` (both removed live). Secrets
  re-sanitized to placeholders.
- `omo/mcp-adapter.json`: now 12 servers — added `lighthouse` (was live-only
  since 2026-12-07); secrets re-sanitized.
- `pi/skills/`: added `use-railway` (now 11 skills vendored).
- `omo/extensions/`: restored `diff.js`, `files.js`, `prompt-url-widget.js`,
  `tps.js` — they are still present live, and the repo mirrors live via
  `rsync -a --delete`. `rtk.ts` stays removed (gone live too).
- `vibe/` (new module): `vibe/config.toml` from `~/.vibe/config.toml` with
  `CONTEXT7_API_KEY` sanitized to `<YOUR_CONTEXT7_KEY>`; `vibe/skills/` mirrors
  `~/.vibe/skills/` (8 skills, `kami` kept as a symlink).
- Removed opencode completely: the binary/config were already gone from the
  system; now also dropped the `opencode-ai`/`opencode-studio-server` bash
  allowlist entries from `~/.vibe/config.toml` (hence from `vibe/config.toml`)
  and the `opencode` source-detection branch from the live `tokenjuice.js`
  extensions of pi and omo (mirrored into `pi/extensions/` and
  `omo/extensions/`).
- `extra-skills/` (new): хранилище доп. скиллов, не привязанных к агенту;
  первым скопирован `okf-knowledge` из `.agents/skills/okf-knowledge`
  проекта tbel (идентичен `pi/skills/okf-knowledge`).

## 2026-12-07

- `pi/mcp-adapter.json`: dropped the `drawio` server (`npx -y @drawio/mcp`) —
  removed live from `~/.pi/agent/mcp-adapter.json` along with its npx install
  (`~/.npm/_npx`), the npm download-cache entries and `~/.cache/drawio-mcp/`;
  the template now lists 9 servers (live has 10 — `lighthouse` is still
  live-only, not yet synced here).
- `omo/mcp-adapter.json`: dropped the same `drawio` server, removed live from
  `~/.omo/agent/mcp-adapter.json` as well; the template now lists 11 servers
  (live has 12 — `lighthouse` still live-only here too).

## 2026-12-03

- `pi/settings.json`: `subagents.agentOverrides.researcher.model` changed from
  `zai/glm-5.2` to `zai/glm-5.3-flash` — the pi `researcher` subagent now runs on
  GLM 5.3 Flash. Live `~/.pi/agent/settings.json` updated the same way
  (from `anthropic/claude-haiku-5-5`; backup kept at
  `~/.pi/agent/settings.json.bak-pre-researcher-5.3-flash`).
- `pi/settings.json`: re-pinned all subagent roles — `scout`, `worker`,
  `researcher` now `zai/glm-5.3-flash`; `reviewer`, `oracle`, `delegate`,
  `evidence-auditor` pinned to `zai/glm-5.4`. Live
  `~/.pi/agent/settings.json` updated identically (scout/worker/oracle were
  `anthropic/claude-haiku-5-5`; reviewer/evidence-auditor/delegate were
  previously unpinned).

## 2026-10-15

Refreshed `pi/` and `omo/` from live configs (pi 1.0.4 → 1.3.0, omo 5.1.21 →
5.1.33 / senpi 2026.10.13; version table updated to match):

- `pi/settings.json`: added `"hideThinkingBlock": true`; changelog marker
  bumped to 1.3.0.
- `pi/extensions/`: added new `rtk.ts` (rewrites bash commands through `rtk`
  for token savings) alongside `herdr-agent-state.ts` / `tokenjuice.js`.
- `pi/skills/`: unchanged (already in sync).
- `pi/mcp-adapter.json`: dropped `osgrep` server (removed live); now 10
  servers.
- `omo/settings.json`: added `"hideThinkingBlock": true`; transient state
  keys dropped as live no longer stores them (`lastChangelogVersion`,
  `changelogSeen`, `tipsHistory`, `modelThinkingLevels`,
  `modelLastOnThinkingLevels`).
- `omo/extensions/`: unchanged (already in sync).
- `omo/mcp-adapter.json`: unchanged — still structurally identical to live
  (12 servers, incl. `lean-lsp` + `osgrep`); placeholders re-verified.
- `README.md`: server counts and `pi/extensions` description updated
  alongside the version bump.

## 2026-10-07

Refreshed `pi/` and `omo/` from live configs (pi 0.99.1 → 1.0.4, omo 5.1.1 →
5.1.21 / senpi 2026.10.10-3; version table updated to match):

- `pi/settings.json`: added `"extensions": ["-builtin:mcp"]` (builtin MCP
  client disabled in favor of the pi-mcp-adapter package); changelog marker
  bumped to 1.0.4.
- `pi/mcp-adapter.json`: re-sanitized from live — added `highcharts` server
  and `lifecycle: "lazy"` on `fff`; now 11 servers.
- `pi/extensions/`, `pi/skills/`: unchanged (already in sync).
- `omo/settings.json`: default model switched to `zai/glm-5.3`, fallback
  chains bumped (`gpt-6-luna`, `gpt-6-sol`, `zai/glm-5.3-flash` thinking
  level), `-builtin:mcp` extension added, tips-history grown.
- `omo/extensions/`: mirrored live — removed `rtk.ts`, `diff.js`, `tps.js`,
  `files.js`, `prompt-url-widget.js`; `herdr-agent-state.ts` bumped v8 → v9
  (Windows-path support). Now only `herdr-agent-state.ts` + `tokenjuice.js`.
- `omo/mcp-adapter.json`: re-sanitized from live — dropped `claude-code`
  import and `codedeebee`; added `settings` block (`toolPrefix`,
  `idleTimeout`, `directTools`), `lifecycle: "lazy"` everywhere, and
  `drawio`, `codegraph`, `zread`, `lean-lsp`, `highcharts`; now 12 servers.
- Removed `omo/models.json` (obsolete — omo moved off the local sleeve
  proxy; its successor `models-store.json` is a regenerable catalog cache,
  not backed up) and `omo/skills/` (custom `hard-planner*` skills no longer
  exist live).
- `README.md`/`AGENTS.md` updated for the removed files and new server
  counts (prose/path docs only).

## 2026-09-29

- Added new `omo/` module — backup of the omo agent config (omo `5.1.1`,
  engine senpi 2026.9.29), mirroring the `pi/` module layout:
  - `omo/settings.json` — theme `dark`, default provider
    `chatgpt-subscription` / model `gpt-6-luna` + thinking `high`, packages
    list, subagent model overrides.
  - `omo/mcp-adapter.json` — sanitized from live `~/.omo/agent/mcp-adapter.json`:
    8 MCP servers + `claude-code` import; real tokens replaced with
    `Bearer <YOUR_ZAI_API_TOKEN>` / `<YOUR_CONTEXT7_KEY>` placeholders.
  - `omo/extensions/` — 7 vendored extensions: `herdr-agent-state.ts`,
    `tokenjuice.js`, `rtk.ts`, `diff.js`, `tps.js`, `files.js`,
    `prompt-url-widget.js` (verified byte-identical to live).
  - Deliberately excluded: `auth.json` (zai / Copilot / ChatGPT tokens),
    sessions, caches, telemetry (`omo-senpi/`), vendored `bin/rg`+`fd`,
    skills/prompts (gist-fetched like pi's).
- `README.md`: version table, stored-configs table, and module notes extended
  with the omo rows (part of the module addition).
- `omo/` refresh (same day, live omo gained new files; binary still `5.1.1`):
  - Added `omo/models.json` — new local provider-routing config: `openai`,
    `zai-coding-plan`, `opencode` all via the sleeve proxy at
    `http://127.0.0.1:17321`; no secrets.
  - Added `omo/skills/` — two new custom skills from
    `~/.omo/agent/skills/`: `hard-planner`, `hard-planner-research-writer`
    (gist-fetched skills stay excluded).
  - `omo/settings.json`, `omo/mcp-adapter.json`, `omo/extensions/`: verified
    byte-identical to live — unchanged.
- `README.md` / `AGENTS.md`: stored-configs table, bullets, and refresh
  instructions extended for `omo/models.json` + `omo/skills/`.
- `omo/settings.json`: synced from live — added per-model thinking prefs:
  `modelThinkingLevels` and `modelLastOnThinkingLevels` set
  `chatgpt-subscription/gpt-6-luna-fast` → `low` (+ `model-command-search`
  tips-history entry). Everything else verified unchanged
  (`mcp-adapter.json`, `models.json`, `extensions/`, both custom skills);
  omo still `5.1.1`.
- `omo/settings.json`: synced again — `tipsHistory` gained two more entries
  (`model-cycling-scope`, `thinking-budgets`); no functional config change.
  All other module files re-verified unchanged; omo still `5.1.1`.
- `pi/` refresh (pi `0.87.1` → `0.99.1`):
  - `pi/settings.json`: synced from live — `lastChangelogVersion`
    `0.87.1` → `0.99.1`; subagent model overrides updated: `scout`/`worker`
    → `openai-codex/gpt-5.6-luna`, `researcher` → `zai/glm-5.2`, `oracle`
    → `openai-codex/gpt-5.6-terra` (was `gpt-6-luna` / `glm-5.3` /
    `gpt-6-sol`).
  - Added `pi/skills/` — all 10 skills vendored from `~/.pi/agent/skills/`
    (359 files: `agents-sdk`, `cloudflare`, `cloudflare-worker-readme`,
    `durable-objects`, `mcp-server-architecture`, `okf-knowledge`,
    `python-docs-and-comments`, `tests-creation`, `workers-best-practices`,
    `wrangler`). Previously excluded as gist-fetched — now stored so a
    restore doesn't depend on the gists.
  - `pi/mcp-adapter.json`: verified identical to live after masking tokens —
    unchanged, placeholders intact. `pi/extensions/`: verified byte-identical
    to live — unchanged.
- `README.md` / `AGENTS.md`: pi version table bumped `0.87.1` → `0.99.1`,
  stored-configs table / refresh list / module notes extended for
  `pi/skills/`; "not backed up" paragraph updated (pi skills now stored).

## 2026-09-27

- `pi/mcp-adapter.json`: renamed from `pi/mcp.json` — pi-mcp-adapter no longer
  reads `~/.pi/agent/mcp.json`; the live file moved to
  `~/.pi/agent/mcp-adapter.json`. Content unchanged: verified identical to the
  previous repo copy after masking tokens; sanitization placeholders preserved.
- `README.md` version table: pi coding agent `0.86.1` → `0.87.1` (missed in
  the 2026-09-25 refresh).

## 2026-09-25

- `pi/settings.json`: synced from live `~/.pi/agent/settings.json` — updated
  subagent model overrides: `scout` and `worker` → `openai-codex/gpt-6-luna`,
  `researcher` → `zai/glm-5.3`, `oracle` → `openai-codex/gpt-6-sol`
  (was `gpt-5.6-luna` / `glm-5.2` / `gpt-5.6-terra`).
- `pi/settings.json`: `lastChangelogVersion` bumped `0.86.1` → `0.87.1`.

## 2026-09-21

- `zellij/config.kdl`: added `pane_frame_style "full"` to restore the pre-0.45
  full-border pane frames instead of the new default single title line.
- `zellij/config.kdl`: added `stacked_pane_list false` to restore the pre-0.45
  stacked-pane rendering (expanded pane in place, stacked panes look like normal
  collapsed panes) instead of the one-line title list.
- Removed the "Install" note and the "Refreshing the backup" section from
  `README.md` (moved into `AGENTS.md`).
- Added `AGENTS.md`: instructions for agents on refreshing/upgrading the repo
  data (config copy map, `mcp.json` sanitization, version-table upkeep) and the
  mandatory change-log task.
- Added `log.md` (this file) as the repo change log.
