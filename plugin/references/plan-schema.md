# The Plan Schema

`plan.json` is authoritative plan-bundle state: durable intent, dependency edges, and minimal resumable execution state. It and its FIS files are scoped to the plan's branch.

**Shipping.** The plan's branch is ready only when all hold:

- Every story is `done` or `skipped` (cut from scope).
- Every binding condition for completion is satisfied.
- Plan-level review of completed work leaves no CRITICAL or HIGH finding open.
  A `DEFERRED` finding is still open, because a deferral names a blocker and does not accept the risk.
- The integrated revision has no load-bearing check failing or lacking evidence of a pass.
- Where the plan requires independent review, that review covers the final patch, including the callers the patch affects and open findings.

**Machine form.** `plan.schema.json` (JSON Schema draft 2020-12) owns the shape invariants. The skill that authors a plan checks its candidate by reading it against the schema before writing.

## Document Shape

```json
{
  "schemaVersion": "2",
  "prd": "docs/prd.md",
  "overview": { "summary": "Dependency-ordered delivery of the requested capability." },
  "sharedDecisions": [],
  "bindingConstraints": [],
  "stories": [
    {
      "id": "S01",
      "name": "Foundation",
      "dependsOn": [],
      "status": "pending",
      "fis": "s01-foundation.md",
      "completedTaskIds": [],
      "scope": "Establish the shared contract.",
      "sourceRefs": ["docs/prd.md#fr1-foundation"],
      "provenance": null,
      "assetRefs": [],
      "sequencing": null
    }
  ]
}
```

A story `id` is unique within the plan; JSON Schema cannot state it.

The fields whose *meaning* prose has to state:

| Field | Contract |
|---|---|
| `prd` | Project-root-relative path of the `prd.md` or requirements file the plan came from (a PRD copied from a tracker item too), else `null`: a description, an intent doc, a bare tracker item. |
| `fis` | Canonical `sNN-<slug>.md` basename beside the plan, or `null`; `done` requires a non-null FIS. |
| `completedTaskIds` | Unique task IDs naming tasks of the FIS `fis` points at: empty while `fis` is `null`, and cleared when that pointer changes. |
| `verified` | `{at, summary}`, written with `done` and never without it; `at` a UTC ISO-8601 minute. |
| `provenance` | Why no `sourceRefs` entry covers the story, or `null`. |
| `sequencing` | Why the story sits where it does, for the FIS author and a reader, or `null`. It orders nothing. |
| `shipped` | Top-level `{at, pr}`, written by `ship` when a ready plan's bundle stays, kept or untracked: `at` a UTC ISO-8601 minute, `pr` the PR's URL or `null`. A plan carrying it is a shipped record. |

## FIS identity

A plan story's FIS sits beside the plan as `s{NN}-{name}.md` (`s01-user-auth.md`):

- `NN` is the zero-padded story number (`01`, never `1`);
- `{name}` is a kebab-case slug of the story name – lowercase, alphanumerics and ASCII hyphen, whitespace collapsed, no leading or trailing hyphen.

A pointer is accepted only in that exact form, derived from the story ID and name, with no directory component, and resolving to a regular file.

The FIS records its plan and story between its H1 and `## Feature Overview and Goal`:

```
**Plan**: <project-root-relative-posix-path-to-plan.json>
**Story-ID**: <ID>
```

The path is project-root-relative POSIX, with no leading `./` or trailing slash, never resolved from a working directory.
The **project root** is the nearest directory above the plan bundle whose instruction file holds the Project Document Index, else the git root.
`Story-ID` is uppercase `S` plus two digits (`S03`).

## State writers

`andthen:plan` owns durable planning fields and `fis`: it initializes new stories to `pending`, `fis: null`, and `completedTaskIds: []`, and sets `fis` when it writes the story's FIS.

Runtime state is `status`, `verified`, and `completedTaskIds`. **The session executing a story writes its row** – a direct `andthen:exec-plan` story run, or the dispatched story run of a plan run. A plan run writes only under `--worktree`: the batch's rows as `in-progress`, committed before the batch branches, while no story worktree exists yet. Authoring keeps one writer: the `andthen:plan` breakdown session writes the plan, and its story subagents report and never write it. Never put two writers on one copy of the file at once: racing writers lose a row.

Statuses: `pending` until execution starts, with `fis` recording whether the FIS exists; `in-progress` once execution starts, and still after a failure, which lives in the run report; `done`, written with `verified`; `skipped`, set only by hand. `done` and `skipped` are terminal for execution.

