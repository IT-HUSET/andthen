---
description: Ship the current branch – land the plan's FIS Implementation Observations worth keeping, delete or keep its bundle and design folders, commit, then push and open the pull request. Trigger on 'ship it', 'open the PR', 'close out the plan'.
argument-hint: "[--auto] [--no-push] [--output-dir <path>] [plan.json path] [notes for the pull request]"
---

# Ship

Close out the current branch and open its pull or merge request.
Draft the request before approved cleanup so intent and proof outlive the plan bundle.

## Input

`$ARGUMENTS` minus flags is optional: a `plan.json` path, and anything the pull request should target or say.

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.
- `--no-push` leaves the push and PR to the caller.
  Do everything else, including tracker writes and captures, and read [`pull-request-handoff.md`](references/pull-request-handoff.md).
- `--output-dir` sets the handoff folder, defaulting to `ship/` under `Agent Temp`.
- A branch with a plan bundle: read [`plan-schema.md`](../../references/plan-schema.md), whose § Shipping says when the plan is ready.

`Learnings`, `Decisions`, `Issue Tracker`, `Visual Validation`, `Wireframes`, `Mockups`, and `Agent Temp` are **Project Document Index** entries.
`Record:` is a line of the `Issue Tracker` document, `repo` without one.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Outside `--auto`, a ship request grants no publication approval.**
  Publish only what the user approves in step 5, including pushes to any remote.
  `--auto` authorizes refreshing a published plan's issues and publishing the PRD under `Record: tracker`.
  Unless `--no-push` applies, it also authorizes this run's push and PR with images.
- **Keep private data out of publications.**
  Exclude secrets and absolute home-folder paths from commit messages and PRs.
  If an outgoing commit exposes either, name the commit and source and stop. Never offer to publish it, even with approval. A later deletion leaves history intact.
  Keep `@name` inside code spans because the host notifies mentioned users.
- **Read [`verification-evidence.md`](../../references/verification-evidence.md) from What the report names through The commit rule.**
  Under `--auto` on a shared branch as defined there, start a feature branch before step 2 so the push can open a PR.
  Follow project convention, else use `<type>/<slug>`.
  Leave changes you cannot tie to the branch uncommitted because another session may own them.

## Workflow

### 1. Check for open work

Before writing, verify the target, actual working copy and branch against project rules and any handoff.
Stop on mismatch.
While a sign-off that the plan, the request or a handoff requires before publishing is missing, stop here too, even under `--auto`, and name it and who owes it (unattended `BLOCKED:`).

Choose the PR **base** in order.

1. The requested PR destination, never a branch merely named as the source in a handoff.
2. The base of this branch's open PR.
3. The project's written PR merge target.
4. The remote's default branch.

The **covered** stories are those whose `plan.json` rows the branch's own commits changed.
If the base lacks `plan.json`, cover every story in this plan.

Open work is:

- a covered story neither `done` nor `skipped`, unless every covered story is `pending`;
- once every story is `done` or `skipped`, on a pull request into the remote's default branch or a base with no `plan.json`, what else keeps the plan from ready under § Shipping;
- on any branch, an open CRITICAL or HIGH finding or outstanding required verification for the covered change.

Name the open work and ask once whether to ship anyway, recommending finishing first.
With open work unattended, end on `BLOCKED:` naming it.
The commit rule's feature-branch ask joins that question, or is the question when nothing is open.

**Gate**: any open-work or branch question answered.

### 2. Land the observations

Only for a ready plan bundle, read each FIS's `## Implementation Observations`.

- Write each trap as one `Learnings` bullet under its topic if the header note admits it.
- Recommend other observations worth keeping, leaving decisions and upstream edits to the user.
- For a design change absent from ADRs and `Decisions`, recommend a `Decisions` line or the `andthen:decide` skill if alternatives remain open.

**Gate**: every observation written, recommended, or judged not worth keeping.

### 3. Write the pull request

With a plan and a tracker that resolves without setup, resolve the plan's parent and checklist read-only under the `andthen:tracker` skill's Rules, Tracker resolution and Publish.
A verified nonempty checklist makes the plan **published**.
A conflicting parent projection or unverifiable checklist fails lookup.
On failure, skip tracker writes.

