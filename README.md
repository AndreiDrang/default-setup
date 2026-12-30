# default-setup

My personal terminal + AI coding CLI setup — **Zellij**, **pi**, **omo** and
**vibe** — backed up so that a fresh machine can be brought back to the same
known-good state. Everything needed for a restore lives in this repo; secrets
are replaced with placeholders.

- Changes over time: [`log.md`](./log.md)
- Rules for agents updating this repo: [`AGENTS.md`](./AGENTS.md)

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

## What's in the repo

```text
zellij/config.kdl      Zellij config (keybinds, themes, session)
bash/pane-title.sh     ~/.bashrc snippet: live pane titles in Zellij
pi/                    pi agent: settings, MCP servers, extensions, skills
omo/                   omo agent: settings, MCP servers, extensions, omo.jsonc
vibe/                  vibe CLI: config.toml, skills
extra-skills/          global skills shared by every agent (~/.agents/skills)
```

## Restore on a new machine

### 1. Install the tools

```bash
sudo apt install zellij                         # or a release from github.com/zellij-org/zellij
npm install -g @earendil-works/pi-coding-agent  # pi (Node v24 via nvm)
bun add -g omo-ai                               # omo
# vibe: use its official installer (ends up at ~/.local/bin/vibe)
```

### 2. Copy the configs

Run from the repo root:

```bash
# Zellij + bash
install -Dm644 zellij/config.kdl ~/.config/zellij/config.kdl
grep -q zellij-pane-title ~/.bashrc || cat bash/pane-title.sh >> ~/.bashrc

# pi
mkdir -p ~/.pi/agent
cp pi/settings.json ~/.pi/agent/
install -Dm600 pi/mcp-adapter.json ~/.pi/agent/mcp-adapter.json
cp -r pi/extensions pi/skills ~/.pi/agent/

# omo
mkdir -p ~/.omo/agent
cp omo/settings.json ~/.omo/agent/
install -Dm600 omo/mcp-adapter.json ~/.omo/agent/mcp-adapter.json
cp -r omo/extensions ~/.omo/agent/
cp omo/omo.jsonc ~/.omo/omo.jsonc

# vibe
mkdir -p ~/.vibe
cp vibe/config.toml ~/.vibe/
cp -r vibe/skills ~/.vibe/

# global skills (used by pi and vibe)
mkdir -p ~/.agents/skills
cp -r extra-skills/. ~/.agents/skills/
```

The same mapping as a table:

| Stored in repo         | Destination                                       |
| ---------------------- | ------------------------------------------------- |
| `zellij/config.kdl`    | `~/.config/zellij/config.kdl`                     |
| `bash/pane-title.sh`   | append to `~/.bashrc`                             |
| `pi/settings.json`     | `~/.pi/agent/settings.json`                       |
| `pi/mcp-adapter.json`  | `~/.pi/agent/mcp-adapter.json` (`chmod 600`)      |
| `pi/extensions/`       | `~/.pi/agent/extensions/`                         |
| `pi/skills/`           | `~/.pi/agent/skills/`                             |
| `omo/settings.json`    | `~/.omo/agent/settings.json`                      |
| `omo/mcp-adapter.json` | `~/.omo/agent/mcp-adapter.json` (`chmod 600`)     |
| `omo/extensions/`      | `~/.omo/agent/extensions/`                        |
| `omo/omo.jsonc`        | `~/.omo/omo.jsonc`                                |
| `vibe/config.toml`     | `~/.vibe/config.toml`                             |
| `vibe/skills/`         | `~/.vibe/skills/`                                 |
| `extra-skills/`        | `~/.agents/skills/` or project `.agents/skills/`  |

### 3. Fill in the secrets

Tokens are stored as placeholders. Replace them in the **live** files (never
commit the real values):

