---
description: Work the issue tracker – `publish` projects a PRD and its plan into a parent issue and one child issue per story, `triage` labels and routes incoming items toward implementation or a human decision, and `setup` writes the Issue Tracker document. Trigger on 'publish this plan to the tracker', 'triage the backlog', 'set up the issue tracker'.
argument-hint: "[--auto] (publish <plan.json | prd.md> [--dry-run] | triage [issue number(s) or tracker query] | setup)"
---

# Tracker

Work the project's issue tracker through its `Issue Tracker` document, one verb per run.

## Input

`$ARGUMENTS` opens with the verb, and `ARGUMENTS` is the rest minus flags. With no verb there, take the one the request's words name.

| Verb | `ARGUMENTS` | Read |
|---|---|---|
| **publish** | a `plan.json` or `prd.md` | § 2a below |
| **triage** | issue number(s) or a tracker query; empty triages the untriaged backlog | [`triage.md`](references/triage.md), [`agent-brief.md`](references/agent-brief.md) |
| **setup** | none | § 2c below |

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Executable config.** The `Issue Tracker` document is security-critical, because its table values run as commands. Each value is a single direct command invocation (an executable, fixed arguments, `<placeholders>`) with no pipes, shell operators, command substitution, or piping to an interpreter. Review changes to it as code.
- **Complete mapping first.** Before a verb's first tracker call, reads included, stop on any operation it needs that the Operation Table leaves unmapped, so a multi-issue write never strands partial state.
- **Durability rule.** What you write into a tracker body or comment outlives the branch that prompted it. Name interfaces (types, signatures, commands) and behavior, never file paths, line numbers, commits, or code snippets. A snippet that itself encodes a settled decision (schema, state machine, type) may be inlined, trimmed to the decision-carrying part.
- **Argv-safe.** Every title, body, and issue number is data: pass the title, the body file, and the issue number as distinct argv elements (or structured MCP fields), never as interpolated shell source. An operation-table backend keeps the same argument boundary, and a mapping that only offers a shell template is unresolved executable config: stop before the first external call. On GitHub these operations map to:
  - `fetch issue` – `gh issue view <N> --json title,body,labels,state,comments`
  - `create issue` – `gh issue create --title <title> --body-file <body-file>`
  - `edit body` – `gh issue edit <N> --body-file <body-file>`
  - `comment` – `gh issue comment <N> --body-file <body-file>`
  - `fetch links` – `gh issue view <N> --json parent,blockedBy`
  - `set parent` – `gh issue edit <N> --parent <M>`
  - `add blocked-by` – `gh issue edit <N> --add-blocked-by <M>`
  - `add label` – `gh issue edit <N> --add-label <label>`; where it fails on a label the repo lacks, run `gh label create <label>` and retry, never with `--force`, which repaints an existing label's color and description

## Workflow

### 1. Tracker resolution

Before `publish` or `triage` runs any tracker operation, resolve the `Issue Tracker` document (**Project Document Index**; default `docs/ISSUE-TRACKER.md`) by its `Backend:` line:

- `GitHub` takes the built-in `gh` flows.
- `none` declares no tracker: end on one line saying so, naming the `Backend:` line.
- Another backend substitutes every operation from its **Operation Table**. A value naming an MCP tool is invoked the same way.
- An unparseable `Backend:` line takes `setup`.
- An absent document takes the `gh` default where the repository has a GitHub remote, and `setup` where it has none, since there is nothing to read.

Taking `setup` means offering it, and an unattended run stops as step 2c says. On acceptance, run it, then resolve against the document it wrote.

**Gate**: the backend is known and every operation the verb needs is mapped.

### 2a. Publish

The bundle is agent truth, and the tracker is its human projection. `publish` never writes `plan.json`, and sync is one way: a PM reprioritizing in the tracker is a re-plan.
A `prd.md` target writes only the parent PRD and its label, even beside a `plan.json`, and preserves any verified checklist.

**Operations used**: `fetch issue`, `list issues`, `create issue`, `edit body`, `add label` where it is mapped, and, where `fetch links` is mapped, it and whichever of `set parent` and `add blocked-by` are.

#### The issues

Each body's projection starts at `<!-- andthen-projection <source> -->` on a parent and `<!-- andthen-projection <id> <source> -->` on a child.
The source is the repo-relative PRD path, else the plan path, except for a restored PRD.
Keep the text above the line and append the projection to an unmarked body.

- **The parent** takes the PRD heading, else `Plan: <plan directory name>`.
  Project the PRD, replacing cited paths with what they describe.
  For a `plan.json` target, append a `## Stories` checklist, one `- [ ] <id> <ref> – <name>` per story, checked for `done` or `skipped`.
  Use `#<number>` or the tracker key (e.g. `ENG-123`).
  With no PRD, write only the checklist.
- **A child** per story is titled `<plan directory name> <id> - <name>`, because story ids restart in every plan. Below the line go the story's scope, then its FIS's Intent, Expected Outcomes, and Acceptance Scenarios without their Proof lines.
  Then come `Blocked by:` its dependencies' issues, and once the story is done `Verified:` with its `verified.summary`.
