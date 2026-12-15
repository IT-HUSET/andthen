# The Plan Schema

`plan.json` is authoritative plan-bundle state: durable intent, dependency edges, and minimal resumable execution state. It and its FIS files are scoped to the plan's branch.

**Shipping.** The plan's branch is ready once every story is `done` or `skipped` (cut from scope), and its plan-level review over the `done` stories leaves no CRITICAL or HIGH finding open and no load-bearing check failing. A `DEFERRED` finding is still open: a deferral names a blocker, it does not accept the risk.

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

Runtime state is `status`, `verified`, and `completedTaskIds`. **The session executing a story writes its row** – a direct `andthen:exec-plan` story run, or the dispatched story run of a plan run. A plan run writes only under `--worktree`: the batch's rows as `in-progress`, committed before the batch branches, while no story copy exists yet. Authoring keeps one writer: the `andthen:plan` breakdown session writes the plan, and its story subagents report and never write it. Never put two writers on one copy of the file at once: racing writers lose a row.

Statuses: `pending` until execution starts, with `fis` recording whether the FIS exists; `in-progress` once execution starts, and still after a failure, which lives in the run report; `done`, written with `verified`; `skipped`, set only by hand. `done` and `skipped` are terminal for execution.

## Execution semantics

A story is dependency-ready when it is `pending` with a FIS, or `in-progress`, and every `dependsOn` story is `done`. A `skipped` dependency blocks its dependents, since it was never built and their FIS presumes its code.

An older plan runs as it stands: `spec-ready` and `blocked` read as `pending`, and a field this schema lacks, such as `owner`, is ignored. A story with any other status stays unstarted, and the run report names it.

`verified.summary` is one line quoted from executed output: the proof command, its exit status, and the runner's own result line (`{cmd} -> exit=0, Ran 4 tests, OK`). An exit code alone records that something ran, not what it found, and "looks right" is never a verification.

## Story prerequisites

When the source or a Preflight answer **requires** a person's check before a story, record it in `sharedDecisions`, even for one story.
Name the check in `title`, who must confirm what and any required evidence in `description`, and the affected IDs in `stories`.
For a check between stories, order them with `dependsOn` and require the check on the later story.
A suggestion to read a result imposes no stop.

Before offering or starting a story, including on resume, check both inputs.

- **PRD** – read Open Questions when the plan names a PRD.
  If a requirement this story needs still awaits a person or team named by `For:`, their answer must reach the PRD through the `andthen:clarify` skill first.
- **Manual checks** – for each check `sharedDecisions` requires of this story, verify the specified evidence.
  Where no source is prescribed, accept the person's explicit confirmation.
  Carry evidence visible only in this session into the handoff or dispatch.

Agreeing to schedule a check, asking to run and `--auto` never supply either.
For missing input replace the next command with `Next: blocked –` naming the story, person and what they must supply.
An unattended executor ends on `BLOCKED:` with the same details.

## Canonical serialization

- UTF-8 JSON, two-space indentation, one trailing newline.
- Keys in the example's order, `verified` after `completedTaskIds`.
- Preserve story and dependency source order, and completed tasks in the FIS's declared order.
- Path-valued fields are project-root-relative POSIX strings; no absolute paths, backslashes, dot/dot-dot components, or containment escapes. A `sourceRefs` entry is such a path with an optional `#anchor`, or – for a tracker-sourced plan – the item's URL.
