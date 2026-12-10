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
| **publish** | a `plan.json`, or a `prd.md` alone | § 2a below |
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

**Operations used**: `fetch issue`, `list issues`, `create issue`, `edit body`, `add label` where it is mapped, and, where `fetch links` is mapped, it and whichever of `set parent` and `add blocked-by` are.

#### The issues

Each body you write is projected from one hidden line down. On the parent the line is `<!-- andthen-projection <source> -->`, where `<source>` is the repo path of the PRD, else of the `plan.json`, kept as identity only. On a child it is `<!-- andthen-projection <id> <source> -->`, led by its story's id so the parent's line never matches it. Keep the text above the line, such as a source issue's original request, and put the line below the text of an issue that has none.

- **The parent** is titled by the PRD's heading, else `Plan: <plan directory name>`. Below the line goes the PRD, each file path it cites replaced by what the file is, then a `## Stories` checklist with one `- [ ] <id> <ref> – <name>` per story, `<ref>` the child's `#<number>`, or its key (`ENG-123`) on a tracker whose issue ids are keys, checked once the story is `done` or `skipped`. A plan without a PRD writes only the checklist. A `prd.md` alone writes only the PRD and keeps the checklist already there.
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

Find the first open parent by PRD header, plan `sourceRefs`, then exact marker search.
With none open, plan a new parent and link any closed candidate above the marker.
Use only a terminal Stories checklist in the matching parent projection.
Fetch each referenced issue, including closed ones, and verify a one-to-one mapping by its exact child marker for the story and source.
Stop before writes if any entry is unverifiable, including when preserving the checklist on a PRD-only publish.
For unlisted children, search for open issues by their markers to recover interrupted publishes.
Two open candidates at one step stop the run, naming both.

On `ship` preview and send, use its plan context to recheck the supplied open parent or proposed creation.
Fail before writes on a conflicting projection or changed parent selection, publication status, or previewed child identities.
A `ship` PRD-only publish requires a confirmed unpublished plan.
A whole-plan refresh from `ship` requires a verified nonempty checklist and existing children for all stories.
If any child is missing, give the explicit `tracker publish <plan.json>` command and stop before writes.

On GitHub, `list issues` for a line is `gh issue list --state all --json number,state,body --search` with one argument, `"<line text>" in:body`: the text inside the comment markers, quoted as one phrase, because unquoted its words match unrelated issues. Only a hit whose body holds the exact line counts.

#### Preview and send

Compare each composed body with the issue's text below its line. Show each issue to create, what each update changes, and the tracker links and label to add, and ask once before the first write, because an update replaces an edit made in the tracker since the last publish. An edit worth keeping goes into its source first: `prd.md` through the `andthen:clarify` skill, or the story's FIS. When the skill that invoked this run already showed this preview and got a yes, as the `andthen:ship` skill does, that answer is the ask.
A body over the tracker's limit (GitHub: 65,536 characters) stops the run at the preview, never shortened, because the issue can become the PRD's only copy.

Return the resolved parent and story-to-child mapping with issue states to the invoking skill on preview and success.
For a proposed parent creation, return its title instead of an issue ID.
`--dry-run` stops after preview without writing.
An unattended run skips the ask.

Write each body as a UTF-8 file under `.agent_temp/tracker-bodies/` and send it as the body file. Create the missing issues, parent first and stories in plan order, and add each child to the parent's checklist as soon as it exists. Then edit each body still missing an issue reference it names, and send the other updates.
Add the tracker links and the label last.
A link or label that fails is reported and stops nothing.

**Gate**: every issue created, updated, or found unchanged, and each tracker link and label added or reported, or the user's no; under `--dry-run`, the preview printed.

### 2b. Triage

Follow `triage.md`.

### 2c. Setup

Ask which backend the tracker uses, for any backend but GitHub the command each operation maps to, and whether a feature's requirements record lives in the repo or the tracker. An unattended run writes nothing and stops on `BLOCKED:` naming `setup` and the `Backend:` line to set.

- **An existing document** is edited in place, with no template loaded: set its `Backend:` and `Record:` lines and the operations the answer maps.
- **A new document** is seeded by a subagent – the installed `worker` role agent when available, else a generic inherited one – that invokes the `andthen:init` skill with `seed Issue Tracker`, the chosen backend, and the record's home, which keeps the templates out of this run's context.

**Gate**: the document carries a parseable `Backend:` line and every operation the chosen backend needs.

## Output

`publish` reports, by number or key:

- each issue it created, updated, found unchanged, or left closed;
- the open child of a dropped story, for the user to close;
- in one line, the tracker links and label it added and each it could not, with the reason;
- in an unattended run, what each update replaced.
