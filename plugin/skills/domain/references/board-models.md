# Board Model Schema (`event-storm`)

The typed board the `andthen:domain` skill emits in `--mode event-storming`: stickies on a timeline, the flows between them, and the candidates the level harvests.
The committed board is the session's record, and the report is its write-up.

The board uses 2-space indent, schema-document key order, and POSIX repo-relative paths.

`event-storm.schema.json` beside this file (JSON Schema draft 2020-12) is the shape contract; this reference carries the semantics no schema can state.

## `event-storm`

```jsonc
{
  "schemaVersion": "1",
  "kind": "event-storm",
  "meta": {
    "project": "Acme Billing",
    "generatedBy": "andthen:domain",
    "date": "2026-08-12",                 // real date, YYYY-MM-DD
    "revision": "a1b2c3d",                // source's last commit, suffixed -dirty when the tree differs
    "level": "process-modeling",          // big-picture | process-modeling | design-level
    "scope": "Order fulfilment, checkout to delivery",   // one line
    "source": "docs/specs/fulfilment/prd.md"             // the PRD or intent path, or "brownfield"
  },
  "lanes": [                              // optional swimlanes, one per process or actor
    { "id": "checkout", "label": "Checkout", "order": 0 }
  ],
  "stickies": [
    { "id": "place-order", "kind": "command", "label": "Place order", "lane": "checkout", "order": 0 },
    { "id": "order-placed", "kind": "event", "label": "Order placed", "lane": "checkout", "order": 1,
      "pivotal": true, "cluster": "ordering" },
    { "id": "who-cancels", "kind": "hotspot", "label": "Who may cancel after payment?",
      "attachedTo": "order-placed", "lane": "checkout", "order": 2 }
  ],
  "flows": [
    { "from": "place-order", "to": "order-placed", "kind": "emits" }
  ],
  "candidates": [
    { "id": "ordering", "kind": "workflow-boundary", "label": "Ordering",
      "rationale": "Everything before payment is one conversation.", "members": ["order-placed"] }
  ]
}
```

What the schema does not say:

- `meta.scope` is the report's scope.
- `label`, `root`, `entities` and `valueObjects` are verbatim domain terms.
- `stickies[].order` is a column every lane shares, and a `pivotal` event cuts every lane at its column.
- `attachedTo` names the sticky the question hangs on, and `cluster` the candidate the sticky belongs to.
- `flows` carry the command → aggregate → event → policy chains of Process Modeling and Design Level.
  An aggregate's commands are `triggers` flows into its sticky, and its events `emits` flows out of it.
- `members` are sticky ids, and `invariants` the rules that force them into one transaction.
- `root` is the entity commands enter through, `entities` the other entities, and `valueObjects` the values held.

**The level bounds the board.** Big Picture carries events, actors, external systems, and hotspots and harvests `subdomain` candidates; Process Modeling adds commands, policies, and read models and harvests `workflow-boundary`; Design Level adds aggregates and harvests `aggregate`.
A sticky or candidate outside its level is a validation error.

**Cross-field invariants.** Ids unique per collection; `lane`, `attachedTo`, `cluster`, `flows[].from`/`to`, and `members` resolve; `order` unique within a lane (stickies without a lane form their own); `pivotal` only on events; `attachedTo` only on hotspots; `invariants`, `root`, `entities`, and `valueObjects` only on aggregates.

## Persistence

The board is never hand-edited.
