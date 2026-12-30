# Worked examples

These projects are fictional. Reuse the level of detail, never the facts, paths or wording.

## A small server-rendered tool

Evidence: three templates extend one base file, one stylesheet has no variables, and there is no design documentation.

```md
# DESIGN.md

## Overview

Guidance for changing the status pages. This is a plain internal tool: one column, text first, no decoration. See `AGENTS.md` for commands.

## Canonical UI examples

- `templates/base.html`: page shell and navigation. Every page extends it.
- `templates/jobs.html`: list with a filter and an empty state. Copy this for new lists.

## Layout

Put the page title first, then the filter, then results. Long tables scroll inside `.table-wrap`; the page itself doesn't scroll sideways.

## Components

- Red text (`.failed`) marks a failed job and always comes with the word “Failed”. Don't use red for emphasis.
- There is one button style. Destructive actions ask for confirmation on a separate page (`templates/cancel.html`), not in a dialog.

## Voice & Content Strategy

An empty list says what would appear there and links to the way to create it.

## When unsure

Copy the nearest existing page. Ask before adding a color, a script or a second button style.
```

There are no tokens, because the project declares none. Typography is absent, because the browser default isn't a decision worth recording.

## Tokens with a clear authority

Evidence: `web/theme.css` declares variables for two themes, components use them, and `docs/brand.md` explains the accent color.

```md
## Colors

`web/theme.css` is the source; if values differ, it wins. Use the variables, not the hex values, in components.

- **`accent`** marks the single main action on a screen and the current step. `docs/brand.md` reserves it for actions, so don't use it in charts.
- **`danger`** marks destructive actions and failed states. Pair it with text or an icon.
- **`surface`** and **`on-surface`** change with the theme. Always use them together.
```

The useful information is the role and the pairing. A table of forty hex values would add neither.

## Competing patterns

Evidence: 31 pages use `.panel`, 6 use the `Card` component, the six are the newest, and `docs/ui-migration.md` says new pages use `Card`.

- **Wrong:** “Wrap content in `.panel`.” The count favors it, but this extends the legacy style.
- **Right:** “New pages use `Card` (`src/ui/Card.vue`). Older pages still use `.panel`; keep it when making a small change there (`docs/ui-migration.md`).”
- **Without the migration document:** “Both `.panel` and `Card` are in use. Match the page you are editing. Unknown: which one new pages should use.” Then raise the question in the reply.

## A small refresh

Evidence: the button partial moved, the rule still holds, and the paragraph explains a support problem that isn't visible in the source.

Before:

> Save buttons stay enabled while the form is invalid (`partials/button.html`). Support found that people couldn't tell why a disabled button didn't work.

After:

> Save buttons stay enabled while the form is invalid (`components/button.html`). Support found that people couldn't tell why a disabled button didn't work.

Only the path changed. The reason has no evidence in the source, but nothing contradicts it, so it stays.
