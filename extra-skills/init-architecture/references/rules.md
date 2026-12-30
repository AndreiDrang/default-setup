# Evidence and writing rules

## Match evidence to the claim

Different claims need different kinds of proof. For a disputed claim, keep a short working note: **claim | supporting path or symbol | counterexample | wording**. Don't publish the notes.

| Claim | Check | Common overstatement |
| --- | --- | --- |
| This is an entry point | Executable declaration, export map, router registration, job binding, invoking workflow or consumer | A file named `main` must run. |
| A depends on B | Reachable import, public interface, build edge or registration; distinguish test-only and optional dependencies | A package declaration proves a runtime call. |
| A sends work to B | Producer, transport or interface and receiving handler. Match the event, route or contract across the handoff. | Publishing an event proves a particular consumer processed it. |
| A field is required | Schema, explicit validation or documented contract covering this path | Reading or forwarding a field proves it is mandatory. Describe the read, not an unverified requirement. |
| A owns state | Write path, lifecycle, migration or schema authority. Separate readers, writers, caches and sources of truth. | Every reader owns the data. |
| A runs separately | Process bootstrap, deployment unit, job definition or runtime configuration within the stated scope | Separate directories mean separate services; a dev container proves production topology. |
| A must not depend on B | Scoped visibility, build restriction, active lint rule, architecture test or explicit written policy | No current import means an enforced ban. |
| This is why the design exists | Decision record, explanatory comment, human-authored map or design document that states the reason | A plausible benefit was the authors' intent. |

Don't claim production behavior from sample configuration. Distinguish supported variants from selected defaults. When a plugin, injected dependency or external consumer is opaque, stop at the visible interface. Separate registration functions, directories or programming languages don't prove process isolation, absence of shared state or a particular deployment. Runtimes can be embedded. Names like `bus` in two signatures don't establish a common transport, an intended integration or the only possible crossing.

## Calibrate the language

- **Observed:** state facts directly, e.g. “`cli/` calls `core.parse`.” No evidence labels on every sentence.
- **Enforced:** name the mechanism and scope, e.g. “`tests/layers.py` rejects direct imports of `ui/` from `domain/`.” Don't claim CI runs the test unless the workflow proves it. A direct-import check may not cover transitive dependencies.
- **Policy:** “`docs/adr/04.md` requires adapters to use the public API.” Identify exceptions. Don't imply automatic enforcement.
- **Pattern:** “The built-in adapters use the public API.” Limit the statement to what was inspected; don't silently turn it into a universal rule.
- **Inferred:** reserve `Inferred:` for a material interpretation with specific supporting evidence. If the evidence is just a name or convention, leave it out.
- **Unknown:** use `Unknown:` for a consequential gap, e.g. “The publisher is visible here; the consumer's retry policy is not.” Don't fill gaps with framework defaults.

## Make each view unambiguous

- Use repository-relative paths and stable, searchable names. Place the anchor beside the claim; a code-map row can support several nearby sentences. Avoid line numbers, local paths, volatile version lists and exhaustive file trees.
- Keep source dependencies, runtime interactions and deployment topology distinct. Use names consistently across the map, flow and diagram. Mark external systems explicitly.
- Title each diagram with its scope and view. Label arrows with verbs and the relevant contract or protocol when known. `worker --imports--> schema` is not the same view as `api --publishes Job--> queue`. Avoid unlabeled `A ↔ B`.
- Use plain text when rendering support is unclear. Match an existing diagram convention when possible. Explain non-obvious notation. Never rely on color alone.
- For asynchronous paths distinguish acceptance, processing, storage and delivery. Follow what each caller waits for. A response after publication does **not** establish when processing finishes relative to receipt of the response. A fast worker may already have finished. Say “the response confirms acceptance; completion is unknown to the caller,” not “the result is not ready yet.” Don't infer delivery, retries, ordering or durability from a method name.
- Point to existing local guides for commands, endpoint lists, schemas, operations and decision history. Don't reproduce instructions, private payloads, access tokens or environment-specific identifiers.