| Placeholder                   | Live file(s)                                                    |
| ----------------------------- | --------------------------------------------------------------- |
| `Bearer <YOUR_ZAI_API_TOKEN>` | `~/.pi/agent/mcp-adapter.json`, `~/.omo/agent/mcp-adapter.json` |
| `<YOUR_CONTEXT7_KEY>`         | both `mcp-adapter.json` files and `~/.vibe/config.toml`         |

Then log in to each provider again in every agent — `auth.json` files are
never backed up.

### 4. Verify

```bash
zellij setup --check
zellij --version && vibe --version && pi --version && omo --version
```

## Components

### Zellij and bash

- **`zellij/config.kdl`** — keybinds and options: `default_mode "locked"`,
  `session_name "main"`, `show_startup_tips false`,
  `theme_dark "kanagawa"` / `theme_light "catppuccin-latte"`. Zellij's own
  window (`zellij terminal`, launcher from `zellij setup --install-desktop-entry`)
  opens straight into the `main` session — no separate terminal emulator needed.
- **`bash/pane-title.sh`** — while a command runs the pane title shows it; at
  the prompt it shows `user@host: cwd`. A manual rename (`Ctrl p` `c`) still
  wins over it.

### pi

- **`settings.json`** — theme `dark`, default model `anthropic/claude-sonnet-5-6` with
  thinking `high`, enabled packages, subagent model overrides.
- **`mcp-adapter.json`** — 17 MCP servers (`cloudflare-docs`, `codedeebee`,
  `codegraph`, `context7`, `fff`, `gritr-keepa`, `gritr-parser`,
  `gritr-skills`, `highcharts`, `lighthouse`, `osgrep`, `pg-aiguide`,
  `playwright`, `radius`, `railway`, `web-search-prime`, `zread`) plus a
  `claude-code` import, most with `lifecycle: "lazy"`. Placeholders: see
  step 3.
- **`extensions/`** — `herdr-agent-state.ts`, `tokenjuice.js`, `rtk.ts`
  (routes bash commands through `rtk` to save tokens).
- **`skills/`** — 13 skills, see [Skills](#skills).
- **oppi** (optional) — HuggingFace's `@huggingface/oppi` replaces pi's
  `bash`/`read`/`edit`/`write` tools and system prompt with tuned versions.
  Run it per session with `pi -e git:github.com/huggingface/oppy`; nothing to
  restore. Do **not** add it to `packages` in `settings.json` — that would
  replace the tools in every pi session. Tuning via env:
  `OPPI_BASH_TIMEOUT` (300), `OPPI_MAX_OUTPUT_CHARS` (12000),
  `OPPI_OUTPUT_DIR` (`/tmp/oppi-output`).

### omo

- **`settings.json`** — same shape as pi's: theme `dark`, `zai/glm-5.4`,
  thinking `high`, packages, subagent overrides.
- **`mcp-adapter.json`** — 12 MCP servers: pi's set without `railway`/`radius`,
  plus `lean-lsp` and `osgrep`; a `settings` block (`toolPrefix: "server"`,
  `idleTimeout: 10`, `directTools: false`). Placeholders: see step 3.
- **`extensions/`** — `herdr-agent-state.ts`, `tokenjuice.js`, `diff.js`,
  `files.js`, `prompt-url-widget.js`, `tps.js`.
- **`omo.jsonc`** — omo's own config: memory-reflection sandbox `off` (bwrap
  cannot create a user namespace on this host), `categories.quick` →
  `zai/glm-5.3-flash`. No secrets.
- **Skills** — omo's skills are fetched from
  <https://gist.github.com/AndreiDrang> and not stored here.
  `~/.omo/agent/skills/commit` is a local exception (older commit skill with
  the trailer `Co-authored-by: sisyphus-dev-ai <sisyphus-dev-ai@users.noreply.github.com>`);
  the current commit skill is `extra-skills/commit`.

### vibe

- **`config.toml`** — active model `mistral-5-0-flash`, `mistral` + `llamacpp`
  providers, 6 models, tool permission/allowlist rules and 5 MCP servers
  (`pg-aiguide`, `cloudflare-docs`, `context7`, `lean-lsp`, `playwright`).
  Placeholder: see step 3.