## Execution semantics

A story is dependency-ready when it is `pending` with a FIS, or `in-progress`, and every `dependsOn` story is `done`. A `skipped` dependency blocks its dependents, since it was never built and their FIS presumes its code.

An older plan runs as it stands: `spec-ready` and `blocked` read as `pending`, and a field this schema lacks, such as `owner`, is ignored. A story with any other status stays unstarted, and the run report names it.

`verified.summary` is one line quoted from executed output: the proof command, its exit status, and the runner's own result line (`{cmd} -> exit=0, Ran 4 tests, OK`). An exit code alone records that something ran, not what it found, and "looks right" is never a verification.

## Story revision

Choose the `andthen:plan` skill's input:

- Changes confined to existing pending stories – read the first FIS needing revision and use `"story <id> of <plan.json> – <change and retained obligations>. Revise its FIS."`
- Stories added or removed, or started work changed – use the active plan's directory.

For a new story list, read the plan and every retained story's brief and FIS, including completed stories whose behavior must hold.
Pass the current governing source, the full revised scope of work not yet started, destination and applicable shared decisions and checks.

Include in the request what the planner cannot recover from its inputs:

- the Description and Interpretation of each applicable Discovered Requirement, in full
- retained requirements and proof obligations, including the assertions and any bound test selectors
- what to test again.

## Story prerequisites

A **required sign-off** is an approval a named person must give before a story starts.
A **whole-plan build the user ordered** is the user's order to build every story without a yes between them.

During planning, record required sign-offs and requested stops in `sharedDecisions`, even for one story.
Use `title` for the sign-off, `description` for who must confirm what with which evidence, and `stories` for the affected IDs.
For a sign-off between two stories, make the later story depend on the earlier one with `dependsOn`, and list the later story in the entry's `stories`.

When you present the plan, and whenever a run finds an answer or sign-off missing, name who owes what before which action.
Before you offer, start or resume a story, and before you change its row's status, run its tests or edit a file, check its prerequisites:

- Collect the story's binding conditions: the plan's `sharedDecisions` entries for it, `bindingConstraints`, and the FIS's sources.
  A cited file or heading may have moved, so search for the clause before you treat a source as missing.
- Read Open Questions in the plan's `prd` and in each governing PRD the story cites.
  Route the answer of a person or team named by `For:`, even a partial one, through the `andthen:clarify` skill into that PRD.
  Block each story whose requirement awaits that answer until the answer is in the PRD.
- Check each required sign-off `sharedDecisions` sets for this story against current evidence from the person it names.
  Accept explicit confirmation where no source is prescribed.
  Scheduling a sign-off, a run request and `--auto` grant no sign-off.
- If evidence is missing, or a binding condition is missing or disputed, withhold the command and the work it affects, dependents included.
  Report `Next: blocked –` (unattended `BLOCKED:`) with the missing input, its owner, the evidence to inspect and what waits.
  Continue the other stories the user ordered that the missing input does not affect and that depend on no withheld story.

For each next step the user's order allows:

- Default to offering one dependency-ready FIS at a time without asking how to run.
  A suggestion to read a result imposes no stop.
  At an explicit reading pause, show the story result and wait without a command.
  A new "continue" after that result releases only the next eligible story and keeps the pause.
- For a whole-plan build the user ordered, give one command on the plan directory, which ends the build after the full-tier checks on the combined revision.
  Stop there unless the order includes independent review.
- Where the user ordered the next step to start without another yes, start it in a fresh session if the host can.
  In every other case, including a host that cannot start one, print one paste-ready `Next (fresh session):` command for each next step the order allows.
  Keep the path and its handoff context together in one code block, or in one subagent prompt.
  The **handoff context** is:

  - goal, source, answers, limits, stopping point, and remaining work and checks
  - absolute target and working root, branch and revision, uncommitted changes, and each check result with the revision or uncommitted changes it ran on
  - each current approval: who gave which sign-off for which stories, or where the receiver can read it.

  The session that receives this context verifies it before writing and stops on mismatch.

## Canonical serialization

- UTF-8 JSON, two-space indentation, one trailing newline.
- Keys in the example's order, `verified` after `completedTaskIds`.
- Preserve story and dependency source order, and completed tasks in the FIS's declared order.
- Path-valued fields are project-root-relative POSIX strings; no absolute paths, backslashes, dot/dot-dot components, or containment escapes. A `sourceRefs` entry is such a path with an optional `#anchor`, or – for a tracker-sourced plan – the item's URL.
