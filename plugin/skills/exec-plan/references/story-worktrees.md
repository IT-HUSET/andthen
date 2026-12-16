# Story Worktrees

## Before each batch branches

Commit shared writes on `BASE_BRANCH` as one `chore` without story trailers so new copies inherit them:

- First batch: resolve `Key Dev Commands` per `verification-evidence.md`, creating it per the Index preamble if missing.
- Later batches: discovery triage changes.
- New dispatches: their rows as `status: in-progress`.

## Setup and dispatch

Create new copies yourself with `git worktree add -b story/{id} {path} {BASE_BRANCH}` in session temp.
Host isolation can discard progress.
Resume failed stories and authorized repairs in their preserved copies.
Recover missing returns through the same dispatch.

Pass the main root and `BASE_BRANCH`, the distinct story root, branch and expected tip (base at creation, story tip on resume).
Require the executor to:

- Verify placement before acting or return a `## Failed Story Report` without writes.
- Root every operation there, including checks, regardless of paths in the plan.
  Use absolute paths throughout nested dispatches.
- Edit only its row in place, keeping other lines byte-identical.
- Confine tidies to touched files to avoid sibling conflicts, listing others as `NOTICED BUT NOT TOUCHING`.
- Use a separate server port or defer a fixed-port check to plan-final verification.
- End with `git rev-parse HEAD` and `git rev-parse --show-toplevel`.

## Merge

From the main checkout on `BASE_BRANCH`, check each successful return in order:

- Match reported root and HEAD to the assigned worktree and current story tip.
- Require a completion commit on that branch introducing the verified `done` row with both exact trailers, `Story-ID:` and project-relative `Plan:`.
  Account for every change through the tip.
- Require commits ahead of base and merge only the verified tip with `git merge --no-ff` unless already integrated.

On mismatch keep the copy unmerged and report the gap.
For conflicts solely appending to the changelog or `Learnings`, keep both additions.
Otherwise `git merge --abort`, preserve the failed copy and report conflicting paths and both FIS paths.

Run fast on each merged batch before branching again and repair failures per plan-run Step 3.

## Cleanup

After integration, and on resume before scheduling even with no stories left, verify ownership and the same merged tip.
Retry only cleanup for integrated copies.
Apply `verification-evidence.md` § Local evidence to story returns and observations.
Commit updated local references in the integrated FIS before removal.
Keep copies with foreign or still needed files, including ignored ones.
Otherwise use `git worktree remove {path}` then `git branch -d story/{id}`.
