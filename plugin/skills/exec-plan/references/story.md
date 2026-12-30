# Story Run

- **The FIS is the source of truth – execute its whole intent.**
  Where detail falls short, follow the Resolution Ladder, with each `ASSUMPTION:` under `## Implementation Observations`.
- **Surgical scope.** Every changed line traces to a FIS task, an accepted finding, the story's simplification, or a Boy Scout tidy.
  A Boy Scout tidy is behavior-preserving cleanup in an edited function or doc section.
  - Elsewhere, limit cleanup to minor changes that are mechanical, touch only comments or docs, or have checks that would catch a mistake.
  - An obvious small bug in an edited function also qualifies with a test that fails first.
  - The minimum fix elsewhere to unblock a required check qualifies too.

  Make every tidy you find.
  What no tidy can fix and someone should act on goes under `## Implementation Observations` as `NOTICED BUT NOT TOUCHING`.

`Learnings` and `Tech Debt` are Project Document Index entries.

## Step 1: Admission

1. **Provenance.** Resolve `PLAN_FILE_PATH` and `STORY_ID` from the FIS's `**Plan**:` / `**Story-ID**:` header – the path project-root-relative, never from the working directory.
2. **Plan check.** Stop unless `PLAN_FILE_PATH` holds that story and its `fis` names this file; writing a missing plan or row, or repointing a row's `fis`, is the `andthen:plan` skill's.
   Resolve this story's sources per `fis-contract.md` § Consuming Upstream Context.
   Apply `plan-schema.md` § Story prerequisites to this story.
3. **Dependencies.** Check § Story prerequisites through the unfinished `dependsOn` chain without starting those stories.
   A skipped dependency or unmet prerequisite blocks this story.
   If a `dependsOn` story is not yet `done` and nothing else blocks this one, ask whether to run anyway, recommending no.
   Under `--auto`, stop.
4. **Shared decisions and discoveries.** Append an approved change to this story's requirements that the request carries and its FIS does not yet hold, as a Discovered Requirement (`Traced from: PRD amendment`).
   Applicable `sharedDecisions` and the FIS's Discovered Requirements (read through their Interpretation) are execution input and outrank FIS text contradicting them.
   Record that text as a `spec-stale` `#### DRIFT` line.
   The scenario's bound Proof follows the outranking reading.

## Step 2: Implement

Read `Learnings` and the `Tech Debt` item for the story's area.

Keep FIS references, including local IDs, out of the code, tests, and lasting documentation you write because the bundle is normally deleted at ship.
When a durable ADR or requirement explains a non-obvious implementation choice, give the reason and cite that source at the choice.

Baseline `git status` before the first edit.
What it shows then is foreign, except on a re-run of this story the changes implementing its FIS tasks, and a requirement change recorded in its FIS and PRD.
Never revert, stash, or stage a foreign change.
Set a pending row `in-progress` before task edits.

- **Tasks in FIS order, implemented yourself**, each passing its `Verify` before the next.
- **A dispatched story runs only its local checks**: the parts of the fast tier and of each `Verify`, `Proof` and checklist item that prove its own Acceptance Scenarios and Structural Criteria.
  The plan run runs the rest once on the combined revision.
  - A scenario's bound `Proof` runs whole.
  - Split a mixed command, keeping its setup, selectors and assertions, or run it whole where it cannot be split.
  - Defer every other part, even where the item's assertion names it ("the suite stays green") or it runs the changed code.
  - A scenario or criterion left with no local proof gets a focused one.
  - Record each deferred check under `## Implementation Observations` with its source item, exact command, and assertion, marked deferred to plan-final verification.
- **Tests go through the `andthen:testing` skill** for every unbound scenario.
  Apply its guidance on citing requirements when editing a bound acceptance test too.
  Write each new test before the code it proves wherever the `Testing Strategy` document or the request requires test-first.
  A task that fixes a defect, and any defect surfaced mid-run, takes a failing test that proves the defect: it precedes the fix and stays as the regression guard.
- **UI work with no design contract in the FIS** writes one to `.agent_temp/ui-spec-<feature>.md` before the first screen is built, sourced from the design system, then the UX guidelines, then defaults.
- **The FIS changes only as `fis-mutability.md` allows.** A pivot records its ADR with the `andthen:decide` skill before the amendment.

Once the last task's `Verify` passes, in this order:

1. **Simplify once.** A fresh implementer subagent invokes the `andthen:simplify-code` skill with `--auto`:
   - on only this story's hunks, which you name;
   - naming `<absolute FIS_FILE_PATH>`, with the story's checks and their green results as its baseline;
   - leaving its edits uncommitted.

   Where no subagent can be spawned, run it yourself.
2. **Direct Checks**: the substance and wiring scans of `verification-evidence.md`, and test integrity:
   - **Falsifiability** – removing the protected behavior makes its owning test fail.
   - A suppression this diff adds needs a recorded reason.
   - A deleted test whose behavior still ships is a red objective gate.
