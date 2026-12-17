# The Plan Schema

`plan.json` is authoritative plan-bundle state: durable intent, dependency edges, and minimal resumable execution state. It and its FIS files are scoped to the plan's branch.

**Shipping.** The plan’s branch is ready only when all hold:

- Every story is `done` or `skipped` (cut from scope).
- Binding conditions for completion are satisfied.
- Plan-level review of completed work leaves no CRITICAL or HIGH open, including `DEFERRED`.
- The integrated revision has no load-bearing check failing or lacking evidence of a pass.
- Required independent coverage holds through the final patch, including affected callers, open findings and outstanding probes.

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

## Story revision

Choose the `andthen:plan` skill's input:

- Changes confined to existing pending stories – read the first FIS needing revision and use `"story <id> of <plan.json> – <change and retained obligations>. Revise its FIS."`
- Stories added or removed before execution starts – use the active plan’s directory.
- Superseded plan awaiting replacement – use its vacated directory and name the highest prior ID.
  Exclude unchanged completed work from implementation, keeping any changes and regression checks.

For either new story list, read the plan and every retained story’s brief and FIS, including completed stories whose behavior must hold.
Use the preserved bundle only as evidence for its replacement.
Pass the current governing source, full revised scope, destination and applicable shared decisions and checks.

Include in the request what the planner cannot recover from its inputs:

- the Description and Interpretation of each applicable Discovered Requirement, in full
- retained requirements and proof obligations, including the assertions and any bound test selectors
- what to test again.

## Story prerequisites

During planning record mandatory checks and requested stops in `sharedDecisions`, even for one story.
Use `title` for the check, `description` for who must confirm what with which evidence, and `stories` for affected IDs.
Order checks between stories with `dependsOn` and gate the later story.

At plan presentation and on discovery, name who owes what before which action.
Before offering, launching or resuming, including before status, tests or edits:

- Resolve the story's applicable binding inputs from the plan and FIS, including `bindingConstraints`.
  Look for the same governing clause at its current path or anchor before treating it as missing.
  Under `--worktree`, check availability to the executor before batch writes, using the committed snapshot for a new copy or the preserved copy on resume.
- Read Open Questions in the plan’s `prd` and each governing PRD the story cites.
  Route even partial answers for a person or team named by `For:` through the `andthen:clarify` skill on that source.
  Block affected stories until their answers reach the source.
- Check every applicable condition against current evidence for that person, action, plan, story and sample.
  Accept explicit confirmation where no source is prescribed.
  A recorded condition, scheduling, a run request and `--auto` grant no sign-off.
- If evidence is missing or a binding premise is missing or disputed, withhold the affected command and work, including dependents.
  Report `Next: blocked –` (unattended `BLOCKED:`) with missing input, owner, evidence to inspect and what waits.
  Continue independent authorized work.

On interruption or in another checkout, before routing or writing, match the active plan path, `prd` and FIS headers against `git worktree list`, branch history and surviving edits.
Establish root, branch, tip, original mode, stopped writer and outstanding proofs.
Recover the user's order and still-applicable approvals from matching evidence.
Restored context or a suggested next step grants no additional authority.
Leave active or foreign copies untouched.
Resolve uncertainty before acting, asking only for missing facts.
Return separate copies to the original `--worktree` coordinator, even from a direct FIS.
A dispatched executor stays in its assigned copy.

For each authorized transition:

- Default to offering one dependency-ready FIS at a time without asking how to run.
  A reading suggestion changes nothing.
  At an explicit reading pause, show the story result and wait without a command.
  A new “continue” after that result releases only the next eligible story and keeps the pause.
- For a whole build use the plan directory through integrated verification.
  Stop there unless the order includes independent review.
- Start delegated steps in fresh sessions where supported, otherwise give one transferable `Next (fresh session):` invocation per allowed transition.
  Keep target and context together inside one code span for copying, or one dispatch.

  - goal, source, answers, limits, stopping point and remaining work and checks
  - absolute target and working root, branch and revision, uncommitted changes, and check results naming the changes they covered
  - current approvals naming person, check and scope or an accessible evidence source.

  Verify these on receipt before acting.

## Canonical serialization

- UTF-8 JSON, two-space indentation, one trailing newline.
- Keys in the example's order, `verified` after `completedTaskIds`.
- Preserve story and dependency source order, and completed tasks in the FIS's declared order.
- Path-valued fields are project-root-relative POSIX strings; no absolute paths, backslashes, dot/dot-dot components, or containment escapes. A `sourceRefs` entry is such a path with an optional `#anchor`, or – for a tracker-sourced plan – the item's URL.
