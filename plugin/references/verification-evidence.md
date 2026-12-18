# Verification Evidence

## Where the commands come from

Resolve `Key Dev Commands` by its **Project Document Index** entry, else commands under the instruction file's § Key Development Commands, else existing `docs/KEY_DEVELOPMENT_COMMANDS.md`, else `DEVELOPMENT.md`.
Run the documented commands as written for the selected scope, filling in the project's selectors.

Its Testing section declares two tiers plus one single-test row:

- **fast** – per-story checks that finish in seconds.
- **full** – end-of-run checks, including cross-application sweeps.
- **run one test** – a template with literal `{file}` and `{test}` placeholders, substituted to execute a single proof target.

## When the document does not answer

When the document or either Testing tier is missing, derive the commands from project configuration and report the gap and source, because an undocumented fallback can report green for different checks.

A writing run creates a missing `Key Dev Commands` at the resolved location from its template, per the Index preamble, with the derived commands.
A read-only run writes nothing.

## Substance and wiring scans

**Substance**: TODOs and placeholders, empty bodies and trivial returns, canned success responses, skipped or empty tests, config at placeholder defaults.

**Wiring**: every new route, component, endpoint, model, env var, or export has a consumer. Grep the new symbol repo-wide; a definition with no other hit is the finding.

## What the report names

Lead with the change, checks, uncertainty and next action with owner, if any.
Say when no action remains.
Leave out an optional heading that would be empty, and state each detail once.
Keep every field the template requires.
List only the `ASSUMPTION:` choices no person has since overruled, and show each person's correction apart from them, with its source.

For each choice you or a subagent made without asking that affects behavior, risk or review, write `ASSUMPTION: <choice> – <what would change it>`.
In `<choice>`, name who chose, from which source, why, and the concrete effect.
Return these lines in the first reply or report that leaves the session or subagent that made them.
Save them in the FIS or review report the work belongs to.
For a standalone fix with neither, save them in the commit message when the run commits.
Say so when a choice shows in the result but has no `ASSUMPTION:` line or source.

When the revision a review or approval covered differs from the current one, or is unknown, say so and name the checks and review still due.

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
A rerun proves only the revision it ran on.

## Local evidence

When citing a file at risk from cleanup, record its content hash and mark it local.
Copying a file to preserve it does not permit sharing it.

Before an authorized removal, protect only the cited files it would delete, gitignored files included:

- Verify origin, content and project permissions before copying to fresh, collision-free local paths outside the deletion scope.
- Point each remaining reference at its copy, then open each copy and check it against the original hash without reading the original file.
  Append superseding references where records are append-only.
- On any uncertainty, keep the affected source protected under project rules and report what blocks cleanup and how to resume.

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
