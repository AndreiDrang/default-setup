# Find the design language in the source

Choose the relevant rows and steps. Two pages sharing one stylesheet need reading, not a full survey.

## Survey in this order

1. **Recorded intent.** The existing `DESIGN.md`, `AGENTS.md`, `ARCHITECTURE.md`, `README.md`, `CONTRIBUTING.md`, `.github/copilot-instructions.md`, `docs/`, `wiki/`, module guides and local skills or rules (`.agents/skills/*/`, `.skills/*`). Take only what affects user-facing UI, copy or accessibility. Leave backend and release rules out.
2. **Shared definitions.** Token, theme and style entry points from the table below. They usually sit outside a scan directory named by the user, so check them even for a narrow request.
3. **Rendered surfaces.** Start with the named directory. Otherwise look at `templates/`, `src/**/templates/`, `app/`, `pages/`, `views/`, `components/`, `frontend/`, `web/`, `client/`, `static/`, `public/`. Follow a route or page registration to a layout, then to its components. An unregistered file may be dead.
4. **Behavior.** Validation, loading, empty and error branches often live in handlers and scripts rather than in markup.

## Where values are declared

| Stack | Look at | Easy to misread |
| --- | --- | --- |
| Tailwind v4 | `@theme` blocks in the CSS entry; `@utility`, `@custom-variant` | There may be no `tailwind.config.*`. `--color-x` is used as `bg-x`, not only as `var()`. Defaults remain available unless reset. |
| Tailwind v3 | `theme` and `theme.extend` in the config, presets, `@layer` rules | `extend` adds to the defaults; `theme` replaces them. |
| CSS variables | `:root`, theme classes, `[data-theme]`, media queries | One name can hold several values by theme. A bare `210 40% 96%` is wrapped by `hsl()` elsewhere. |
| Sass, Less | `_variables`, maps, mixins, `@use … with` | Framework defaults may be overridden at import. |
| CSS-in-JS, MUI, Chakra | `createTheme`, `ThemeProvider`, recipes, variants | Unset keys fall back to the library theme. Find the provider that is mounted. |
| Copied component kits (shadcn/ui) | The component source plus the CSS variables | The files belong to the project and may differ from upstream. |
| Server templates | Base layout, macros, partials, form widgets | Markup may be built by helpers or widget classes outside the template folder. |
| Native, Flutter | Asset catalogs, `themes.xml`, `ThemeData`, theme objects | Platform defaults apply where no value is set. Units are dp, sp or pt, not px. |

Generated files, vendored CSS, minified assets and compiled Tailwind output are not sources. Find what produces them.

## Count before generalizing

The [inventory helper](../scripts/README.md) covers web files. Run it on the root first, because shared styles often sit outside a named directory. Narrow it to directories if another product or a framework copy dominates the counts. Read its output as leads:

- **Declared and widely used:** a likely rule. Open two or three uses to learn the role, not only the value.
- **Declared, apparently unused:** check for utilities, scripts and dynamic names before calling it dead. Don't recommend it as the standard.
- **Undeclared but frequent:** a convention without a name. Describe it as a pattern, and don't invent a token.
- **One-off literal or arbitrary value:** usually drift. Don't document it as a choice. Mention it only if an agent would copy it by mistake.
- **Two competing systems:** establish which one recent, shared and registered pages use. A migration note or shared layout decides better than raw counts. If it stays unclear, say so.

Frequency proves use, not intent. An old page repeated forty times can still be the legacy style.

## Choose canonical examples

Pick the fewest files that show how to build the common screens: a page shell, then the main surface types the product really has (list, detail, form, dashboard, article) and the shared components they use. Three can be enough; more than twelve is a catalog.

A good example is registered or imported now, uses the shared building blocks and is typical of its kind. Skip one-off campaigns, experiments, legacy pages and screenshots without source. For each one record **path → what to copy from it → what not to copy**, if it contains a known exception.

## Inspect one surface completely

Counting misses hierarchy and behavior. Read at least one representative screen from shell to smallest control and note:

- what comes first, how sections are grouped and how dense they are;
- how primary, secondary and destructive actions differ;
- what happens with no data, slow data, invalid input and a failed request;
- how numbers, dates, units and missing values look;
- what changes at narrow widths and in each theme;
- what works before scripts load, if the server renders the page.

Then check a second screen of the same type. A difference is an exception, an evolution or proof that no rule exists.

If a screenshot or running page is already provided, use it to confirm the reading. Don't start the project just to obtain one unless that was authorized. Without a rendered view, don't claim how the page looks beyond what the source determines.