Follow the project's PR template or process.
Read [`pr-section.md`](references/pr-section.md) and fill both templates exactly.
Write for the merge decision, with Intent and outcomes through Pictures first in this order, then any per-story detail, then Ship summary.
Where supported, collapse story detail, including Acceptance Scenarios without Proof lines, in `<details>` with a blank line after `</summary>`.

- **Intent and outcomes.**
  - Use each FIS's Intent and Expected Outcomes, or the commits and request without a plan.
  - Trace each outcome to its source and FR anchor through `prd`, story `sourceRefs`, applicable constraints and any Required Context.
    Attribute each FR only to its defining source.

  Link the following issues for closure only in PRs into the remote's default branch.
  For other bases, name the issues to close manually in the step 5 preview and output.

  - Ready plan – its open parent or the parent previewed for creation.
  - Whole-plan refresh – also verified open children of covered `done` or `skipped` stories.
  - No plan – the tracker item cited in the request.

- **Proof** in prose and, for planned work, the outcome table.
  - Give each outcome's specific test or observation, result and checked revision from Implementation Observations or run records.
  - When only a suite total or legacy `verified.summary` supports an outcome, flag each unproven part as a gap.
  - Include the latest story `Reviewed:` and report verdict with scope and revision.
    For a report carrying `**Remediated**:`, say the verdict predates fixes because a FAIL alone suggests open findings.
- **Door and blast radius.**
  Name the one-way or two-way door, impact and any governing one-way ADR link.
  Where reverting the merge would not undo the change, say what does and what no revert restores.
- **Where to read closely**, because no check covers it or a mistake there costs most:
  - the files where an error does the most harm;
  - each choice no check can judge that the `## Decided without asking` section does not list, such as a pattern others will copy or a call on scope;
  - each check, lens, or surface that was skipped, unavailable, or marked `not reviewed`;
  - all work after the latest review report's `**Revision**`, committed or still in the tree, except this run's `Learnings` bullets and bundle commit.
    Say which of it the report's `**Remediated**:` line marks as fixes.
    A `-dirty` Revision cannot show which work the review read, so say so.
    With no report, say so.
- **What stays open**: outstanding stories, findings and proposals with their sources, who decides and what waits.
  Never link an open proposal's issue with a closing keyword.
- **Decided without asking** stays visible outside `<details>`.
  - List every current choice from an `ASSUMPTION:`, Drift Note or Discovered Requirement Interpretation, requirements and ADR choices first.
  - Check each against current sources before listing it.
    Read covered FIS files, applicable `sharedDecisions`, branch review reports, commit messages and lines the commits added.
  - State each person's correction and source in the body's prose, including on PR updates.

- **Pictures**
  - Where a picture explains a flow, structure or state change faster, draw the smallest useful Mermaid diagram if supported, else a pseudocode or tree block.
  - Draw an SVG only on request, with an opaque background under `Agent Temp` to avoid committing them.
    Render and inspect it before use, then reference it as a capture in step 5.
- **Ship summary** per `pr-section.md`.

**Gate**: a title and complete body in the order above.

### 4. Commit

- Commit the fixes left in the working tree.
- With a plan bundle, commit the landed entries, and leave the bundle to step 5's answer.
  Where every covered story is `pending`, the pull request carries the bundle and the requirements file its `prd` names, so commit them.
  Where git ignores them, end the run saying there is nothing to open a pull request from.
  With a covered story past `pending`, an untracked bundle file never reaches the merge, so never delete it or ask about it.

**Gate**: the branch's own work committed, the bundle with it where every covered story is `pending`, and no tracked bundle file deleted.

### 5. Publish

**Preview**

- Run the `andthen:tracker` skill in-session with `--dry-run`, plan context and resolved parent or proposed creation.
  - Published plan – `publish <plan.json>`.
  - Confirmed unpublished plan with a PRD under `Record: tracker` – `publish <prd.md>`.

- Record the preview's head, base and tip, even under `--auto`.
- A tracked bundle qualifies for deletion only when the plan is ready, no tracker lookup, preview or publish failed, and every open proposal, a change nobody has approved yet, survives in the PRD or a linked issue.
  Keep one that does not qualify, even with consent or `--auto`, and name any missing source and owner.
- A failed lookup, preview or publish also withholds affected closing links.
  If a required preview or publish fails during ordinary remote delivery, stop before push and report the retry command (`BLOCKED:` under `--auto`).
  Under `--no-push` still deliver the handoff.