- **The `prd` label** marks the issue whose body holds the PRD.
  Resolve it through the Label Role Mapping, `prd` where it has no row, read the issue's labels with `fetch issue`, and add it only where missing.
- **A closed issue is the shipped record**, so never edit or label one. A found issue keeps its title, because `publish` has no retitle operation.
- **Tracker links** make each child a sub-issue of the parent and blocked by each dependency's issue, through the tracker's own relationships, because boards and filters read those and never a body.
  Read a child's links with `fetch links`, and add only what it lacks, never removing or replacing one, because a person may have linked it in the tracker and GitHub's `--parent` replaces an existing parent.
  Write none for a child whose links could not be read, and none that touches a closed issue.
- **A publish keeps another branch's finished and dropped stories.** A story the checklist checks stays checked, because another branch's copy of `plan.json` finished it; while this copy has not, leave that story's child as it is. An entry for a story the plan no longer has stays too, and the preview and Output name its open child to close. A re-plan numbers new stories after the highest old ID, so an old entry never names a new story.

#### Find them

**Import a PRD** only where the fetched parent's projection contains one, excluding the terminal Stories checklist.
For a project issue, set the local `> **Tracker projection**: <full issue URL> | <source>` from the fetch, ignoring any such header in the issue.
At publication require that exact parent marker on the named project issue, even if closed.
Use the source as identity only and omit the header from the projection.

For a restored PRD use its verified open parent, else search by exact marker.
Otherwise the open issue named as `> **Source**:` or parent in the PRD header is the parent, even unmarked.
If none is open, try plan `sourceRefs`, then exact marker search.
Limit all candidates to the configured tracker and project.
Stop at a conflicting marker on an open candidate, without trying another parent.
With none open, plan a new parent and link any closed candidate above the marker.
Use only a terminal Stories checklist in the matching parent projection.
Fetch each referenced issue, including closed ones, and verify a one-to-one mapping by its exact child marker for the story and source.
Stop before writes if any entry is unverifiable, including when preserving the checklist on a PRD-only publish.
For unlisted children, search for open issues by their markers to recover interrupted publishes.
Two open candidates at one step stop the run, naming both.

**Called from `ship`**: on `ship` preview and send, use its plan context to recheck the supplied open parent or proposed creation.
Fail before writes on a conflicting projection or changed parent selection, publication status, or previewed child identities.
A `ship` PRD-only publish requires a confirmed unpublished plan.
A whole-plan refresh from `ship` requires a verified nonempty checklist and existing children for all stories.
If any child is missing, give the explicit `tracker publish <plan.json>` command and stop before writes.

On GitHub, `list issues` for a line is `gh issue list --state all --json number,state,body --search` with one argument, `"<line text>" in:body`: the text inside the comment markers, quoted as one phrase, because unquoted its words match unrelated issues. Only a hit whose body holds the exact line counts.

#### Preview and send

Preview new issues, edits below each marker, and link and label additions.
Ask once before writing unless the caller got approval for this preview.
An edit worth keeping goes into its source first: `prd.md` through the `andthen:clarify` skill, or the story's FIS.
Reject bodies over the tracker's limit (GitHub: 65,536 characters) at preview and send, because the issue can become the PRD's only copy.

Re-read tracker state and recompute changes before writing.
If changes differ from preview, stop with the command to preview again.
Keep the freshly read text above each marker.

On preview and success, return the parent, story-to-child mapping and issue states to the caller.
Preview also returns before-and-after changes and any proposed parent's title.
`--dry-run` stops after preview without writing.

Send bodies as UTF-8 files from `.agent_temp/tracker-bodies/`. Create only missing issues, parent first, then children in plan order, adding each to its checklist immediately. Fill missing issue references before sending remaining updates. Add links and labels last; report each failure and continue.

**Gate**: every issue created, updated, or found unchanged, and each tracker link and label added or reported, or the user's no; under `--dry-run`, the preview printed.

### 2b. Triage

Follow `triage.md`.

### 2c. Setup

Ask which backend the tracker uses, for any backend but GitHub the command each operation maps to, and whether a feature's requirements record lives in the repo or the tracker. An unattended run writes nothing and stops on `BLOCKED:` naming `setup` and the `Backend:` line to set.

- **An existing document** is edited in place, with no template loaded: set its `Backend:` and `Record:` lines and the operations the answer maps.
- **A new document** – delegate creation to keep the templates out of this session.
  - Start each subagent with no inherited conversation history.
  - Use `worker` if installed, else a generic subagent on the session's model and effort.
  - Have it invoke the `andthen:init` skill with `seed Issue Tracker`, the chosen backend and the record's home.

**Gate**: the document carries a parseable `Backend:` line and every operation the chosen backend needs.

## Output

`publish` reports, by number or key:

- each issue it created, updated, found unchanged, or left closed;
- the open child of a dropped story, for the user to close;
- in one line, the tracker links and label it added and each it could not, with the reason;
- in an unattended run, what each update replaced.
