# Verification Evidence

The project's checks contract: where a skill's check commands come from, how the results are reported, and how green work is committed.

## Where the commands come from

Read `Key Dev Commands` (**Project Document Index**; default `DEVELOPMENT.md`) before running checks. Run the documented commands as written for the selected scope, filling in the project's selectors.

Its Testing section declares two tiers plus one single-test row:

- **fast** – per-story checks that finish in seconds.
- **full** – end-of-run checks, including cross-application sweeps.
- **run one test** – a template with literal `{file}` and `{test}` placeholders, substituted to execute a single proof target.

## When the document does not answer

A missing document, or a Testing section without both tiers, is a **named outcome, never a silent fallback**. Derive the commands from the project's own configuration. Wherever the results are reported, say what was missing and what the commands were derived from. A guessed command that exits 0 looks exactly like a check that ran, so an unlabelled fallback makes "tests pass" uncheckable.

A run that writes to the project also creates the missing `Key Dev Commands` document from its template, per the Index preamble, holding the commands it derived. A read-only run writes nothing.

## Substance and wiring scans

A green suite proves the checks ran, not that the code behind them is real.

**Substance**: TODOs and placeholders, empty bodies and trivial returns, canned success responses, skipped or empty tests, config at placeholder defaults.

**Wiring**: every new route, component, endpoint, model, env var, or export has a consumer. Grep the new symbol repo-wide; a definition with no other hit is the finding.

## What the report names

Completion reports name each check and its numbers:

- **Build** – exit code or status.
- **Tests** – pass and fail counts.
- **Linting/types** – error and warning counts.
- **Visual validation** – when UI changed.
- **Runtime** – when the app was started or a flow exercised.

Name the tier that ran, and any applicable check skipped and why. Skills may add fields, never drop an applicable one.

## The commit rule

A skill that commits its work does so unasked, because the branch history keeps it and a revert undoes it.
A push or a pull request leaves the machine, so it waits for the user's yes.

- Before the first edit of a run that will commit, outside `--auto`, when the current branch is a **shared branch**, ask once whether to start a feature branch, because commits land on the current branch and the pull request opens from it.
  A shared branch is the remote's default branch or one the project's written convention (the `Contributing` document, the instruction file) says pull requests merge into.
  Recommend starting the branch the way that convention says, else as `<type>/<slug>`.
- Commit only green work: a change whose checks fail stays in the tree.
- Stage by path, never `-A` or `-u`, and commit by path (`git commit -- <paths>`), because a plain commit takes whatever another session has staged.
  Write the paths literally, or a long list in a file passed with `--pathspec-from-file`, never through command substitution or a shell variable or array, which can stall an unattended run on a permission prompt.
- A path commit takes each file whole from disk, so to commit a file that also holds another session's edits, `git apply --cached` a patch of only your hunks, confirm `git diff --cached` shows nothing else, and commit without paths.
  Where your hunks cannot be separated from theirs, the file stays uncommitted and goes in the report.
- A run another skill invoked leaves its change for that skill to commit, except a story run of the `andthen:exec-plan` skill, which commits its own.
- Report the commit's short SHA and paths, or why nothing was committed.
