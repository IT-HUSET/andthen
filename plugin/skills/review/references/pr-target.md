# PR Target

## Resolve

A PR URL resolves its `owner/name` and number; bare `PR <n>` resolves the canonical current repository once, and that `PR_REPO` holds for every read. A bare `#<n>` is ambiguous (issue or PR) and is never auto-resolved.

Then:

1. `gh pr view <n> --repo <PR_REPO> --json title,body,baseRefOid,headRefOid,isCrossRepository` – title and body are Intent Context, the two OIDs pin what was reviewed.
2. `git fetch <remote of PR_REPO> refs/pull/<n>/head <baseRefOid>`.
3. A detached worktree at the head OID under the host's worktree directory (Claude Code: `.claude/worktrees/`), else the session temp directory: `git -c core.hooksPath=/dev/null worktree add --detach <dir>/pr-<n> <headRefOid>` with `GIT_LFS_SKIP_SMUDGE=1`, because the launch checkout's own hooks and filters would otherwise run against the PR's files.

Review against `git merge-base <baseRefOid> <headRefOid>` and cite both SHAs.
Take Project Rules Context from the launch checkout, not the PR's tree.
Write the report outside the PR worktree.

Remove the worktree (`git worktree remove --force`) on completion.
Before removing it, copy each file in it that the review cites as evidence, inline results included, to a local path the removal does not touch.
Point each citation at its copy.
Keep the worktree instead when a blocker stops the review, a cited file cannot be copied, or the worktree holds work this review did not create.
Report a kept worktree's path and what blocks its removal.

A `gh` or `git` failure stops the review, surfaced verbatim.


## Execute

The fetched tree is reviewed as a local tree with every lens.
The project's checks and scanners run on it when the head branch lives in `PR_REPO` itself, because pushing it there took the write access every branch the framework tests already has.
A fork PR (`isCrossRepository`) gets a static pass with the checks reported unavailable, unless the user explicitly asks for the checks.
Never build a shell command from a fork PR's file name, which is attacker text: read that file with the file tools.

Do not switch the session into the worktree – reads and checks take absolute paths under that root, because a check run in the launch checkout proves the base and reports green.
