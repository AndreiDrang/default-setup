# default-setup — Zellij + vibe + pi + omo baseline

Backup of my personal terminal + AI-CLI stack, captured 2026-09-20.
Self-sufficient: everything needed to restore lives in this repo — copy each
stored config to its destination and you're back at the known-good state.

## Stack and versions

| Component          | Version                           | Notes                                                                                                              |
| ------------------ | --------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Zellij             | 0.46.2                            | terminal emulator + multiplexer in one (`zellij terminal`)                                                         |
| Bash               | 5.3.9                             | stock + dynamic pane-title block (OSC 0)                                                                           |
| Vibe CLI           | 3.2.9                             | agent this stack is edited with; binary at `~/.local/bin/vibe`                                                     |
| pi coding agent    | 1.12.0                            | npm global `@earendil-works/pi-coding-agent` under nvm Node v24.16.0                                               |
| oppi (HuggingFace) | 0.1.0 (git `0448f03`, 2026-11-30) | pi extension package loaded on demand with `pi -e git:github.com/huggingface/oppy`; nothing installed or persisted |
| omo agent          | 5.1.141 (senpi 2026.12.17-3)      | pi-family CLI agent; bun global `omo-ai` under `~/.bun`                                                            |
| OS                 | Ubuntu 26.04.1 LTS (Wayland)      | —                                                                                                                  |

## Stored configs and where they go

Copy each file to its live location (`mkdir -p` the parent dir first):

| Stored in repo         | Destination                                       |
| ---------------------- | ------------------------------------------------- |
| `zellij/config.kdl`    | `~/.config/zellij/config.kdl`                     |
| `pi/settings.json`     | `~/.pi/agent/settings.json`                       |
| `pi/mcp-adapter.json`  | `~/.pi/agent/mcp-adapter.json` (then `chmod 600`) |
| `pi/extensions/`       | `~/.pi/agent/extensions/`                         |
| `pi/skills/`           | `~/.pi/agent/skills/`                             |
| `omo/settings.json`    | `~/.omo/agent/settings.json`                      |
| `omo/mcp-adapter.json` | `~/.omo/agent/mcp-adapter.json` (`chmod 600`)     |
| `omo/extensions/`      | `~/.omo/agent/extensions/`                        |
| `omo/omo.jsonc`        | `~/.omo/omo.jsonc`                                |
| `vibe/config.toml`     | `~/.vibe/config.toml`                             |
| `vibe/skills/`         | `~/.vibe/skills/`                                 |
| `extra-skills/`        | `~/.agents/skills/` or project `.agents/skills/`  |
| `bash/pane-title.sh`   | append to `~/.bashrc`                             |

What each piece does:

- **`config.kdl`** — keybinds, options, `default_mode "locked"`,
  `session_name "main"`, `show_startup_tips false`,
  `theme_dark "kanagawa"` / `theme_light "catppuccin-latte"`.
  Zellij's own terminal window (`zellij terminal`; launcher installed with
  `zellij setup --install-desktop-entry`) opens straight into the `main` session,
  so no separate terminal emulator is needed.
- **`settings.json`** — pi theme, default model `zai/glm-5.4` + thinking `high`,
  enabled packages list, subagent model overrides.
- **`mcp-adapter.json`** — 12 MCP servers incl. `highcharts`, `lighthouse`,
  `railway`, `radius` (renamed from `mcp.json`:
  pi-mcp-adapter no longer reads `~/.pi/agent/mcp.json`), most with `lifecycle: "lazy"`.
  **Sanitized**: `Bearer <YOUR_ZAI_API_TOKEN>` and
  `<YOUR_CONTEXT7_KEY>` are placeholders — fill them after restore, then re-login
  each provider (`~/.pi/agent/auth.json` is never backed up).
- **`extensions/`** — `herdr-agent-state.ts`, `tokenjuice.js`, `rtk.ts` (rewrites bash
  commands through `rtk` for token savings) — all vendored.
