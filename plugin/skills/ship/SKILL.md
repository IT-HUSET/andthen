---
description: Ship the current branch – land the plan's FIS Implementation Observations worth keeping, delete or keep its bundle and design folders, commit, then push and open the pull request. Trigger on 'ship it', 'open the PR', 'close out the plan'.
argument-hint: "[--auto] [--no-push] [--output-dir <path>] [plan.json path] [notes for the pull request]"
---

# Ship

Close out the current branch and open its pull or merge request.
A branch carrying a plan bundle – `plan.json` and the FIS files beside it – first lands what its FIS files learned, then deletes the bundle unless the user keeps it, because a plan's specs govern one branch and go stale once it merges.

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

- **Publishing needs the user's yes.**
  `--auto` supplies it for pushing the branch, refreshing a published plan's issues, publishing the PRD under `Record: tracker`, and opening the pull request with its images.
- **What the run publishes holds nothing private.**
  Its commit messages and pull request carry no secret, no absolute home-folder path and no `@name` outside a code span, because the host notifies whoever owns a mentioned name.
- **Commit per [`verification-evidence.md`](../../references/verification-evidence.md) § The commit rule.**
  Under `--auto` on a shared branch, as that rule defines it, start a feature branch before step 2 the way the project's written convention says, else as `<type>/<slug>`, so the push can open a pull request from it.
  A change you cannot tie to the branch stays uncommitted, because it may be another session's work in progress.

## Workflow

### 1. Check for open work

Before writing, verify the target, actual working copy and branch against project rules and any handoff.
Stop on mismatch.

The pull request's **base** is the first of:

- the branch the request names as the destination, excluding handoff source details;
- this branch's open pull request's base;
- the branch the project's written convention says pull requests merge into;
- the remote's default branch.

The **covered** stories are this `plan.json`'s stories whose rows the branch's own commits changed, and every story when the base has no `plan.json`, because the whole plan then lives on this branch.

Open work is:

- a covered story neither `done` nor `skipped`, unless every covered story is `pending`;
- once every story is `done` or `skipped`, on a pull request into the remote's default branch or a base with no `plan.json`, what else keeps the plan from ready under § Shipping;
- on any branch, a CRITICAL or HIGH finding the latest review of its work leaves open.

Name it and ask once whether to ship anyway, recommending finishing first, and unattended end on `BLOCKED:` naming it.
A tracked bundle qualifies for deletion only when the plan is ready and every open proposal survives in the PRD or a linked issue.
Name any missing source and owner.
Where this step asks, recommend retention. Defer deletion offers to step 5.
The commit rule's feature-branch ask joins that question, or is the question when nothing is open.

**Gate**: nothing open and no feature-branch ask, or the user's answer.

### 2. Land the observations

Only with a ready plan's bundle.
Read every FIS's `## Implementation Observations`, those in `superseded/` included.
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
Lead with the risks, proof and open work the approver needs to decide on merge.
Collapse per-story detail, including Acceptance Scenarios without Proof lines, where the host renders `<details>`, with a blank line after `</summary>` so the markdown inside renders.
- **Intent and outcomes.**
  Use each FIS's Intent and Expected Outcomes.
  Before cleanup, trace each outcome to its source and FR anchor through the plan’s `prd`, `sourceRefs` and Required Context.
  Where IDs could collide, pair each with its source in the prose using a shared link or its name and the access gap.
  Attribute an FR only to the source that defines it.
  Without a plan, use the commits and request.
  A ready plan qualifies its open parent, or the parent the publish preview proposes creating, for closure.
  A whole-plan refresh also qualifies verified open children of covered `done` or `skipped` stories.
  Without a plan, link the tracker item the request cites for closure.
  Only a pull request into the remote's default branch closes issues.
  For another base, name the issues to close manually in the step 5 question and output.
- **Proof** of each outcome, from each story's `verified.summary` in `plan.json`, the latest `Reviewed:` line in its FIS, and the latest review report's verdict.
  Where that report carries a `**Remediated**:` line, say its verdict predates the fixes, because a FAIL alone reads as findings still open.
- **Door and blast radius.**
  Say whether the change is a one-way or two-way door and what its blast radius is, linking the ADR that settled a one-way door.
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
  Keep proposals outside closing directives.
- **Decided without asking**: each `ASSUMPTION:` line, and each Drift Note or Discovered Requirement Interpretation whose reading a run chose, because the reviewer answers for them.
  Read them from the covered stories' FIS files, the branch's review reports, and the lines the branch's commits added.
  List first, once each, the ones a run wrote into a requirements file or an ADR, because that record outlives the branch.
  [`pr-section.md`](references/pr-section.md) fixes their section, which stays visible, outside any `<details>` block.
- **Pictures**: where a flow, structure, or state change reads faster as a picture, add the smallest view that makes the point.
  Draw it as a Mermaid diagram where the host renders one, else as a pseudocode or tree block, because both stay text in the body.
  Draw an SVG only when the request asks for one, and reference it like a capture in step 5:
  - write it under the `Agent Temp` location, with an opaque background, so no commit takes it;
  - render it and look at it before use.