- If publishing issues, show the tracker changes and closing links, naming any new parent to be closed by title.

**Ask**

Outside `--auto`, when actions apply, end the preview with one approval round.
Let the user choose delivery, tracker writes and cleanup separately.

- Offer PR handoff under `--no-push` even without a remote, otherwise push and PR with a remote.
- For either delivery, include head, base, outgoing commits, title and the full verbatim PR body before asking in the same reply.
  For visible UI changes without a capture request, offer screenshots.
  Recommend them if `Visual Validation` exists and a recording too if its **Recording** section covers the change.
- Include previewed tracker writes even without delivery.
- Offer and recommend deleting the bundle only if it qualifies after previewed changes.
- Name and offer to delete each feature folder under `Wireframes` or `Mockups` that the branch added or the plan cites (`assetRefs`, its FIS files), never the location itself.
  Recommend deletion unless the plan is unfinished or the branch changed only design and spec folders.

**Write**
- Before writes and again before delivery, recheck the preview's head, base and tip, even under `--auto`.
  Only this run's approved cleanup and `shipped` marker commits may advance the tip, in an unbroken chain of direct children from the previewed tip.
  On any other change, repeat the preview and, outside `--auto`, seek fresh approval.
- For approved tracker writes, send the previewed inputs, mapping and changes without `--dry-run`.
  On success keep disclosed links to issues returned open, filling any disclosed new parent link from its returned ID.
  Under `Record: tracker`, put the verified parent URL on the `PRD:` line for the PRD that parent issue carries, and in each PRD and Where cell naming that PRD.
- Delete, stamp `> **Shipped**:` or mark `shipped` only when delivery goes ahead or neither push nor handoff applies.
- Commit approved deletions before pushing: `plan.json`, its FIS files and any `intent.md` beside them go, and the requirements file its `prd` names stays.
  A `prd.md` that stays gains a `> **Shipped**: <UTC ISO-8601 minute>` header line in the same commit.
  Under `Record: tracker`, that file goes too once its issue carries the PRD, and until then it stays, because it is the PRD's only copy.
- With either deletion, repoint each committed link into a deleted file at a surviving target such as its requirements, issue or ADR.
  Never target a branch commit because a squash merge drops it.
- When a ready plan's bundle stays, write its `shipped` marker, so later runs read the plan as a record.
  - Tracked – commit before pushing.
    After opening the PR, commit its URL in `pr` and push that commit only if it adds just the URL directly atop the delivered revision on the same branch.
  - Untracked – write once the PR opens, else at run's end with `pr` null.
    Leave uncommitted.
  - Under `--no-push`, `pr` stays null for the caller to set.

**Deliver**
- Take requested or accepted captures at the revision being delivered, per `Visual Validation`.
  - Keep captures that show the named flow, inspecting recording frames.
  - Reference each above the Ship summary as `![<alt text>](<relative path>)` for upload.
  - Use a recording's flow as its filename and describe it above the reference.

- With consent and a remote, unless `--no-push`, push the prepared commit to the branch and open the pull request, attaching every kept capture and step 3's SVGs through the host's upload, such as `gh pr create --attach <file>` (gh 2.99 or later).
  A create that exits non-zero after printing its URL opened the pull request, and the publication is complete.
  Remove the body's reference to each file not uploaded, and list it for the user.
- Under `--no-push`, on a yes or under `--auto`, write the handoff instead, its attachments every kept capture and step 3's SVGs.

**Gate**: bundle and design-folder deletions and any tracked `shipped` marker committed before push or handoff, with delivery reported per Output.
Under `--auto` with a remote and without `--no-push`, end on `BLOCKED:` if the push or pull request is incomplete.

## Output

Lead with each confirmed delivery stage (commit, push, pull request, merge), with its branch and revision.
Report a deployment only on its own evidence.

- Give the PR URL or handoff path and point to risks, proof and open work.
  With neither, give base, title, verbatim body and outstanding commands unless blocked.
- Name each observation and why you recorded it in `Learnings`, recommended it or dropped it.
- List commits, uncommitted changes, deleted and retained bundle files and design folders, remaining directory contents, `shipped` status and unattended assumptions.
- Name published issues, manual closures, issues left stale by deletion and omitted uploads with reasons.
- Give retry commands for failed tracker previews or writes.
  For failed reads name the operation to retry and how to choose the publish after it succeeds.
