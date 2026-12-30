# Large-Diff Fan-Out

Partition-based subagent fan-out for the `code` and `gap` lenses when the diff is too large for one reviewer's working context.


## Partition Strategy

Target **2–5 partitions** of roughly equal change weight – below 2, the partition is the whole diff, so run the single lens pass. First applicable strategy:

1. **By vertical slice** (preferred) – a feature- or concern-shaped group of files that together implement one demoable change end-to-end.
   Take the slices from the first signal that resolves: active FIS Task IDs, Plan Story IDs, commits with distinct coherent messages, FIS Work Areas, then files sharing a concept or import cluster.
2. **By package/module** (fallback) – when no slice signal resolves or the change is a uniform sweep: one partition per touched top-level package.
3. **By language** (last resort) – when the diff mixes languages with disjoint review concerns and neither slice nor package partitioning produces useful groups.

Never partition by architectural layer (`api/`, `domain/`, `infra/`, `tests/`): horizontal slicing hides cross-layer invariants, such as a deletion whose caller lives one layer up, between partitions.
A diff whose only natural shape is layered falls back to package partitioning.


## Execution

1. Dispatch the partition passes as one flat parallel batch without inherited conversation, each prompt carrying its own file list and slice of the coverage plan, so a pass never re-detects scope.
   Its matrix rows carry its own evidence, never orchestrator back-fill.
   A concern reaching past the list returns as a lead for the boundary pass, never a finding it reviews there.
2. After every partition returns, a **boundary pass** attacks what no partition owns: `refactor-invariants.md` checks 1 (deletion completeness), 2 (resolve-once, consume-many), and 6 (parameter threading) across partition boundaries, and contradictions between partitions (slice A passes a surface slice B flags).
   Its findings tag `reviewer: Boundary Pass`, `scope_relation: primary`, `source_partition: boundary`.
3. Merge every partition's findings with the boundary pass's into one set deduplicated by defect, keeping the strongest framing, in the report's one `## Findings` section.
   The `reviewer` field keeps the boundary pass identifiable.


## Reporting

Two lines in the Executive Summary when fan-out ran, so the user can audit the split:

```markdown
Partition strategy: <vertical-slice | package | language>
Partition map: <slice-name>(<n> files), <slice-name>(<n> files), …
```