- **Ship summary**: `pr-section.md` also fixes the section that ends the body, filled from the facts above, because a viewer parses it to join the pull request to its requirements, proof, and reviews.

**Gate**: a title, and a body that states the intent, outcomes, proof, door and blast radius, where to read closely, and what was decided without asking before any per-story detail, then ends on the Ship summary.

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
- Record the branch and tip at preview time.
  If publishing issues, show the tracker changes and closing links, naming any new parent to be closed by title.
- Outside `--auto`, if any choice applies, end the turn with one approval question:
  - Under `--no-push`, ask whether to hand off the PR, even without a remote.
    Otherwise, with a remote, ask whether to push and open the PR.
  - Show the base, outgoing commits, title and full draft PR body verbatim in the reply asking for push or handoff approval.
  - For either delivery with visible UI changes and no capture request, offer screenshots, recommending them where the `Visual Validation` document exists.
    Recommend a recording too where its **Recording** section covers the change.
  - Without either delivery, ask only about applicable cleanup and tracker changes.
  - Offer and recommend deletion only if the bundle qualifies after previewed changes and no tracker lookup or preview failed.
  - Name each feature folder under `Wireframes` or `Mockups` that the branch added or the plan cites (`assetRefs`, its FIS files) and offer to delete it, never the location itself.
    Recommend deletion unless the plan is unfinished or the branch changed only design and spec folders.
- On consent or under `--auto`, recheck the branch and tip before writes. If either moved, restart the preview. Send the previewed tracker inputs, mapping and changes without `--dry-run`.
  On success keep disclosed links to issues returned open, filling any disclosed new parent link from its returned ID.
  Under `Record: tracker`, put the parent URL on the `PRD:` line and in each Where cell naming the PRD.
- Before deletion, recheck step 1’s conditions against actual sources after any tracker refresh. Keep ineligible bundles even with consent or `--auto`.
- Delete, stamp `> **Shipped**:` or mark `shipped` only when delivery goes ahead or neither push nor handoff applies.
- Commit approved deletions before pushing: `plan.json`, its FIS files, any `intent.md` beside them, and any `superseded/` folder go, and the requirements file its `prd` names stays.
  A `prd.md` that stays gains a `> **Shipped**: <UTC ISO-8601 minute>` header line in the same commit.
  Under `Record: tracker`, that file goes too once its issue carries the PRD, and until then it stays, because it is the PRD's only copy.
- With either deletion, repoint each committed link into a deleted file at what survives it, such as the requirements file, its issue, or an ADR, because a dead link fails silently.
  A branch commit is no such target, because a squash merge leaves it out of the base branch.
- When a ready plan's bundle stays, write its `shipped` marker, so later runs read the plan as a record.
  A tracked one is committed before any push, then once the pull request opens its `pr` is set, committed, and pushed.
  An untracked one is written once the pull request opens, else at the run's end with `pr` null, and left uncommitted.
  Under `--no-push`, `pr` stays null for the caller to set.
- Use the reviewed tip for delivery, advanced only through this run’s approved cleanup commits, each directly following the last. If the branch diverges, restart the preview.
  Take requested or accepted captures at that revision per `Visual Validation`. Keep captures that show the named flow; inspect recording frames. Reference each above the Ship summary as `![<alt text>](<relative path>)` for upload. Use a recording’s flow as its filename and describe it above the reference.
- With consent and a remote, unless `--no-push`, push the prepared commit to the branch and open the pull request, attaching every kept capture and step 3's SVGs through the host's upload, such as `gh pr create --attach <file>` (gh 2.99 or later).
  A create that exits non-zero after printing its URL opened the pull request, and the publication is complete.
  Remove the body's reference to each file not uploaded, and list it for the user.
- Under `--no-push`, on a yes or under `--auto`, write the handoff instead, its attachments every kept capture and step 3's SVGs.

**Gate**: every bundle or design-folder deletion and tracked `shipped` marker committed before any push or handoff, and the pull request's URL, the handoff's path, or the base branch, title, body, and the commands still to run to open it.
Under `--auto` with a remote and without `--no-push`, end on `BLOCKED:` if the push or pull request is incomplete.

## Output

Report:

- each `Learnings` bullet written, each recommendation, and each observation judged not worth keeping, with its reason;
- the commits made, the bundle files and design folders deleted, and the bundle or each design folder kept, with the `ASSUMPTION:` line of an unattended run;
- each change left uncommitted, each file left in the bundle's directory, and whether the plan was marked `shipped`;
- the PR URL or handoff path, pointing to risks, proof and open work for the next decision, and each issue published;
- without either, the base branch, the title, the body verbatim, and the push and pull request commands still to run;
- each failed tracker read with the operation to retry and how to choose the publish after it succeeds;
- each failed tracker preview or publish with the command to retry;
- each issue left for the user to close or left stale by a deleted bundle, and each image or recording not uploaded, with its reason.
