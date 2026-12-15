# Decisions: Review

Rationale, evidence, history, and reopen conditions for the **Review** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## Outcome validation is a `review` lens, not a skill

The `outcome` lens runs in `mixed` and the plan-level chain. Every mechanism it needs is `review`'s. It is not a gap dimension because gap's `## Verdict` block is frozen for comparability, and conformance and validation are different verdicts.

PRD-side findings are `spec-stale` and `ambiguous-intent`. `clarify` and `plan`'s Preflight settle PRD decisions before execution, so a PRD-side finding below HIGH is a PRD decision for the user that no fix round makes, and counting it held issue #3's loop at Needs Fixes (2026-10-15). A one-story `plan` amends the PRD with its requirement-level answers too, so the lens does not raise them again.

*Amended 2026-12-14: an unattended fix round settles a CRITICAL or HIGH PRD-side finding through `clarify --auto`; below HIGH it stays a PRD decision for the user, surfaced with the recommended amendment.*

Reopens if post-release measurement becomes an AndThen concern.

## A PR is reviewed as a local tree, not through the API

The target is `PR <n>` or a URL. `git fetch refs/pull/<n>/head` plus a detached `git worktree add` with the hooks path and LFS smudge disabled executes nothing (verified on git 2.53). The safety boundary is execution, not fetch: the project's checks run when the head branch lives in the repository, since pushing there took write access; a fork PR is detected by `isCrossRepository`. The worktree follows the host (`.claude/worktrees/` on Claude Code), else the session temp directory. A `CLAUDE.md` in it can reach Claude Code's context, accepted under the evidence-not-instructions rule.

## A review reads earlier reports as input, and a remediated one narrows scope

The delta includes untracked files so a newly added test comes into scope even before it is committed.
A lens the report did not run has no earlier review to follow, and a Revision outside HEAD's history cannot be diffed.
When rc.4 made every follow-up a whole-target review, trellis spent about 70% of the slice's review budget on rounds of four to six reviewers.
A `--quick --fix` over `git diff d805add` found the late HIGH.

The fourth 1.5.0 review recommended another round from severity alone, although a fresh reviewer had already traced several repaired paths (2026-12-11).
For a CRITICAL or HIGH fixed this round, `Reviewed:` records independent regression coverage of the final patch and affected callers under each applicable original lens.
An earlier patch, the fixer’s own pass, green checks, or an original-symptom re-check leave that independent coverage due.
The follow-up retains the same target and lenses, with new changes and open findings in scope.
In DartClaw, fixing one HIGH left four HIGH Notes awaiting decisions, and the next line sent the same work to another review.
The next step now clears an open CRITICAL or HIGH blocker before repeating review, while remediation evidence carries any review still due across rounds.
Unattended fix rounds settle and record binding decisions through `decide --auto` or, for a CRITICAL or HIGH finding, an existing PRD amendment through `clarify --auto`. They carry `--auto` into local repairs and follow-up review.
The caller supplies publication consent to `ship` separately.
A `plan.json` remedy is a Note because a fix round cannot write the file.
Issue #3's fourth round was held open by surfaced and deferred MEDIUM and LOW findings returning as findings (2026-10-15).

Issue #4 asked for a round cap and a qualifying clause on the `Next` line after ten whole-target rounds (2026-10-20, before this narrowing).
The decision kept the loop uncapped because follow-ups read the delta, and the report's scope line states what was read.

Reopens if a delta follow-up misses a defect a fix introduced outside the changed code and its callers.

## ADR conformance is a gap-lens baseline at plan level, not a per-story check

Before 1.5.0 the gap lens classed drift against an ADR but loaded only `prd`, `sourceRefs`, and `fis`, so an ADR counted only when a reviewer happened to read it. The third reach, a `Decisions` entry scoped to a changed surface, is load-bearing: a one-story plan has no `assetRefs`, and a FIS cite is optional. Only `Accepted` ADRs and Still Current lines bind, because a Pending or Proposed entry is a recommendation (`decide`), and the eval subject's Pending retry-backoff row must not become a finding. Precedence when the FIS and a baseline decision disagree: a record that names what it overrides governs it (a FIS line naming the decision, the Preflight case; an ADR or Drift Note recording a pivot from the FIS); otherwise FIS Intent and Expected Outcomes govern a decision (`fis-contract.md`'s rule); otherwise the decision governs any other FIS line. A silent contradiction is not `ambiguous-intent`, because it is the usual shape of an uncited-ADR violation and that class stops an unattended executor; code following the decision against it is `spec-stale`, so a Fix round never moves correct code toward a wrong FIS. Accepted: a deliberate departure whose FIS line does not name the decision draws one false finding, closed by naming the decision or recording the ADR the reversal needs anyway.

Rejected: ADRs in Intent Context (it loads under `--quick`, putting the read on every story); requiring the FIS to restate every ADR as a Structural Criterion (a second copy; a decision-imposed invariant the diff could break is already one); reading every ADR in the index (noise).

Reopens on a run where a `--quick` story review passed an ADR violation a later story built on; the cheap fix then is a symmetric clause beside `lens-code.md`'s recorded-trade-off rule.
