# Architecture

{{What the system delivers, who invokes it and which responsibilities belong to external systems.}}

## Code map

| Responsibility | Where to start | Owns | Depends on |
| --- | --- | --- | --- |
| {{Component}} | `{{path}}` · `{{entry symbol}}` | {{Concept, contract or state}} | {{Other component and purpose of the dependency}} |

## Runtime boundaries

{{Name verified integration contracts. Include process placement only where launch or deployment wiring proves it. If that wiring is missing, omit placement or identify the gap; language differences and injected parameters are insufficient.}}

{{Optional diagram: state the view and label each relationship.}}

## Key flows

### {{Operation or event}}

1. {{Trigger and entry point}}.
2. {{Handoff and contract; identify any asynchronous boundary}}.
3. {{Who changes state or returns a result; what the caller knows at acknowledgment and how, if at all, it can observe completion}}.

{{Include a failure or recovery path only when it changes the architecture a contributor must understand.}}

## Invariants and decisions

- **{{Constraint}}.** {{Affected components and enforcement or policy source, with path.}}
- **{{Decision}}.** {{Documented reason and consequence for changes}} (`{{decision record}}`).

## {{Cross-cutting concern}}

{{Where the mechanism is defined, which components share it, and what boundary or exception matters. Point to detail rather than repeating it.}}
