# Architecture

{{What this repository groups together. State whether the units form one system, independent products, or a mix. Identify the workspace or distribution mechanism.}}

## Product and package map

| Unit or family | Code and entry point | Role | Shared dependency or consumer |
| --- | --- | --- | --- |
| {{Product or library}} | `{{path}}` | {{What it builds, runs or publishes}} | {{Which contract connects it to another unit, if any}} |

## Shared boundaries

- `{{contract or shared package}}` owns {{definition}}. {{Producers}} and {{consumers}} depend on it through {{public entry point, schema, build or other boundary}}.
- {{What can change or ship independently; distinguish sources, built artifacts and deployment targets. Cite supporting configuration.}}

## {{Representative cross-unit flow or consumption path}}

{{Start at an actual trigger, follow the contract through the participating units, and end at an observable result. For independent products, use separate short paths instead of inventing an interaction.}}

## Constraints and decisions

{{Repository-wide boundary, enforcement scope or documented intent, rationale and material exceptions. Explain where to make a change that spans units.}}

## Local detail

- `{{existing local guide or ADR}}` — {{specific question best answered there}}.
