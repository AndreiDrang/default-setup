# default-setup — Alacritty + Zellij + vibe + pi + omo baseline

Backup of my personal terminal + AI-CLI stack, captured 2026-09-20.
Self-sufficient: everything needed to restore lives in this repo — copy each
stored config to its destination and you're back at the known-good state.

## Stack and versions

| Component       | Version                      | Notes                                                                |
| --------------- | ---------------------------- | -------------------------------------------------------------------- |
| Alacritty       | 0.17.0                       | terminal emulator                                                    |
| Zellij          | 0.46.1                       | multiplexer; Alacritty starts it as its shell                        |
| Theme           | Kanagawa Wave                | palette file imported by `alacritty.toml`                            |
| Bash            | 5.3.9                        | stock + dynamic pane-title block (OSC 0)                             |
| Vibe CLI        | 3.2.3                        | agent this stack is edited with; binary at `~/.local/bin/vibe`       |
| pi coding agent | 1.10.0                       | npm global `@earendil-works/pi-coding-agent` under nvm Node v24.16.0 |
| omo agent       | 5.1.108 (senpi 2026.12.12)   | pi-family CLI agent; bun global `omo-ai` under `~/.bun`              |
| OS              | Ubuntu 26.04.1 LTS (Wayland) | —                                                                    |

## Stored configs and where they go

Copy each file to its live location (`mkdir -p` the parent dir first):

| Stored in repo                        | Destination                                       |
| ------------------------------------- | ------------------------------------------------- |
| `alacritty/alacritty.toml`            | `~/.config/alacritty/alacritty.toml`              |
| `alacritty/themes/kanagawa_wave.toml` | `~/.config/alacritty/themes/kanagawa_wave.toml`   |
| `zellij/config.kdl`                   | `~/.config/zellij/config.kdl`                     |
| `pi/settings.json`                    | `~/.pi/agent/settings.json`                       |
| `pi/mcp-adapter.json`                 | `~/.pi/agent/mcp-adapter.json` (then `chmod 600`) |
| `pi/extensions/`                      | `~/.pi/agent/extensions/`                         |
| `pi/skills/`                          | `~/.pi/agent/skills/`                             |
| `omo/settings.json`                   | `~/.omo/agent/settings.json`                      |
| `omo/mcp-adapter.json`                | `~/.omo/agent/mcp-adapter.json` (`chmod 600`)     |
| `omo/extensions/`                     | `~/.omo/agent/extensions/`                        |
| `vibe/config.toml`                    | `~/.vibe/config.toml`                             |
| `vibe/skills/`                        | `~/.vibe/skills/`                                 |
| `extra-skills/`                       | в `.agents/skills/` нужного проекта               |
| `bash/pane-title.sh`                  | append to `~/.bashrc`                             |

What each piece does:

- **`alacritty.toml`** — imports the Kanagawa Wave theme, owns background/cursor/font
  (wheat cursor override), and launches zellij as its shell (`zellij attach -c main`),
  so every terminal window lands in the zellij `main` session.
- **`kanagawa_wave.toml`** — full palette; included so no external theme repo is needed.
- **`config.kdl`** — keybinds, options, `default_mode "locked"`,
  `theme_dark "kanagawa"` / `theme_light "catppuccin-latte"`.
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
- **`pi/skills/`** — all 11 skills vendored from `~/.pi/agent/skills/`:
  `agents-sdk`, `cloudflare`, `cloudflare-worker-readme`, `durable-objects`,
  `mcp-server-architecture`, `okf-knowledge`, `python-docs-and-comments`,
  `tests-creation`, `use-railway`, `workers-best-practices`, `wrangler` (originally
  gist-fetched; stored here so a restore doesn't depend on the gists).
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
- **`vibe/config.toml`** — Vibe CLI config: active model `mistral-large-4-0`,
  `mistral` + `llamacpp` providers, 4 models, tool permission/allowlist rules,
  and 4 MCP servers (`pg-aiguide`, `cloudflare-docs`, `context7`, `lean-lsp`).
  **Sanitized**: `CONTEXT7_API_KEY` appears only as `<YOUR_CONTEXT7_KEY>` —
  fill it after restore. The old `opencode-ai`/`opencode-studio-server`
  bash-allowlist entries were removed together with opencode itself.
- **`vibe/skills/`** — all 8 skills vendored from `~/.vibe/skills/`:
  `agents-sdk`, `cloudflare`, `commit`, `durable-objects`, `kami` (symlink to
  `~/.agents/skills/kami`), `security-audit`, `workers-best-practices`, `wrangler`.
- **`extra-skills/`** — доп. скиллы, не привязанные к конкретному агенту
  (сейчас: `okf-knowledge`, база знаний ОКФ; идентичен `pi/skills/okf-knowledge`).
  При необходимости копируются в `.agents/skills/` нужного проекта.
- **`bash/pane-title.sh`** — dynamic zellij pane titles: while a command runs the pane
  title shows the command, at the prompt it shows `user@host: cwd`. Zellij renders this
  in pane frames and collapsed/stacked pane lines. Precedence: manual rename
  (`Ctrl p` `c` / `zellij action rename-pane`) > this OSC title > command name.
  Install: `grep -q zellij-pane-title ~/.bashrc || cat bash/pane-title.sh >> ~/.bashrc`.

Not backed up (reinstall or regenerate): pi/omo/vibe prompts / profiles,
npm addons (reinstall via `pi install npm:<package>`), sessions and state,
all secrets. omo's skills are all gist-fetched now (re-fetch them from
<https://gist.github.com/AndreiDrang>; pi skills are stored in `pi/skills/`).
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
`alacritty --version && zellij --version && vibe --version && pi --version && omo --version`.

