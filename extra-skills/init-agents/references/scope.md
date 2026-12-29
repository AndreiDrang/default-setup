# Scope is a design choice; discovery depends on the client

Use `AGENTS.md` in ordinary Markdown for portable guidance. No required headings, metadata or special inclusion syntax. A root file describes shared rules. A nested file describes the narrower directory and its descendants. Name the parent and make any exception explicit, but **do not assume that a link imports it**.

## Check the consumer

| Consumer | Behavior to account for |
| --- | --- |
| [AGENTS.md convention](https://agents.md/) | Put specialized guidance near the work. The closest applicable file supplies the more specific instruction. This convention is not a guarantee of how every client discovers files. |
| [Codex](https://developers.openai.com/codex/guides/agents-md/) | At startup, global guidance is separate. From the project root to the working directory, take at most one non-empty file per directory: `AGENTS.override.md`, then `AGENTS.md`, then configured fallbacks. More local instructions come later. Project guidance has a combined `project_doc_max_bytes` budget (default 32 KiB). Inspect actual settings when relevant. |
| [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/configuration.md#context-files) | Check the installed version's **Context files** docs. Pi 1.12 loads agent-directory and ancestor context for the working directory. `AGENTS.override.md` replaces same-directory `AGENTS.md` or `CLAUDE.md`, not ancestor instructions. There may be context above the Git root. |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) | Check support for the specific surface. Where supported, the nearest `AGENTS.md` takes precedence. Also inspect repository-wide and path-specific Copilot instructions. Do not rely on `AGENTS.override.md` being recognized. |

For other clients or versions, consult their current docs or inspect the actual loaded context. Don't promise that opening a nested file automatically refreshes a session started at the root. When a local safety rule must be found from the root, add a short conditional pointer there if in scope. Never make an instruction file the only enforcement of a security constraint.

## Review a real tree

1. Record each relevant directory, file, intended parent, local exception and likely launch directory. Check alternative names, capitalization, symlinks, generated headers and config before creating a competing file. Edit a generated file's source only when authorized.
2. If both same-directory files exist, compare them. In override-first clients the regular file can be hidden entirely, not merged. Never create an override by default, delete an existing alternative, or silently move shared rules into a client-specific file. If an override is intentional, preserve the user's chosen convention.
3. Trace root → selected package → deep leaf, then a sibling. Repeat from the root for a task editing that leaf. Compare which files should matter with what the client can see. Check the combined cost, not just individual line counts. A byte budget is not a token budget.
4. Verify with a fresh session or the client's context inspector when available and authorized. Ask for the loaded file paths and the applicable check for a representative change; compare to the files on disk. A model's answer alone is not proof. Otherwise label the result a static preview.

Example: with `AGENTS.md`, `api/AGENTS.md`, and `api/AGENTS.override.md`, a Codex session launched in `api/src` normally sees the root and API override. A root launch does not imply the same chain. A sibling `web/` should not inherit the API exception. If both API files are needed for portability, review their differences rather than treating one as redundant.
