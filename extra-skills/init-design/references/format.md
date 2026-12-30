# Document format and tokens

New documents follow the public [DESIGN.md format](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md) so other tools can read them. It is marked **alpha** (checked against CLI 0.5.0, December 2026). This page is enough for normal use; don't fetch the specification during a run. An existing document keeps its own layout unless the user asks to convert it.

## Sections

Use `##` headings. Leave out sections with nothing useful to say, and keep the rest in this order:

1. Overview
2. Colors
3. Typography
4. Layout
5. Elevation & Depth
6. Shapes
7. Motion & Micro-interaction
8. Voice & Content Strategy
9. Components
10. Do's and Don'ts

Project-specific sections are allowed between or after these. Useful ones are **Canonical UI examples** (after Overview), **Forms and filters**, **Data display**, **Tables and charts**, **Accessibility** and **When unsure** (last). A repeated heading makes the file invalid. Merge thin sections: two lines about corners fit under Components.

Start with `# DESIGN.md`, after front matter if there is any.

## Decide whether to include tokens

Tokens are optional here. The format calls them normative, but in a repository the stylesheet or theme that ships is the authority. A copied palette goes stale silently.

- **Include a small set** when the project declares named values and the reader benefits from roles and exact values together. Take the names from the source; the size names below are only an example. A single value such as `--gap` can stay in prose.
- **Point to the source instead** when tokens are numerous, generated, computed or vary by theme in ways a copy would distort.
- **Leave tokens out** when values are only repeated literals. Describe the convention in prose. Naming a color `primary` because the format expects one would invent a system.

If tokens are included, state in Colors or Overview: “`path/to/theme.css` is the source; if values differ, it wins.” Never add a value to satisfy a linter.

## Token syntax

```yaml
---
version: alpha
name: Ledger
colors:
  primary: "#1d4ed8"
  on-primary: "#ffffff"
  light:
    surface: "#ffffff"
  dark:
    surface: "#0f172a"
typography:
  body:
    fontFamily: Inter, sans-serif
    fontSize: 14px
    lineHeight: 1.5
rounded:
  md: 6px
spacing:
  md: 16px
motion:
  state-change:
    duration: 150ms
    timingFunction: ease-out
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.md}"
---
```

- **Quote colors and references.** An unquoted `#1d4ed8` is a YAML comment and the value disappears. An unquoted `{…}` is a map.
- Dimensions use `px`, `em` or `rem`; durations use `ms`. Any CSS color is accepted. A bare channel list such as `210 40% 96%` is not a color, so write the function that wraps it.
- References use the full path: `{colors.light.surface}`. Only component entries may reference a whole typography token.
- Component properties are `backgroundColor`, `textColor`, `typography`, `rounded`, `padding`, `size`, `height`, `width`. Write a state as its own entry, for example `button-primary-hover`.
- Each top-level key may appear once in the file, either in front matter or in a fenced `yaml` block under its section.
- `omitted:` can list a token group the project deliberately lacks, with a reason. Don't use it for something you failed to find.

## Paths

Use repository-relative paths in backticks. The format also defines `` `@templates/card.html` `` for a file the reader should open. Such a reference resolves from the directory holding `DESIGN.md` and can't leave it. Use it for canonical examples if the project already uses the format; otherwise an ordinary path is fine.

For a document inside a package, write paths relative to that package. Name a shared file outside it in prose from the repository root and say so.

## Checks

Run the bundled [checker](../scripts/README.md). If the project already has the official `@google/design.md` linter installed and running it is permitted, it may be used as a second check. Don't install or download it. Its “missing typography” or “missing spacing” messages are not reasons to add tokens, and its contrast result ignores transparency.
