---
description: Ship the current branch – land the plan's FIS Implementation Observations worth keeping, delete or keep its bundle and design folders, commit, then push and open the pull request. Trigger on 'ship it', 'open the PR', 'close out the plan'.
argument-hint: "[--auto] [--no-push] [--output-dir <path>] [plan.json path] [notes for the pull request]"
---

# Ship

Close out the current branch and open its pull or merge request.
Write the pull request before any approved cleanup, so its body keeps the intent and proof after the plan bundle is deleted.

## Input

`$ARGUMENTS` minus flags is optional: a `plan.json` path, and anything the pull request should target or say.

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.
- `--no-push` leaves the push and the pull request to a caller that delivers them itself, such as a workflow host, and the run does the rest, the tracker writes and captures included.
  Read [`pull-request-handoff.md`](references/pull-request-handoff.md), the handoff it leaves that caller.
- `--output-dir` sets the handoff's folder, by default `ship/` under the `Agent Temp` location.
- A branch with a plan bundle: read [`plan-schema.md`](../../references/plan-schema.md), whose § Shipping says when the plan is ready.

`Learnings`, `Decisions`, `Issue Tracker`, `Visual Validation`, `Wireframes`, `Mockups`, and `Agent Temp` are **Project Document Index** entries.
`Record:` is a line of the `Issue Tracker` document, `repo` without one.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Get the user's approval for each external publish or update.**
  `--auto` supplies it for refreshing a published plan's issues and publishing the PRD under `Record: tracker`.
  Without `--no-push`, it also supplies approval for this run's branch push, URL-only follow-up and opening the pull request with its images.
- **What the run publishes holds nothing private.**
  Its commit messages and pull request carry no secret, no absolute home-folder path and no `@name` outside a code span, because the host notifies whoever owns a mentioned name.
- **Read [`verification-evidence.md`](../../references/verification-evidence.md) from What the report names through The commit rule.**
  Under `--auto` on a shared branch, as that rule defines it, start a feature branch before step 2 the way the project's written convention says, else as `<type>/<slug>`, so the push can open a pull request from it.
  A change you cannot tie to the branch stays uncommitted, because it may be another session's work in progress.

## Workflow

### 1. Check for open work

Before writing, verify the target, actual working copy and branch against project rules and any handoff.
Stop on mismatch.
On entry and on resume, check each binding condition before the action it governs.
Where a condition is missing or disputed, hold that action, even under `--auto`, and name the evidence it needs and who owes it.
A **publication hold** is a binding condition that forbids publishing yet.
While one stands, make no push, tracker write, cleanup or PR handoff.

The pull request's **base** is the first of:

- the branch the request names as the pull request's destination, never a branch a handoff names as where the work came from;
- this branch's open pull request's base;
- the branch the project's written convention says pull requests merge into;
- the remote's default branch.

The **covered** stories are this `plan.json`'s stories whose rows the branch's own commits changed, and every story when the base has no `plan.json`, because the whole plan then lives on this branch.

Open work is:

- a covered story neither `done` nor `skipped`, unless every covered story is `pending`;
- once every story is `done` or `skipped`, on a pull request into the remote's default branch or a base with no `plan.json`, what else keeps the plan from ready under § Shipping;
- on any branch, an open CRITICAL or HIGH finding, unresolved binding condition or outstanding required verification for the covered change.

Name the open work and ask once whether to ship anyway, recommending finishing first.
With open work unattended, end on `BLOCKED:` naming it.
Consent to ship unfinished work supplies no missing approval and lifts no publication hold.
A tracked bundle qualifies for deletion only when the plan is ready and every open proposal, a change nobody has approved yet, survives in the PRD or a linked issue.
Name any missing source and owner.
Where this step asks, its question recommends keeping the bundle.
Offer deleting the bundle only in step 5.
The commit rule's feature-branch ask joins that question, or is the question when nothing is open.

**Gate**: binding conditions met for the action and any open-work or branch question answered.

### 2. Land the observations

Only with a ready plan's bundle.
Read every FIS's `## Implementation Observations`.
- Write each trap as one `Learnings` bullet under its fitting topic, admitted against its header note.
- Recommend the rest worth keeping in the output, because decisions and upstream documents stay the user's.
- A design change no ADR or `Decisions` entry records yet becomes a recommended `Decisions` line, or a run of the `andthen:decide` skill where alternatives are still open.

**Gate**: every observation written, recommended, or judged not worth keeping.

### 3. Write the pull request

