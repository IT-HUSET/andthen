# Architecture Model

`architecture-model.schema.json` defines the shape, required fields and allowed values.
Write `architecture-model.json` under `Models` (default `docs/models/`).

## Document shape

- `meta` names the project, generator (`andthen:describe`), real date and source revision.
  Keep an optional coverage summary to one line.
  Readers comparing commits strip the `-dirty` suffix and treat a dirty revision as stale.
- Give contexts and nodes display names.
  Give every context, and optionally each node, a one-sentence summary of its responsibility.
- Use `service` for a separate process, `entrypoint` for a process start (CLI, main or route table), `store` for runtime storage and `external` for an outside system contacted at runtime.
  Point an external node at its integration code or configuration.
  Importing a third-party library alone creates no node.
- Omit any metric you did not measure.
  Report each metric for the whole module, even when its `ref` names a file.
- Direct edges from source to target.
  A short label qualifies the relationship and weight expresses strength or call count (default 1).
- Each guided tour has a display title and ordered steps.
  Give each step a reason to stop there and exactly one non-null target, `nodeId` or `contextId`.

## Identity and references

Use kebab-case IDs unique within each collection.
Resolve every node's `contextId` to a context, edge endpoints to nodes and tour targets to their named collection.
A dangling reference is an error, never a silently dropped node or edge.

Point `nodes[].ref` at a real file or directory, optionally with a `#anchor`.
Use a repo-relative path without a leading slash, scheme, tilde or directory escape.
Group nodes only where a directory or manifest entry identifies exactly that group.
Consumers render the path as inert text.


## Evidence semantics

Derive nodes and edges from dependency tools or imports plus git change-coupling.
Without an import graph, use structured declarations in project documents and manifests.
Reserve judgment for clustering, naming, summaries and tours.
Use the indexed `Architecture` and `Domain Map` for clustering.
An Index entry still named `Context Map` is the `Domain Map`.

Every context and edge states where its claim came from, so a reader can weigh it:

| Value | Applies to | Claim |
|---|---|---|
| `imports` | edges | Tool-derived from an import/dependency scan or the ecosystem's dependency tooling. |
| `git-coupling` | edges | Tool-derived from co-change frequency in history. Real signal, weaker than a static reference. |
| `declared` | contexts, edges | Stated in project documentation – a Domain Map, ADR, or architecture doc. |
| `inferred` | contexts, edges | Agent judgment from reading the code. Honest guess, not a measurement. |

Evidence covers grouping and relationships.
Summaries may be reworded on regeneration.

## Persistence and precedence

The model is a committed projection of the code.
Regenerate it when stale.
Never hand-edit it.

Take each `bounded-context` ID and name from the Domain Map's Bounded Contexts section when present.
Otherwise mark the grouping by its evidence.
`layer`, `subsystem` and `external` contexts take no ID or name from the Domain Map, because they describe code structure, not strategic design.


## Altitude

Aim for 10–60 nodes at module or package level.
Past about 120 nodes, regroup at a higher level.
Collapse parallel relationships into one weighted edge and model a shared component's dependencies once.


## Formatting conventions

- **Indent**: 2 spaces; trailing newline at EOF.
- **Key order**: schema-document order within each object shape – diffs then reflect content, not ordering drift.
- **Paths**: POSIX separators, repo-relative.


## Validation

Before writing, check the candidate against the schema and these rules.
On failure, do not write the model.
List the violations and where to fix them.
