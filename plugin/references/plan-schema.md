# The Plan Schema

`plan.json` is authoritative plan-bundle state: durable intent, dependency edges, and minimal resumable execution state. It and its FIS files are scoped to the plan's branch.

**Shipping.** The plan's branch is ready only when all hold:

- Every story is `done` or `skipped` (cut from scope).
- Plan-level review of completed work leaves no CRITICAL or HIGH finding open.
  A `DEFERRED` finding is still open, because a deferral names a blocker and does not accept the risk.
- The integrated revision has no load-bearing check failing or lacking evidence of a pass.
- Where the plan requires independent review, that review covers the final patch, including the callers the patch affects and open findings.

**Machine form.** `plan.schema.json` (JSON Schema draft 2020-12) owns the shape invariants.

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

Runtime state is `status`, `verified`, and `completedTaskIds`.
Never put two writers on one copy of the file at once, because racing writers lose a row:

- **The session executing a story writes its row** – a direct `andthen:exec-plan` story run, or the dispatched story run of a plan run.
- A plan run writes only under `--worktree`: the batch's rows as `in-progress`, committed before the batch branches, while no story worktree exists yet.
- During authoring the `andthen:plan` breakdown session writes the plan, and its story subagents report and never write it.

Statuses: `pending` until execution starts, with `fis` recording whether the FIS exists; `in-progress` once execution starts, and still after a failure, which lives in the run report; `done`, written with `verified`; `skipped`, set only by hand. `done` and `skipped` are terminal for execution.

## Execution semantics

A story is dependency-ready when it is `pending` with a FIS, or `in-progress`, and every `dependsOn` story is `done`. A `skipped` dependency blocks its dependents, since it was never built and their FIS presumes its code.

An older plan runs as it stands: `spec-ready` and `blocked` read as `pending`, and a field this schema lacks, such as `owner`, is ignored. A story with any other status stays unstarted, and the run report names it.

`verified.summary` is one line quoted from executed output: the proof command, its exit status, and the runner's own result line (`{cmd} -> exit=0, Ran 4 tests, OK`).

## Story prerequisites

A **required sign-off** is an approval a named person must give before a story starts.
A **whole-plan build the user ordered** is the user's order to build every story without a yes between them.
A suggestion to read a result is no sign-off and imposes no stop.

During planning, record each required sign-off in `sharedDecisions`, even for one story: `title` for the sign-off, `description` for who must confirm what with which evidence, and `stories` for the affected IDs.
For a sign-off between two stories, make the later story depend on the earlier one with `dependsOn`, and list the later story in the entry's `stories`.

Before you offer, start or resume a story, and before you change its row's status, run its tests or edit a file, check that none of these is outstanding:

- **Answers** – an Open Question that a requirement of this story needs, in the plan's `prd` or a PRD the story cites, still awaiting a person or team named by `For:`.
  Their answer reaches that PRD through the `andthen:clarify` skill first.
- **Sign-offs** – each one `sharedDecisions` sets for the story, checked against current evidence from the person it names, or their explicit confirmation where no source is prescribed.
  Scheduling a sign-off, a run request and `--auto` grant none.

Where one is outstanding, print `Next: blocked –` (unattended `BLOCKED:`) in place of that story's command, naming the story, what is missing, who owes it and what waits.
Withhold that story and its dependents, and continue the other stories the user ordered.

Offer one dependency-ready FIS at a time, without asking how to run.
For a whole-plan build the user ordered, give one command on the plan directory.
That build ends after the full-tier checks on the combined revision, unless the order includes an independent review.

Print each next step as one paste-ready `Next (fresh session):` command.
Where the user ordered it to run without another yes and the host can start a fresh session, start it there instead.
Put the **handoff context** in the command's code block, or in the subagent prompt.
It is what the started session cannot read from the project files: the user's order and stopping point, each answer and approval given only in this conversation with who gave it, and the absolute working copy and branch, which that session checks before it writes.

## Story revision

Use the supplied revision request or prepare one:

- Changes confined to existing pending stories – read the first FIS needing revision and use `"story <id> of <plan.json> – <change and retained obligations>. Revise its FIS."`
- An `in-progress` story changed – its FIS is not revised. Resume it with the `andthen:exec-plan` skill on that FIS, carrying the change in the command unless the FIS already holds it as a Discovered Requirement.
- Stories added or removed, or a `done` story's work changed – use the active plan's directory.

For a new story list, read the plan and every retained story's brief and FIS, including completed stories whose behavior must hold.
Pass the current governing source, the full revised scope of work not yet started, destination and applicable shared decisions and checks.

Include in the request what the planner cannot recover from its inputs:

- the Description and Interpretation of each applicable Discovered Requirement, in full
- retained requirements and proof obligations, including the assertions and any bound test selectors
- what to test again.

For a PRD, apply the skill's comparison and design-first cases as for a PRD without an active plan.
Pass the complete revision request to the first match on that PRD, otherwise to the `andthen:plan` skill with any settled decisions.

## Canonical serialization

- UTF-8 JSON, two-space indentation, one trailing newline.
- Keys in the example's order, `verified` after `completedTaskIds`.
- Preserve story and dependency source order, and completed tasks in the FIS's declared order.
- Path-valued fields are project-root-relative POSIX strings; no absolute paths, backslashes, dot/dot-dot components, or containment escapes. A `sourceRefs` entry is such a path with an optional `#anchor`, or – for a tracker-sourced plan – the item's URL.