With a plan and a tracker that resolves without setup, resolve the plan's parent and checklist read-only under the `andthen:tracker` skill's Rules, Tracker resolution and Publish.
A verified nonempty checklist makes the plan **published**.
A conflicting parent projection or unverifiable checklist fails lookup.
On failure, skip tracker writes.

Write for the merge decision using the project's PR template or process.
Put the sections below from Intent and outcomes through Pictures first, in order, then any per-story detail, and end the body on the Ship summary.
Collapse per-story detail, including Acceptance Scenarios without Proof lines, where the host renders `<details>`, with a blank line after `</summary>` so the markdown inside renders.
- **Intent and outcomes.**
  Use each FIS's Intent and Expected Outcomes.
  Before cleanup, trace each outcome to its source and FR anchor through the plan's `prd`, story `sourceRefs`, applicable constraints and any Required Context.
  Attribute an FR only to the source that defines it.
  Without a plan, use the commits and request.
  A ready plan qualifies its open parent, or the parent the publish preview proposes creating, for closure.
  A whole-plan refresh also qualifies verified open children of covered `done` or `skipped` stories.
  Without a plan, link the tracker item the request cites for closure.
  Only a pull request into the remote's default branch closes issues.
  For another base, name the issues to close manually in the step 5 question and output.
- **Proof** in prose and, for planned work, the outcome table.
  For each outcome name the specific test or observation, result and checked revision from Implementation Observations or run records.
  Where only a suite total or a legacy `verified.summary` backs an outcome, state each part it does not prove as a gap.
  Include the latest story `Reviewed:` and report verdict with scope and revision.
  Where that report carries a `**Remediated**:` line, say its verdict predates the fixes, because a FAIL alone reads as findings still open.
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
- **Decided without asking** – list each current `ASSUMPTION:` and each Drift Note or Discovered Requirement Interpretation a run chose, once, requirements and ADR choices first.
  Read them from the covered FIS files, applicable `sharedDecisions`, the branch's review reports, its commit messages, and the lines its commits added.
  Before listing one, check it against current sources.
  State each person's correction and its source in the body's prose, including on PR updates.
  Write their section from [`pr-section.md`](references/pr-section.md) § Decided without asking, and keep it visible, outside any `<details>` block.
- **Pictures**: where a flow, structure, or state change reads faster as a picture, add the smallest view that makes the point.
  Draw it as a Mermaid diagram where the host renders one, else as a pseudocode or tree block, because both stay text in the body.
  Draw an SVG only when the request asks for one, and reference it like a capture in step 5:
  - write it under the `Agent Temp` location, with an opaque background, so no commit takes it;
  - render it and look at it before use.
- **Ship summary** per `pr-section.md`.

**Gate** – title and complete body with intent, outcomes, proof, door, blast radius, reading advice and choices before story detail, Ship summary last.

### 4. Commit

- Commit the fixes left in the working tree.
- With a plan bundle, commit the landed entries, and leave the bundle to step 5's answer.
  Where every covered story is `pending`, the pull request carries the bundle and the requirements file its `prd` names, so commit them.
  Where git ignores them, end the run saying there is nothing to open a pull request from.
  With a covered story past `pending`, an untracked bundle file never reaches the merge, so never delete it or ask about it.

**Gate**: the branch's own work committed, the bundle with it where every covered story is `pending`, and no tracked bundle file deleted.

### 5. Publish

- Preview through the `andthen:tracker` skill, invoked in this session with `--dry-run` on the target below, supplying the plan context and resolved parent or proposed creation:
  - `publish <plan.json>` for a published plan;
  - `publish <prd.md>` for a confirmed unpublished plan under `Record: tracker` when the PRD exists.
- A failed lookup, preview or publish keeps the bundle despite earlier delete consent and withholds affected closing links.
  If a required preview or publish fails during ordinary remote delivery, stop before push and report the retry command (`BLOCKED:` under `--auto`).
  Under `--no-push` still deliver the handoff.
- Record the branch and tip at preview time, plus the PR base for push or handoff.
  If the head or base differs from the pair step 1 checked, rerun step 1 and redraft the pull request before the preview.
