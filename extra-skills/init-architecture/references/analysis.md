# Trace the repository before writing

Use this guide for complex or unfamiliar layouts. Choose the relevant rows; don't run every investigation against every project.

## Build a first map

1. Identify deliverables from package exports, build targets, application bootstraps, workflows, distribution instructions and consumed artifacts. Distinguish application code from examples, fixtures, caches and tooling.
2. Start at the surface a consumer actually uses. Follow a concrete operation until reaching an observable result, external interface or evidence gap. Check registration and configuration, not just definitions.
3. Work back from the output or state change. Which component owns it? Which upstream callers can trigger it? Trace the contract across a handoff, including an alternate branch only when it changes the boundary.
4. Check for orthogonal concerns such as lifecycle, shared identity, compatibility, schema generation or resource isolation. Include one only if it changes how multiple parts fit together.

## Choose a trace by repository shape

| Shape | Start here | Follow to | Check before claiming |
| --- | --- | --- | --- |
| Library or SDK | Export map or public entry point | Public call → implementation → return value or adapter | Public surface vs internal helpers; optional integrations vs required dependencies. |
| CLI or batch job | Executable binding, command dispatch or scheduler | Arguments, stdin or input artifact → processing → output or side effect | Which layer owns I/O; one-shot vs persistent process. |
| Service or API | Bootstrap and registered route | Request → coordinator → owned state or external call → response | Actual routing and middleware scope; acceptance vs completed work. |
| UI, SSR or hybrid | Route, server loader, view or client entry | Data source → render → hydration or interaction | Where code executes. Templates are not proof of a separate client. |
| Worker or pipeline | Subscription, trigger or input schema | Producer → transport → handler → sink or acknowledgment | Match the message contract. Separate configured retry from guaranteed delivery. |
| Infrastructure or deployment | Composition root or invoking workflow | Declared input → plan or build → target resources | Desired state vs live state; module definitions vs instantiated resources. |
| Configuration, docs or skills collection | Distribution instructions or loader | Source of truth → selection, sync or publication → consuming tool | Direction of sync, overrides and exclusions. Don't invent an application runtime. |
| Workspace or product suite | Workspace graph and release targets | Product entry points → shared contracts → independent outputs | Build edges vs runtime calls. Identify genuinely independent units. |

## Limit depth without hiding gaps

For a large tree, map the top-level units first. Sample representative implementations of repeated patterns and inspect important exceptions. Check both ends of shared contracts before generalizing across products. Stop digging when the map explains who owns a change, how work reaches that owner and which constraints a contributor must respect. If access or scale leaves a material boundary unverified, narrow the claim or state the gap.
