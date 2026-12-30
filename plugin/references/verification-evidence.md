# Verification Evidence

## Where the commands come from

Resolve `Key Dev Commands` by its **Project Document Index** entry, else commands under the instruction file's § Key Development Commands, else existing `docs/KEY_DEVELOPMENT_COMMANDS.md`, else `DEVELOPMENT.md`.
Run the documented commands as written with the project's scope selectors.
Preserve each test command's verdict and exit status, because a count alone can hide failures.

Its Testing section declares two tiers plus one single-test row:

- **fast** – per-story checks that finish in seconds.
- **full** – end-of-run checks, including cross-application sweeps.
- **run one test** – a template with literal `{file}` and `{test}` placeholders, substituted to execute a single proof target.

## When the document does not answer

When the document or either Testing tier is missing, derive the commands from project configuration and report the gap and source, because an undocumented fallback can report green for different checks.

A writing run creates a missing `Key Dev Commands` at the resolved location from its template, per the Index preamble, with the derived commands.

## Substance and wiring scans

**Substance**: TODOs and placeholders, empty bodies and trivial returns, canned success responses, skipped or empty tests, config at placeholder defaults.

**Wiring**: every new route, component, endpoint, model, env var, or export has a consumer. Grep the new symbol repo-wide; a definition with no other hit is the finding.

## What the report names

Lead with the result: the change, its checks, what is uncertain, and the next action with its owner, if any.

Completion reports name each check and its numbers:

- **Build** – exit code or status.
- **Tests** – pass and fail counts.
- **Linting/types** – error and warning counts.
- **Visual validation** – when UI changed.
- **Runtime** – when the app was started or a flow exercised.

Name the tier that ran, and any applicable check skipped and why.
Skills may add fields, never drop an applicable one.

For each Expected Outcome, give the check that proves it, its result and the revision it ran on, or say that no check proves it.
When that check ran on uncommitted changes, name those changes.
Where the current revision differs from the one a review or approval covered, say so and name the checks and review still due.

Write each choice you or a subagent made without asking that affects behavior, risk or review as `ASSUMPTION: <choice> – <what would change it>`, saying in `<choice>` who chose, from which source, why and with what effect.
Report those lines, and save them in the FIS or review report the work belongs to, or in the commit message of a standalone fix.

## The commit rule

A skill that commits its work does so unasked, because the branch history keeps it and a revert undoes it.
Pushes and pull requests require the user's approval.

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
