# Story Run

- **The FIS is the source of truth – execute its intent.** Implement the whole of it. Where its detail falls short, take the best reading rather than stopping, and record it under `## Implementation Observations` as `ASSUMPTION: <what was assumed> – <what would change it>`, or as a Discovered Requirement where the reading adds one.
- **Surgical scope.** Every changed line traces to a FIS task, an accepted finding, the story's simplification, or a Boy Scout tidy. A Boy Scout tidy is a behavior-preserving fix to a smell or problem in a function or doc section the change edits, or to a minor one elsewhere when the fix is mechanical, touches only comments or docs, or is covered by checks that would catch a mistake in it. In an edited function, an obvious small bug fixed under a test that fails first is a tidy too. The minimum fix to an issue elsewhere that blocks a required check is also a tidy. Make every tidy you find. What no tidy can fix and someone should act on goes under `## Implementation Observations` as `NOTICED BUT NOT TOUCHING`.

`Learnings` and `Tech Debt` are Project Document Index entries.

## Step 1: Admission

1. **Provenance.** Resolve `PLAN_FILE_PATH` and `STORY_ID` from the FIS's `**Plan**:` / `**Story-ID**:` header – the path project-root-relative, never from the working directory.
2. **Plan check.** Stop unless `PLAN_FILE_PATH` holds that story and its `fis` names this file; writing a missing plan or row, or repointing a row's `fis`, is the `andthen:plan` skill's.
   Resolve this story's sources per `fis-contract.md` § Consuming Upstream Context.
   Apply `plan-schema.md` § Story prerequisites to this story before any edit or status change, even on a direct FIS run.
3. **Dependencies.** Check § Story prerequisites through the unfinished `dependsOn` chain without starting those stories.
   A skipped dependency or unmet prerequisite blocks this story.
   If a `dependsOn` story is not yet `done` and nothing else blocks this one, ask whether to run anyway, recommending no.
   Under `--auto`, stop.
4. **Shared decisions and discoveries.** Applicable `sharedDecisions` and the FIS's Discovered Requirements (read through their Interpretation) are execution input and outrank FIS text contradicting them: record that text as a `spec-stale` `#### DRIFT` line, and the scenario's bound Proof follows the outranking reading.

## Step 2: Implement

Read `Learnings` and the `Tech Debt` item for the story's area.

Keep FIS references, including local IDs, out of the code, tests, and lasting documentation you write because the bundle is normally deleted at ship.
When a durable ADR or requirement explains a non-obvious implementation choice, give the reason and cite that source at the choice.

Baseline `git status` before the first edit.
What it shows then is foreign, except on a re-run of this story the changes implementing its FIS tasks.
Never revert, stash, or stage a foreign change.
Set a pending row `in-progress` before task edits.

- **Tasks in FIS order, implemented yourself** (`plan` sizes a story to one run), each passing its `Verify` before the next – in a dispatched story run, only the part the next bullet keeps.
- **A dispatched story runs only what proves its own Acceptance Scenarios and Structural Criteria**, in the fast tier and every `Verify`, `Proof`, and checklist item, because the plan run runs broad checks once on the combined revision.
  - Run the tests covering them, or the whole command where they cannot be isolated.
    Split a mixed command keeping its setup, selectors, and assertions.
  - Every other part is a broad check, deferred even where the item's assertion names it ("the suite stays green") or it runs the changed code.
    A scenario's bound `Proof` runs whole.
  - A scenario or criterion left with no local proof gets a focused one.
  - Record each deferred check under `## Implementation Observations` with its source item, exact command, and assertion, marked deferred to plan-final verification.
- **Tests go through the `andthen:testing` skill** for every unbound scenario.
  Apply its guidance on citing requirements when editing a bound acceptance test too.
  Write each new test before the code it proves wherever the `Testing Strategy` document or the request requires test-first.
  A task that fixes a defect, and any defect surfaced mid-run, takes a failing test that proves the defect: it precedes the fix and stays as the regression guard.
- **UI work with no design contract in the FIS** writes one to `.agent_temp/ui-spec-<feature>.md` before the first screen is built, sourced from the design system, then the UX guidelines, then defaults.
- **The FIS changes only as `fis-mutability.md` allows.** A pivot records its ADR with the `andthen:decide` skill before the amendment.
- **Simplify once the last task's `Verify` passes**, before the Direct Checks, which must see what it deletes.
  A fresh implementer subagent invokes the `andthen:simplify-code` skill with `--auto`:
  - on only this story's hunks, which you name, since whole-file edits conflict at merge;
  - naming `<absolute FIS_FILE_PATH>`, with the story's checks and their green results as its baseline;
  - leaving its edits uncommitted.

  Where no subagent can be spawned, run it yourself.
- **Direct Checks before Step 3**: the substance and wiring scans of `verification-evidence.md`, and test integrity. **Falsifiability** – removing the protected behavior makes its owning test fail. A suppression this diff adds needs a recorded reason. A deleted test whose behavior still ships is a red objective gate.

