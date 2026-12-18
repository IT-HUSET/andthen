# Plan Run

Schedule stories and verify the combined revision.
Each story owns its row except for this run's pre-branch `in-progress` writes under `--worktree`.
`PLAN_PATH` is absolute `PLAN_DIR/plan.json`.

## Step 1: Parse the plan

1. **Plan.** Stop on missing or invalid JSON.
   For every `pending` or `in-progress` story lacking a resolving canonical FIS, stop and name the story and the `andthen:plan` skill.
2. **Branch.** Apply `verification-evidence.md` § The commit rule before dispatch and print the resulting branch as `BASE_BRANCH={value}`.
   Under `--worktree` require clean tracked files and a tracked plan (`git ls-files --error-unmatch {PLAN_DIR}/plan.json`), since only HEAD reaches new copies.
3. **Preconditions.** Apply `plan-schema.md` § Story prerequisites before batch writes, setup and each dispatch.
   Check required setup in `sharedDecisions` that no task supplies against `BASE_BRANCH`.
   Block unmet setup and name the remedy, reporting unverifiable setup as unchecked.
   Exclude blocked stories and their checks.
   When no eligible story remains and some work is complete, proceed to Steps 3–4 for completed work, listing blocked checks as outstanding.
   With neither eligible nor completed work, return the blockers alone.
4. **Permissions.** Warn here and in Step 4 if subagents may stall on permission prompts for git or checks.

## Step 2: Waves

For a reading pause run just one story, report its result and wait for a new instruction.
Re-read `plan.json` and recheck Preconditions for each dependency-ready wave in source order.
When none can run, report blockers or cycles and unstarted IDs.

- In a shared tree dispatch one story at a time.
- Under `--worktree` dispatch in parallel batches small enough to triage together (about five).
  Integrate successful returns before branching the next batch.

**Dispatch** a fresh implementer subagent as a story subagent of this plan run.
Pass § Story prerequisites' context and invoke the `andthen:exec-plan` skill with `--auto --no-full-tier {FIS_PATH}`.
Those flags and local decisions apply only inside that story, including its review.

**Return.** Require a completion report and re-read `done` row in the executing copy.
Treat a missing prerequisite as a blocker and a `## Failed Story Report` or unconfirmed completion as failure.

Report failed stories' dependents as `skipped` with `blocked_by` without changing their rows.
After failure continue only unattended on provably isolated work.
Keep unfinished edits with their sole writer.

Apply `between-stories.md` § Discovery triage after each story or parallel batch before scheduling or verification.

## Step 3: Final verification

Verify the combined revision whenever any story is `done`, because each story ran focused checks:

1. Collect the obligations: build, lint/types, cross-story integration, the full tier, the plan-final checklist items, and the deferred commands in each `done` FIS's Implementation Observations.
   Name the story for each missing or unreadable `done` FIS and leave its obligations outstanding.
2. Run each available check once from the integrated project root, including checklist comparisons against locally supplied inputs.
   After changes, revisit affected callers and open findings.
   Carry outstanding independent probes to the responsible reviewer with the actual diff and revision.
   Bring authorized local inputs to that root unchanged and report missing ones.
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

- Each completed story’s **How it works** and `Reviewed:` verbatim, with outcome evidence from its observations distinguished from integrated results.
  Name a story report this run did not receive and mark any account rebuilt from its commits or FIS as reconstructed.
- **Where to read closely** – collect the stories’ lines except checks Step 3 has since run.
- **Decided without asking** – collect current entries from story reports, this run and its subagents, including triage resolutions, or `none`.

Include batches, tree state, commands, changes pending the user's commit and `PLAN_PATH`.
Build success requires this run’s green checks on the final tree.
Report later review obligations separately.

Where any story failed or was skipped, add `Completed`, `Failed`, `Skipped`, and `Blocked by` sections: story ids, FIS paths, failure evidence, report paths, preserved worktrees. Each failed story gets its route out.

**Notes rollup**: each completed story's open findings and any Drift Note the list above does not carry, or `none`, and every stale upstream target a Drift Note names, with a recommend-only reconciliation.

Keep the bundle for shipping.

- Missing prerequisite → its blocker.
- Requested pause → wait without a command.
- Nothing `done` → `Next: no completed stories – nothing to review.`
- Delegated build → stop here unless scope is complete, verification passed and review was requested.
  Then start the plan-level review per Follow-up.
- Otherwise → offer the plan-level review on `{PLAN_PATH}` via `Next (fresh session):`, respecting any chosen revision or carried report.
  Scope partial reviews to the listed `done` IDs.