3. **Chain Attestation**, for the story reviewer: one sentence per Expected Outcome over its `[OC<NN>]`-tagged scenarios and the tasks whose `SATISFIES` name them, and one per Discovered Requirement this story did not append itself, over its proof.
   A missing link is unfinished work.

## Step 3: Verify and review

1. **Run the proofs yourself** per `fis-contract.md` § Runnable Proof Forms.
   Dispatched: only Step 2's local checks.
   Direct: full once (fast under `--no-full-tier`), then every `Proof`, `Verify` and Final Validation Checklist item.
   In `## Implementation Observations` link outcomes to proofs per `verification-evidence.md`.
   Capture each check's exit and result before filtering output, because a pipeline can hide the runner's failure.
   Keep the tier result and one line per ID and checklist item with command, exit and result or observation.
2. **One fresh reviewer.** Spawn a reviewer subagent invoking the `andthen:review` skill with `--quick --fix` (add `--auto` unattended).
   Pass:
   - the story diff, root, revision and absolute FIS path;
   - the original requirements and any changes to them, including what only the handoff carried;
   - the Chain Attestation to falsify and each intended tidy and simplification;
   - instructions to return every finding and leave fixes uncommitted.

   Where no subagent can be spawned, your own diff pass against the FIS is the review, and you apply its `Fix`-routed findings.
   In the `Reviewed:` line, say that you reviewed the diff yourself and that independent review is still due.
3. **UI work** spawns a fresh reviewer subagent that invokes the `andthen:visual-validation` skill with the screens and states this story touched, the project's `Visual Validation` document, and the design contract.
   It captures for itself because your measurements, summaries, and earlier verdicts frame it toward a pass.
   Scope re-validation to the affected views and add only the finding or coverage gap to that handoff.
4. **Route what came back:**
   - **Fix until green** every objective failure, and each P1 Critical or P2 Major visual finding, then re-validate.
   - **Every required view needs a passing visual verdict before Step 4.** Recover evidence marked `not judged` or missing, or return the Failed Story Report with the blocker.
   - The fixes the review applied are the story's one repair round.
     Re-run every check from Step 3.1 the fixes invalidated, even after self-review.
     A further review needs a separate request.
   - Record everything else under `## Implementation Observations`, its location and `Routing:` kept, and report it without gating on it.
   - Save any unrecorded material choices from subagents there with original attribution.
   - Append `Reviewed:` with the reviewer, revision or patch, coverage, findings, fixes, and what stays open.
     The `andthen:ship` skill quotes it in the pull request.

## Step 4: Complete

1. **Triage**, in a direct story run, per `between-stories.md` § Discovery triage, before the row is written.
2. **Write the story's row** in `PLAN_FILE_PATH`.
   Record every verified task in `completedTaskIds`, then `verified: {at, summary}`, then `status: done`.
   `at` is a UTC ISO-8601 minute.
   `summary` is one line quoted from Step 3's output: the proof command, its exit status, and the runner's own result line (`{cmd} -> exit=0, Ran 4 tests, OK`).
3. **Write what the project keeps**: a changelog entry for a user-facing change where the project keeps a changelog, and each story-level trap as one `Learnings` bullet under its fitting topic, admitted against its header note.
4. **Commit** the change set, the review's applied fixes, the FIS and any uncommitted PRD change it records, `plan.json`, and the writes of Steps 4.1 and 4.3, per `verification-evidence.md` § The commit rule.
   The message is a subject and two trailers with no body:

   ```
   {type}({STORY_ID}): <the FIS title, lowercased>

   Story-ID: {STORY_ID}
   Plan: {PLAN_FILE_PATH}
   ```

5. **Report** per `verification-evidence.md`:
   - **How it works** – capability, entry point and parts in domain terms.
   - **Where to read closely** – highest-risk files, untestable choices outside the list below and skipped or unavailable checks and surfaces.
   - `Decided without asking:` – quote each current `ASSUMPTION:` and each Drift Note or Discovered Requirement Interpretation you or your subagents chose, one per line, or `none`.
   - Step 3's `Reviewed:` line.
   - For reference, commits, tidies and simplifications by file, proof lines and tier, applicable visual results and a pointer to `## Implementation Observations`.
   - On dispatch, map discoveries to affected unstarted stories for triage.
   - In an unattended direct run, end the report with each proposal outside `Next`:
     - For each contradiction, give the revision per `plan-schema.md` § Story revision:
       `FIS revision: <what conflicts and how to reconcile it> – andthen:plan on story <affected ID> of <PLAN_FILE_PATH>`.
     - For a scope change, name the `andthen:clarify` amendment on the PRD.
   - Close per Follow-up.

## Failure handling

Past admission, unfinished work ends only on a stop named in this skill or a reference it loads.
Return `## Failed Story Report` with the story and FIS, the stop and its evidence, the failing gates, the commands and results, the changed files, and every open finding, then Follow-up's route out.