Close with the **Chain Attestation**: one sentence per Expected Outcome over its `[OC<NN>]`-tagged scenarios and the tasks whose `SATISFIES` name them, and one per Discovered Requirement it did not append itself, over its proof.
A missing link in that chain is unfinished work.

## Step 3: Verify and review

Before any repair, including during self-review, recheck § Story prerequisites against what the review uncovered.
A missing or conflicting binding condition stops the affected work immediately.

1. **Run the proofs yourself** per Step 2 and `fis-contract.md` § Runnable Proof Forms.
   Run full once (fast under `--no-full-tier`), then every `Proof`, `Verify` and Final Validation Checklist item.
   In `## Implementation Observations` link each outcome to its proof lines per `verification-evidence.md`.
   Keep the tier result and one line per ID and checklist item with command, exit and runner result or observation.
2. **One fresh reviewer.** Spawn a reviewer subagent invoking the `andthen:review` skill with `--quick --fix` (add `--auto` unattended).
   When the user's order names the findings to fix, limit `--fix` to those.
   When the user ordered a read-only review, omit `--fix`.
   Pass:
   - the story diff, root, revision and absolute FIS path;
   - the original requirements and any changes to them;
   - binding conditions and approvals, each with a source the reviewer can open, including evidence only the handoff carried;
   - the Chain Attestation to falsify and each intended tidy and simplification;
   - instructions to return every finding and leave fixes uncommitted.

   Where no subagent can be spawned, your own diff pass against the FIS is the review.
   After the prerequisite check, apply that review's `Fix`-routed findings in the same round, or only those the user's order names when it names any.
   When the user ordered a read-only review, apply none.
   Report your checks.
   In the `Reviewed:` line, say that you reviewed the diff yourself and that independent review is still due.
3. **UI work** spawns a fresh reviewer subagent that invokes the `andthen:visual-validation` skill with the screens and states this story touched, the project's `Visual Validation` document, and the design contract.
   It captures for itself because your measurements, summaries, and earlier verdicts frame it toward a pass.
   Scope re-validation to the affected views and add only the finding or coverage gap to that handoff.
4. **Route what came back:**
   - An objective failure is Step 2 work until green.
   - For UI work, every required view needs a passing visual verdict before Step 4:
     - fix each P1 Critical and P2 Major finding and re-validate;
     - recover evidence marked `not judged` or missing, or return the Failed Story Report with the blocker.
   - The fixes the review applied are the story's one repair round.
     Re-run every check they invalidated, also when you reviewed the diff yourself.
     A further review needs a separate request.
   - Record everything else under `## Implementation Observations`, its location and `Routing:` kept, and report it without gating on it.
   - Save any unrecorded material choices from subagents there with original attribution.
   - Append `Reviewed:` with the reviewer, revision or patch, coverage, findings, fixes, and what stays open.
     The `andthen:ship` skill quotes it in the pull request.

## Step 4: Complete

1. **Triage**, in a direct story run, per `between-stories.md` § Discovery triage, before the row, so a question waiting on the person leaves no `done` row uncommitted.
2. **Write the story's row** in `PLAN_FILE_PATH`.
   Record every verified task in `completedTaskIds`, then `verified: {at, summary}`, then `status: done`.
   `at` is a UTC ISO-8601 minute.
   `summary` is one line quoted from Step 3's output: the proof command, its exit status, and the runner's own result line (`{cmd} -> exit=0, Ran 4 tests, OK`).
3. **Write what the project keeps**: a changelog entry for a user-facing change where the project keeps a changelog, and each story-level trap as one `Learnings` bullet under its fitting topic, admitted against its header note.
4. **Commit** the change set, the review's applied fixes, the FIS, `plan.json`, and the writes of Steps 4.1 and 4.3, per `verification-evidence.md` § The commit rule. The message is a subject and two trailers with no body, because a squash merge can list every commit's message:

   ```
   {type}({STORY_ID}): <the FIS title, lowercased>

   Story-ID: {STORY_ID}
   Plan: {PLAN_FILE_PATH}
   ```

5. **Report** per `verification-evidence.md`:
   - **How it works** – capability, entry point and parts in domain terms.
   - **Where to read closely** – highest-risk files, untestable choices outside the list below and skipped or unavailable checks and surfaces.
     Name affected FIS sections and why they matter, including the next story when relevant.
     Distinguish reading advice, requested pauses, questions and required approvals.
   - `Decided without asking:` – quote each current `ASSUMPTION:` and each Drift Note or Discovered Requirement Interpretation you or your subagents chose, one per line, or `none`.
   - Step 3's `Reviewed:` line.
   - For reference, commits, tidies and simplifications by file, proof lines and tier, applicable visual results and a pointer to `## Implementation Observations`.
   - On dispatch, map discoveries to affected unstarted stories for triage.
   - Close per Follow-up.

## Failure handling

Past admission, unfinished work ends only on a stop named in this skill or a reference it loads.
Return `## Failed Story Report` with the story and FIS, the stop and its evidence, the failing gates, the commands and results, the changed files, and every open finding, then Follow-up's route out.