- If publishing issues, show the tracker changes and closing links, naming any new parent to be closed by title.
- Outside `--auto`, if any choice applies, end the turn with one approval question:
  - Under `--no-push`, ask whether to hand off the PR, even without a remote.
    Otherwise, with a remote, ask whether to push and open the PR.
    Include the follow-up push recording the PR URL only when pushing a retained tracked plan.
  - Show the head and base, outgoing commits, title and full draft PR body verbatim in the reply asking for push or handoff approval.
  - For either delivery with visible UI changes and no capture request, offer screenshots, recommending them where the `Visual Validation` document exists.
    Recommend a recording too where its **Recording** section covers the change.
  - Without either delivery, ask only about applicable cleanup and tracker changes.
  - Offer and recommend deletion only if the bundle qualifies after previewed changes and no tracker lookup or preview failed.
  - Name each feature folder under `Wireframes` or `Mockups` that the branch added or the plan cites (`assetRefs`, its FIS files) and offer to delete it, never the location itself.
    Recommend deletion unless the plan is unfinished or the branch changed only design and spec folders.
- On consent or under `--auto`, recheck the previewed branch, base for delivery and tip before writes.
  On mismatch, restart the preview.
- For approved tracker writes, send the previewed inputs, mapping and changes without `--dry-run`.
  On success keep disclosed links to issues returned open, filling any disclosed new parent link from its returned ID.
  Under `Record: tracker`, put the verified parent URL on the `PRD:` line for the PRD that parent issue carries, and in each PRD and Where cell naming that PRD.
- Before deletion, recheck step 1's conditions after any tracker refresh and apply `verification-evidence.md` § Local evidence.
  Keep ineligible bundles even with consent or `--auto`.
- Delete, stamp `> **Shipped**:` or mark `shipped` only when delivery goes ahead or neither push nor handoff applies.
- Commit approved deletions before pushing: `plan.json`, its FIS files and any `intent.md` beside them go, and the requirements file its `prd` names stays.
  A `prd.md` that stays gains a `> **Shipped**: <UTC ISO-8601 minute>` header line in the same commit.
  Under `Record: tracker`, that file goes too once its issue carries the PRD, and until then it stays, because it is the PRD's only copy.
- With either deletion, repoint each committed link into a deleted file at what survives it, such as the requirements file, its issue, or an ADR, because a dead link fails silently.
  A branch commit is no such target, because a squash merge leaves it out of the base branch.
- When a ready plan's bundle stays, write its `shipped` marker, so later runs read the plan as a record.
  - Tracked – commit before pushing.
    After opening the PR, commit its URL in `pr`.
    Push that commit only with matching approval and only if it adds just the URL directly atop the delivered revision on the same branch.
  - Untracked – write once the PR opens, else at run's end with `pr` null.
    Leave uncommitted.
  - Under `--no-push`, `pr` stays null for the caller to set.
- Deliver only to the previewed branch pair at the reviewed tip plus this run's approved cleanup commits, each directly following the last.
  On divergence, restart the preview.
- Take requested or accepted captures at that revision per `Visual Validation`.
  - Keep captures that show the named flow, inspecting recording frames.
  - Reference each above the Ship summary as `![<alt text>](<relative path>)` for upload.
  - Use a recording's flow as its filename and describe it above the reference.
- With consent and a remote, unless `--no-push`, push the prepared commit to the branch and open the pull request, attaching every kept capture and step 3's SVGs through the host's upload, such as `gh pr create --attach <file>` (gh 2.99 or later).
  A create that exits non-zero after printing its URL opened the pull request, and the publication is complete.
  Remove the body's reference to each file not uploaded, and list it for the user.
- Under `--no-push`, on a yes or under `--auto`, write the handoff instead, its attachments every kept capture and step 3's SVGs.

**Gate**: every bundle or design-folder deletion and tracked `shipped` marker committed before any push or handoff, and the pull request's URL, the handoff's path, or the base branch, title, body, and the commands still to run to open it.
Under `--auto` with a remote and without `--no-push`, end on `BLOCKED:` if the push or pull request is incomplete.

## Output

Lead with confirmed delivery.
Name the actual branches and revision at each confirmed stage.
Report each delivery stage reached as a separate state: local edits, commit, prepared work, local PR draft, push, hosted PR (a draft counts), and merge into the branch it actually merged into.
Report deployment only on its own evidence.
Compare the delivered revision with the reviewed revision, naming the approved cleanup and marker commits between them.

- Give the PR URL or handoff path and point to risks, proof and open work.
  With neither, give base, title, verbatim body and outstanding commands unless blocked.
- Name each observation and why you recorded it in `Learnings`, recommended it or dropped it.
- List commits, uncommitted changes, deleted and retained bundle files and design folders, remaining directory contents, `shipped` status and unattended assumptions.
- Name published issues, manual closures, issues left stale by deletion and omitted uploads with reasons.
- Give retry commands for failed tracker previews or writes.
  For failed reads name the operation to retry and how to choose the publish after it succeeds.
