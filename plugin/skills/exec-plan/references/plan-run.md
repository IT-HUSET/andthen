# Plan Run

Schedule stories and verify the combined revision.
Each story owns its row except for this run's pre-branch `in-progress` writes under `--worktree`.
`PLAN_PATH` is absolute `PLAN_DIR/plan.json`.

## Step 1: Parse the plan

1. **Plan.** Stop on missing or invalid JSON.
   For every `pending` or `in-progress` story lacking a resolving canonical FIS, stop and name the story and the `andthen:plan` skill.
2. **Branch.** Apply `verification-evidence.md` § The commit rule before dispatch and print the resulting branch as `BASE_BRANCH={value}`.
   Under `--worktree`, stop when a tracked file carries uncommitted changes, rather than stash or commit what the run does not own.
   Under `--worktree`, stop too when the plan is untracked (`git ls-files --error-unmatch {PLAN_DIR}/plan.json`), since only HEAD reaches new worktrees.
3. **Preconditions.** Apply `plan-schema.md` § Story prerequisites before batch writes, worktree setup and each dispatch.
   For other setup in `sharedDecisions` that no story or task produces, such as a cut branch or pinned version, check `BASE_BRANCH`.
   Block the stories whose setup is unmet and name what would supply it.
   Report setup the tree cannot show as unchecked.
   Exclude blocked stories and the checks they own.
   When no eligible story remains and some work was completed this run, proceed to Steps 3–4 for that work, listing blocked checks as outstanding.
   With neither eligible nor completed work, return the blockers alone.
4. **Permissions.** Warn here and in Step 4 if subagents may stall on permission prompts for git or checks.

## Step 2: Waves

For a reading pause run just one story, report its result and wait for a new instruction.
Before each batch, re-read `plan.json` and check Step 1's Preconditions for the wave of dependency-ready stories in source order.
When candidates remain but none is ready, stop with the unsatisfied dependency or cycle and report those stories as unstarted.

- In a shared tree dispatch one story at a time.
- Under `--worktree` dispatch in parallel batches small enough to triage together (about five).
  Integrate successful returns before branching the next batch.

**Dispatch** a fresh implementer subagent that invokes the `andthen:exec-plan` skill with `--auto --no-full-tier {FIS_PATH}`, telling it it is a story subagent of an `andthen:exec-plan` plan run.
Pass it the handoff context `plan-schema.md` § Story prerequisites lists.
The subagent owns the story whole, so add no second review.

**Return.** A completion counts only once a re-read of `plan.json` shows the story's row `done`.
Under `--worktree`, read the `plan.json` in the story's worktree, before the merge.
Treat a missing prerequisite as a blocker, and a `## Failed Story Report` or an unconfirmed completion as failure.

Report failed stories' dependents as `skipped` with `blocked_by` without changing their rows.
After a failure, an unattended run continues independent stories only where the failed changes are provably isolated, and stops otherwise.
Under `--worktree` they always are, because they never left the story's worktree.
Never start a second writer over a failed story's unfinished edits.

Apply `between-stories.md` § Discovery triage after each story or parallel batch before scheduling or verification.

## Step 3: Final verification

Verify the combined revision whenever any story is `done`, because each story ran focused checks:

1. Collect the obligations: build, lint/types, cross-story integration, the full tier, the plan-final checklist items, and the deferred commands in each `done` FIS's Implementation Observations.
   Name the story for each missing or unreadable `done` FIS and leave its obligations outstanding.
2. Run each available check once from the integrated project root.
   After a repair round changes code, re-check the callers it affects and the open findings it touches.
   Under `--no-full-tier`, run fast; what only full covers stays outstanding for the caller.
3. Report the checked revision and each obligation's command and result or reason outstanding per `verification-evidence.md`, then two lines:

- `Scope: complete` or `Scope: incomplete – {failed/skipped/waiting ids}`;
- `Verification: passed` only when every obligation passed on that revision, `failed – {evidence}` for any red gate, otherwise `not run – {outstanding checks and reason}`.

Each repair round of a red gate is a fresh implementer subagent that invokes the `andthen:triage` skill with `--auto` and a scope naming the failing checks – the commands and what they returned – and the affected FIS paths. The assigned checks bound the work, so no original task is replayed. Require its changed paths, left uncommitted for this run, and check evidence, then re-run what the repair invalidated.

A round that turns nothing green, changes anything outside the repository, or returns malformed output fails the run with the open checks and the affected stories. A repair writes no `plan.json` row: a red run gate blocks the run's success claim, not evidence already executed.

Commit a repair per `verification-evidence.md` § The commit rule, under the owning story's trailers, or only the `Plan:` trailer when no single story owns it. Report any other change by path, as pending the user's commit.

## Step 4: Aggregate report

Open with the integrated result per `verification-evidence.md`, including `Scope:` and `Verification:`.
Group story details by ID:

- Each completed story's **How it works** and `Reviewed:` verbatim, with the outcome evidence from its observations kept apart from Step 3's integrated results.
- **Where to read closely** – collect the stories' lines except checks Step 3 has since run.
- **Decided without asking** – every line a story's report carries under that label, under its story ID, plus each `ASSUMPTION:` line or triage resolution this run or a subagent it dispatched recorded, or `none`.

Include batches, tree state, commands, changes pending the user's commit and `PLAN_PATH`.
Build success requires this run's green checks on the final tree.
Report each independent review still due apart from build success, with the diff and revision the plan-level review must cover.
One is due for a story whose `Reviewed:` line says it reviewed its own diff, and for code a repair round changed after its story's review.

Where any story failed or was skipped, add `Completed`, `Failed`, `Skipped`, and `Blocked by` sections: story ids, FIS paths, failure evidence, report paths, preserved worktrees. Each failed story gets its route out.

**Notes rollup**: each completed story's open findings and any Drift Note the list above does not carry, or `none`, and every stale upstream target a Drift Note names, with a recommend-only reconciliation.

Leave `plan.json` and the FIS files in place: the `andthen:ship` skill deletes or keeps them, on the user's answer, when the plan's branch ships.
Close on the first case that applies.

- A missing story prerequisite → the blocker per `plan-schema.md` § Story prerequisites.
- Requested pause → wait without a command.
- Nothing `done` → `Next: no completed stories – nothing to review.`
- A whole-plan build the user ordered together with its review, with `Scope: complete` and `Verification: passed` → start the plan-level review per Follow-up.
- Otherwise → one `Next (fresh session):` line for the plan-level review on `{PLAN_PATH}`, subject to Follow-up's carried report or chosen revision.
  If any story failed or was skipped, name the `done` IDs after `{PLAN_PATH}` to scope review to implemented work.