- **`pi/skills/`** — all 14 skills vendored from `~/.pi/agent/skills/`:
  `agents-sdk`, `cloudflare`, `cloudflare-worker-readme`, `durable-objects`,
  `generate-readme`, `json-logging`, `mcp-server-architecture`, `okf-knowledge`
  (v0.3.0), `python-docs-and-comments`, `supabase-postgres-best-practices`,
  `tests-creation`, `use-railway` (1.8.1), `workers-best-practices`, `wrangler`
  (the Cloudflare/Railway ones originally gist-fetched; stored here so a restore
  doesn't depend on the gists). Kept identical to live by union syncs (see `log.md`).
  The `commit` skill is not here: pi loads it from the global
  `~/.agents/skills/` (see `extra-skills/`).
- **oppi** — HuggingFace's `@huggingface/oppi`: a single pi extension
  (`extension/oppi.ts`) that replaces pi's four tools (`bash`, `read`, `edit`,
  `write`) and its system prompt with versions reworked from Harness
  Leaderboard trajectory findings (background jobs survive timeouts, 300 s
  default bash timeout, head+tail output truncation, a diff returned after
  edits, ≈820-token prompt). Run it on demand with
  `pi -e git:github.com/huggingface/oppy`: pi clones the repo (SSH remote,
  re-fetched on every start) into `~/.pi/agent/tmp/extensions/git-github.com/`
  and writes nothing to `settings.json`. Deliberately **not** in
  `pi/settings.json` `packages` — a global install would replace the tools and
  prompt of every pi session (upstream recommends `-e` or `--local`). Tuning via
  env: `OPPI_BASH_TIMEOUT` (300), `OPPI_MAX_OUTPUT_CHARS` (12000),
  `OPPI_OUTPUT_DIR` (`/tmp/oppi-output`). Nothing to restore beyond the command.
- **`omo/settings.json`** — omo theme `dark`, default provider
  `zai` model `glm-5.4` + thinking `high`, enabled packages
  list, subagent model overrides (same shape as pi's settings).
- **`omo/mcp-adapter.json`** — 12 MCP servers (adds `lean-lsp` and `osgrep`;
  unlike pi's set it has no `railway`/`radius`) plus a
  `settings` block (`toolPrefix: "server"`, `idleTimeout: 10`, `directTools: false`);
  the `claude-code` import was dropped. **Sanitized** exactly like pi's:
  `Bearer <YOUR_ZAI_API_TOKEN>` and `<YOUR_CONTEXT7_KEY>` are placeholders —
  fill them after restore, then re-login each provider
  (`~/.omo/agent/auth.json` is never backed up).
- **`omo/extensions/`** — `herdr-agent-state.ts` (v9: Windows-path support),
  `tokenjuice.js`, `diff.js`, `files.js`, `prompt-url-widget.js`, `tps.js`
  (all vendored). The former `rtk.ts` was removed live and is no longer stored.
- **`omo/omo.jsonc`** — omo's own config (read by the OMO extension bundled in
  `omo-ai`): memory-reflection sandbox `off` (bwrap cannot create a user
  namespace on this host), `categories.quick` → `zai/glm-5.3-flash` (repointed
  from an out-of-credits OpenRouter), applied `_migrations`. No secrets.
- **`vibe/config.toml`** — Vibe CLI config: active model `mistral-5-0-flash`,
  `mistral` + `llamacpp` providers, 6 models, tool permission/allowlist rules,
  and 5 MCP servers (`pg-aiguide`, `cloudflare-docs`, `context7`, `lean-lsp`,
  `playwright`).
  **Sanitized**: `CONTEXT7_API_KEY` appears only as `<YOUR_CONTEXT7_KEY>` —
  fill it after restore. The old `opencode-ai`/`opencode-studio-server`
  bash-allowlist entries were removed together with opencode itself.
- **`vibe/skills/`** — all 28 skills vendored from `~/.vibe/skills/`: the 26-skill
  Cloudflare registry set (refreshed 2026-12-08: `agents-sdk`, `artifacts`, `basin`,
  `cf-cli`, `cloudflare`, `cloudflare-app-bootstrap`, `cloudflare-email-service`,
  `cloudflare-one`, `cloudflare-one-migrations`, `durable-objects`, `flagship`,
  `frameworks-on-cloudflare`, `gateway-workers`, `k2`, `nextjs-on-cloudflare`,
  `programmable-flow-protection`, `sandbox-migrate-to-next`, `sandbox-next`,
  `sandbox-sdk`, `sandbox-stable`, `turnstile-spin`, `web-perf`,
  `workers-best-practices`, `workers-development`, `workers-profiling`, `wrangler`)
  plus `security-audit`, which the registry no longer ships (kept re-installed
  live from this copy) and `okf-knowledge` v0.3.0 (identical to
  `pi/skills/okf-knowledge`). The old `kami` symlink was dropped — its
  target no longer exists anywhere. `commit` is not here: vibe loads it from
  the global `~/.agents/skills/` (see `extra-skills/`).
- **`extra-skills/`** — agent-independent skills; mirrors the global
  `~/.agents/skills/` in both directions (newest version wins), so it is both the
  backup of the global skills and the stash they are installed from. Now 12
  skills, identical on both sides: `commit` (the single copy of the commit
  skill — pi and vibe both load `~/.agents/skills/`; replaces the old
  `/commit-changes` prompt and the monolithic vibe skill: structured local
  Conventional Commits, no push, three modes only — all, `include <paths>`,
  `exclude <paths>` — no co-author trailers, modular layout: `scripts/`
  (`prepare.sh`, `commit_group.sh`, `check_sensitive.sh`, `lib.sh`) enforce
  the branch, staging, path-boundary and secret checks; `references/` and
  `templates/` hold the classification, planning and message rules),
  `agents-sdk`, `cloudflare`, `durable-objects`,
  `workers-best-practices`, `wrangler` (cloudflare/skills via `npx skills`,
  2026-08-06 — identical to the `pi/skills/` copies), `find-skills`
  (vercel-labs/skills), `merge-ready` (every-app/open-seo), `security-audit`
  (cloudflare/security-audit-skill, 2026-11-09 — an older lineage than the
  `vibe/skills/` copy and than upstream), `generate-readme` (identical to
  `pi/skills/`), `use-railway` 1.8.1 (identical copies also live in
  `~/.claude/skills/` and `~/.codex/skills/`) and `okf-knowledge` v0.3.0
  (project-agnostic OKF knowledge-base skill: `SKILL.md` + `references/`,
  `templates/`, `scripts/` incl. a pinned upstream validator in
  `scripts/vendor/`; identical to `pi/skills/okf-knowledge`). Copy into a
  project's `.agents/skills/` when needed. `~/.agents/.skill-lock.json` (the
  `npx skills` lock) tracks 15 skills — `merge-ready`, `find-skills`, the five
  cloudflare ones, `security-audit` and seven long-gone open-seo ones — and is
  not backed up; `use-railway`, `okf-knowledge` and `commit` are not
  lock-managed.