- **`skills/`** — 27 skills, see [Skills](#skills).

## Skills

pi and vibe both load the global `~/.agents/skills/` in addition to their own
skill folder, so shared skills live there only once.

| Repo folder     | Live folder           | Used by  | Skills |
| --------------- | --------------------- | -------- | ------ |
| `extra-skills/` | `~/.agents/skills/`   | pi, vibe | 15     |
| `pi/skills/`    | `~/.pi/agent/skills/` | pi       | 13     |
| `vibe/skills/`  | `~/.vibe/skills/`     | vibe     | 27     |

- **Global (`extra-skills/`)** — `agents-sdk`, `cloudflare`, `commit`,
  `copilot-instructions`, `durable-objects`, `find-skills`, `generate-readme`,
  `init-agents`, `init-architecture`, `init-design`, `okf-knowledge`,
  `security-audit`, `use-railway` (1.8.1), `workers-best-practices`, `wrangler`.
- **pi (`pi/skills/`)** — `agents-sdk`, `cloudflare`,
  `cloudflare-worker-readme`, `durable-objects`, `generate-readme`,
  `json-logging`, `mcp-server-architecture`, `python-docs-and-comments`,
  `supabase-postgres-best-practices`, `tests-creation`, `use-railway` (1.8.1),
  `workers-best-practices`, `wrangler`.
- **vibe (`vibe/skills/`)** — the Cloudflare registry set (refreshed
  2026-12-08): `agents-sdk`, `artifacts`, `basin`, `cf-cli`, `cloudflare`,
  `cloudflare-app-bootstrap`, `cloudflare-email-service`, `cloudflare-one`,
  `cloudflare-one-migrations`, `durable-objects`, `flagship`,
  `frameworks-on-cloudflare`, `gateway-workers`, `k2`, `nextjs-on-cloudflare`,
  `programmable-flow-protection`, `sandbox-migrate-to-next`, `sandbox-next`,
  `sandbox-sdk`, `sandbox-stable`, `turnstile-spin`, `web-perf`,
  `workers-best-practices`, `workers-development`, `workers-profiling`,
  `wrangler`; plus `security-audit`.

Highlights:

- **`commit`** — structured local Conventional Commits (never pushes). Three
  modes: everything, `include <paths>`, `exclude <paths>`. Scripts enforce
  branch, staging and secret checks; no co-author trailers.
- **`okf-knowledge`** (v0.3.0) — builds and maintains Open Knowledge Format
  bundles; ships a pinned upstream validator in `scripts/vendor/`.
- **`copilot-instructions`, `init-agents`, `init-architecture`, `init-design`**
  — global skills converted from the corresponding pi prompt templates. The
  three `init-*` skills are bundles with references, templates and tested
  read-only Python helpers.
- Copy any `extra-skills/` skill into a project's `.agents/skills/` to use it
  per project.

Notes for syncing: only `find-skills` in `~/.agents/skills/` is managed by
`npx skills` (lock file `~/.agents/.skill-lock.json`, not backed up) — update
it with `npx skills update`, never by hand. Every other skill there (the five
Cloudflare ones, `commit`, `okf-knowledge`, `security-audit`, `use-railway`,
etc.) is an untracked copy. Identical copies of `use-railway` also live in
`~/.claude/skills/` and `~/.codex/skills/`.

## Not backed up

Reinstall or regenerate these instead:

- secrets and `auth.json` of every agent (zai, GitHub Copilot, ChatGPT tokens)
- sessions, logs, caches, state and telemetry (`omo-senpi/`)
- prompts and profiles of pi, omo and vibe
- npm add-ons — reinstall with `pi install npm:<package>`
- omo's `models-store.json` (self-refreshing model catalog) and its vendored
  `bin/` (`rg`, `fd`)
- the oppi clone under `~/.pi/agent/tmp/extensions/` (a cache)
