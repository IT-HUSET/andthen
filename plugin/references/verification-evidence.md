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
Omit empty optional categories and repeated detail outside required formats.
Keep proposals open with source and decision owner.
Reconcile choices against current requirements and decisions before summarizing.
List only current choices and report human corrections separately with sources.

For independent choices affecting behavior, risk or review, include role, source, reason and concrete effect in the first half of `ASSUMPTION: <choice> – <what would change it>`.
Return them at the first handoff, including from subagents.
Save them in the owning artifact or, for standalone fixes without one, the permitted commit message.
Flag missing records.

Name the actual branches and revision at each confirmed delivery stage.
Distinguish local edits, commit, prepared work, local PR draft, push, hosted PR (including draft) and merge into its actual target.
Deployment needs separate evidence.
Name decision authority and any approval by action and revision.
If review, handoff, tip or host revisions differ or are unknown, report changes, missing checks and review still due.
Use proof and approval only within their verified scope.

Name each check, tier and skip reason.
Include build status, test pass/fail counts, lint/type errors and warnings, visual results for UI and any runtime checks.

For each outcome give the actual check, result and checked revision (identify uncommitted changes), or the gap.
Separate logged but uncited runs, explicit skips and unconfirmed history without logs.
Flag access and rerun limits separately.
A rerun proves only its own revision, never past execution or test order.

## Local evidence

When citing a file at risk from cleanup, record its content hash and mark it local.
Preservation grants no sharing rights.

Before authorized removal, protect only threatened citations, including ignored files:

- Verify origin, content and project permissions before copying to fresh, collision-free local paths outside the deletion scope.
- Update surviving references and reopen each against the original hash independently of the source.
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