- **`bash/pane-title.sh`** — dynamic zellij pane titles: while a command runs the pane
  title shows the command, at the prompt it shows `user@host: cwd`. Zellij renders this
  in pane frames and collapsed/stacked pane lines. Precedence: manual rename
  (`Ctrl p` `c` / `zellij action rename-pane`) > this OSC title > command name.
  Install: `grep -q zellij-pane-title ~/.bashrc || cat bash/pane-title.sh >> ~/.bashrc`.

Not backed up (reinstall or regenerate): pi/omo/vibe prompts / profiles,
npm addons (reinstall via `pi install npm:<package>`), sessions and state,
all secrets. `oppi` stores no config either — the `-e` clone under
`~/.pi/agent/tmp/extensions/` is a cache and is never synced.
omo's skills are all gist-fetched now (re-fetch them from
<https://gist.github.com/AndreiDrang>; pi skills are stored in `pi/skills/`).
The one exception is `~/.omo/agent/skills/commit`: still the old monolithic
commit skill (flags, co-author trailer
`Co-authored-by: sisyphus-dev-ai <sisyphus-dev-ai@users.noreply.github.com>`),
not backed up; the current skill is `extra-skills/commit`. The commit prompts
(`commit-changes.md`) were removed from pi and omo in favour of these skills.
omo's `models-store.json` (successor of the old `models.json`) is a
self-refreshing model-catalog cache and is not backed up.
Also never backed up
for omo: `auth.json` (zai / GitHub Copilot / ChatGPT-subscription tokens),
sessions, caches, telemetry (`omo-senpi/`), and vendored `bin/` (`rg`, `fd`).
For vibe only `config.toml` and `skills/` are stored — logs, sessions,
plugin data and caches under `~/.vibe/` are not backed up.
opencode is no longer part of the stack: the binary/config are gone and its
leftover entries were removed from `vibe/config.toml` and the pi/omo
`tokenjuice.js` extensions.
Verify after restore: `zellij setup --check` and
`zellij --version && vibe --version && pi --version && omo --version`.

