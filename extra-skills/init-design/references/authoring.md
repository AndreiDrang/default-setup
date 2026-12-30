# Turn evidence into design rules

The reader is an agent about to change a screen. Every line should settle a decision it would otherwise guess.

## Write rules that decide something

Use **situation → choice → where to see it**. Add the reason if the repository records one.

| Instead of | Write |
| --- | --- |
| Keep the UI clean and consistent. | One primary button per form; other actions use `btn-default` (`templates/project/form.html`). |
| The project uses Jinja includes and Alpine. | Render page content on the server. Use Alpine only for menus, filters and dialogs. |
| Primary color is `#1d4ed8`. | `primary` marks the main action and the current navigation item. Never use it for status. |
| Use modern SaaS styling. | Omit it. |
| Cards use `rounded-lg border bg-white p-4 shadow-sm`. | Wrap a group of related facts in the `card` partial. Don't nest cards. |

Test each rule: **could it be pasted into another project's guide unchanged?** If so, make it specific or delete it. Also delete anything a linter already enforces or a glance at the named file would show.

## Match the wording to the proof

| Claim | Needs | Wording |
| --- | --- | --- |
| Documented rule | A guide, comment or decision that says so | State it and name the source. Note code that breaks it. |
| Enforced rule | A lint rule, type or component API that prevents the alternative | Name the mechanism. |
| Convention | Several independent current uses and no equal competitor | “List pages put filters above the table.” Limit it to what was inspected. |
| Single example | One file | “`billing.html` shows …”, not “always”. |
| Conflict | Two live patterns | Name both and say which to use for new work **only** if evidence settles it. |
| Reason or audience | A written statement | Otherwise describe the visible effect: “dense tables, little decoration”. |

**Absence is not a ban.** If the project has no badges, icons or loading state, nobody necessarily decided against them. Write “no existing pattern for X; ask before adding one” once under When unsure, and only for things an agent is likely to reach for. Keep “don't” for documented rules, broken results and clear conflicts with current screens. An unused class is unused, not forbidden.

Challenge every “always”, “never” and “only” with a search for a counterexample. Mark a gap with `Unknown:` only if it affects the next change. Don't make up brand values, breakpoints, component names or user research.

## Topics to consider

Cover a topic only where the project has a real answer. These are prompts, not required headings.

- **Character:** density, restraint, formality, type of product. Prefer a concrete description of the surface to a list of adjectives.
- **Layout:** page shell, section order, summary before detail, grid or card use, content width, vertical rhythm, behavior at narrow widths.
- **Color and type:** the role of each semantic color, heading levels, emphasis, theme pairs. Roles matter more than values.
- **Depth and shape:** what separates surfaces, such as borders, background, shadow or spacing. When radius changes.
- **Icons:** the set in use, sizes, and when an icon needs a text label.
- **Components:** which existing block to use when, its variants, and what looks similar but isn't. Cover buttons, navigation, cards, tables, tabs, dialogs, alerts and badges as relevant.
- **Forms and filters:** grouping, labels, required or optional marks, where errors appear, preserved input, reset, state kept in the URL.
- **Tables and charts:** when a table beats cards, alignment, sorting, sticky parts, empty rows, gaps in data, legends and tooltips.
- **Data display:** currency and unit labels, precision, dates and time zones, missing versus zero, derived or uncertain values.
- **States and interaction:** loading, empty, error, disabled and success. What must work without scripts. When confirmation is needed. Motion and reduced motion.
- **Copy:** language, tone, capitalization, button verbs, preferred product terms, how errors suggest a next step.

Pair a prohibition with the alternative. Include the mistakes an agent is likely to make *here*: redesigning a page for a small change, replacing server-rendered content with a client-only view, hiding data behind hover, changing table density or numeric precision, adding a color without a role.

## Record accessibility honestly

Document what the project does and which shared parts provide it: visible labels, focus style, keyboard handling, error association, status shown by more than color. Don't claim compliance from reading source.

If you check a value, use the WCAG 2.2 AA thresholds: text contrast **4.5:1**, or **3:1** for large text (at least 18 pt, or 14 pt bold); **3:1** for control boundaries, states and meaningful graphics; pointer targets at least **24 × 24 CSS px**, with exceptions such as inline links and sufficient spacing. Color can't be the only signal (level A). Compute contrast from the two colors that really meet, in each theme. Transparency, gradients and images need a rendered check.

If every example of a surface has the same failure, name the closest sound pattern as the option to ask about.

An existing failure is a finding for the final reply. In the document, tell agents not to extend it, and don't present it as the standard or silently pick a new color.

## Keep it short and durable

- Most guides fit in 60–200 lines; an app with about ten templates often needs fewer than 80. Long lines count too: if a bullet explains markup the canonical example already shows, point to the example. Past 300 lines, look for catalogs. Never pad.
- Name paths, components and tokens, not line numbers, counts or long class strings.
- Reference `AGENTS.md`, `ARCHITECTURE.md` and UI docs by path when present. State only their design consequence.
- Say each rule once, in the section where the reader would look for it.
- Leave out this skill, scan output, scores, secrets and personal paths.
