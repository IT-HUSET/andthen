# Story Worktrees

## Before each batch branches

Commit shared writes on `BASE_BRANCH` as one `chore` without story trailers so new worktrees inherit them:

- First batch: resolve `Key Dev Commands` per `verification-evidence.md`, creating it per the Index preamble if missing.
- Later batches: discovery triage changes.
- New dispatches: their rows as `status: in-progress`.

## Setup and dispatch

Create each new worktree yourself with `git worktree add -b story/{id} {path} {BASE_BRANCH}` in the session temp directory.
Dispatch the story into that root, with `FIS_PATH` and every other path absolute under it, because a relative path resolves against the main checkout and silently edits it.
Never let the agent host isolate the subagent in a worktree of its own making, because its teardown removes that worktree and leaves the branch behind.
Rerun a failed story in its preserved worktree and branch, never in a new worktree beside them.

Pass the main root and `BASE_BRANCH`, the distinct story root, branch and expected tip (base at creation, story tip on resume).
Require the executor to:

- Check first that `git rev-parse --show-toplevel` differs from the main root and that `HEAD` is the expected tip.
  If either check fails, stop without touching anything and return a `## Failed Story Report` saying so, because a story that resets its own base hides the misplacement.
- Work only in its worktree, checks included, whatever checkout a `sharedDecisions` entry or FIS line names.
  Give each subagent it dispatches paths absolute under that worktree.
- Edit only its own row's lines in `plan.json`, in place, leaving every other line byte-identical.
- Confine tidies to touched files to avoid sibling conflicts, listing others as `NOTICED BUT NOT TOUCHING`.
- Start its server on a port other than a fixed one a sibling may hold where the project's commands allow, else record that proof as deferred to plan-final verification.
- End with `git rev-parse HEAD` and `git rev-parse --show-toplevel`.

## Merge

From the main checkout on `BASE_BRANCH`, check each successful return in order:

- Match reported root and HEAD to the assigned worktree and current story tip.
- Unless the tip is already merged, require commits past `BASE_BRANCH` (`git rev-list --count {BASE_BRANCH}..story/{id}` above `0`), then merge the verified tip with `git merge --no-ff story/{id}`.

On a mismatch, fail the story as misplaced and keep its worktree unmerged.
For conflicts solely appending to the changelog or `Learnings`, keep both additions.
Otherwise `git merge --abort`, preserve the failed story's worktree and report conflicting paths and both FIS paths.

Run fast on each merged batch before branching again and repair failures per plan-run Step 3.

## Cleanup

After the merge, check that the worktree is the one you created and that its tip is the merged `story/{id}` tip.
For a worktree already merged, retry only its cleanup, never the merge.
Before removal, copy each file in the worktree that a story return or FIS cites as evidence, gitignored files included, to a local path the removal does not touch.
Point each citation at its copy and commit the integrated FIS with the changed references.
Keep a worktree that holds uncommitted, untracked or ignored files the story did not write, or files a report or FIS still cites.
Report a kept worktree's path and what blocks its removal.
Otherwise use `git worktree remove {path}` then `git branch -d story/{id}`.
