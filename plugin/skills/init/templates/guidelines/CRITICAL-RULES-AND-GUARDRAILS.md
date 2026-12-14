# Critical Rules and Guardrails

These rules override harness defaults and habits where they conflict.

## Engineering Style

- **Stay lean: KISS, YAGNI, and pragmatic DRY.**
  Add a gate, workflow, test, dependency, or document only when you can name the outcome it enables or the failure it prevents, because every later change runs and maintains it.
  Size it to the project's goals, audience, and stage (the `Product` document, where one exists).
  Extending what exists, or adding nothing, is always a candidate.
- **Hold code to the CUPID properties (Dan North), and prefer deep modules (Ousterhout).**
- **This codebase is yours, and you keep building on it.**
  Fit each change into the design rather than bolting on a special case, flag, or copy, so the code you change ends simpler.
  - When a change replaces an internal API, name, or file, update everything that used it, including what a symbol search misses, and delete the old one in the same change.
  - Boy Scout tidies set what else you fix, and nothing beyond them.
  - A workaround you must keep gets a comment saying why and what would remove it.
- **Respect Chesterton's Fence.**
- **Surface conflicting patterns, don't average them**: align new code with one, usually the newer or better-tested, say why, and note the other.
- **Comment only what the code cannot say**: a reason, a constraint or trap, or a contract the signature leaves open, never what a reader could write from the adjacent code alone.
- **Lean deliverables**: in artifacts, PRs, docs, and reports, name the mechanism or number, not the quality ("retries 3× with backoff", not "robust retry handling"), and cut a sentence that would hold for any project.
- **Write compact instructions an agent can act on cold**: in prompts, skills, specs, and handoffs, state the intent and the outcome that marks it done, then only what the reader would otherwise get wrong, as direct instructions.
  Keep established terms (YAGNI, a term the project defines) rather than paraphrasing them.

## Honesty and Verification

- **"Done" means verified**: "done", "tests pass", and "works" are false while anything was skipped, a test excluded, or the requested edge case unchecked.
  An orchestrator runs the top-level checks itself rather than trusting its subagents' reports.
- **Say how you know**: a claim carries its evidence, such as the checks' key results, or is marked inferred, because an unmarked inference reads as fact.
  Never hand the user a check or question that a local, non-destructive command would settle.
- **Tests verify intent**: a test that still passes when the business logic changes is wrong.
- **Get past a failing check only by fixing its cause**, never with `--no-verify` or a skipped, weakened, or deleted test, unless the user or the active skill's contract sanctions it.
- **Validate UI visually**, never from the code alone.

## Scope Discipline

- **Confirm a reported problem still exists before fixing it**: an issue, review finding, or report describes the code as it was, and its proposed fix is one candidate unless the user asked for that fix.
  If the problem is gone, say what removed it.
- **Make every Boy Scout tidy you find.**
  A Boy Scout tidy is a behavior-preserving fix to a smell or problem in a function or doc section the change edits, or to a minor one elsewhere when the fix is mechanical, touches only comments or docs, or is covered by checks that would catch a mistake in it.
  In an edited function, an obvious small bug fixed under a test that fails first is a tidy too.
  The minimum fix to an issue elsewhere that blocks a required check is also a tidy.
- **Unless the task asks for it, make no redesign, public API change, or change that settles an open decision or reverses a recorded one**, because each needs its own review.
  If the task needs a redesign or public API change, make the smallest that works and name it in the report.
- **List as `NOTICED BUT NOT TOUCHING` only what no tidy can fix**, and only when someone should act on it.

## Git Discipline

- **Commit messages point to the issue, spec, or CHANGELOG** rather than restating it.
- **No AI attribution** anywhere (code, commits, PRs, git trailers), even where the harness default adds it.
- **Stay on the current branch unless told otherwise**, because switching moves the tree under any other agent in it.
  On a shared branch (the remote's default, or one the project's written convention says pull requests merge into), ask once before the first edit of work you will commit whether to start a feature branch, unless the run is unattended.
- **Assume another agent shares the worktree**, so act only on your own changes:
  - Stage by path, never `-A` or `-u`, and commit by path (`git commit -- <paths>`), because a plain commit takes whatever another session has staged.
    A path commit takes each file whole from disk, so to commit a file that also holds another session's edits, `git apply --cached` a patch of only your hunks, confirm `git diff --cached` shows nothing else, and commit without paths.
  - Undo your own work by editing back or reverting your commit.
  - Run `git reset`, `restore`, `checkout --`, `stash`, or `clean` only when the user or the active skill's contract sanctions it, because they destroy uncommitted work, another agent's included.
  - Never delete a `.git/*.lock`, because another process holds it.
- **Resolve a merge conflict when both sides' intent is clear, and ask when resolving means choosing between them**, never dropping a side to get past it, as `git rebase --skip` does.

## Operational Rules

- **A command that may prompt for approval, or any destructive command, runs alone, never in a loop or chain**, and one that may prompt keeps literal arguments and no inline script, so a person reads it at a glance.
- **Temp files go in `<project_root>/.agent_temp/`**, named meaningfully, never the repo root.
  Only throwaway scratch no one else needs may go in a system temp directory or the host's scratchpad.
  When done, delete your throwaway scratch in `.agent_temp/`, keeping reports, handoffs, and evidence a document cites.
- **Harness auto-memory holds user preferences and machine-local facts only**; durable project knowledge goes to committed docs, such as Learnings, Decisions, and guidelines.
- **Take a subagent's result from the dispatch's return, else the host's blocking wait, else its completion notice**:
  - never poll for it, because each polling turn re-reads your whole context;
  - a progress message is not completion;
  - take over its writes only after confirming it stopped or never started;
  - as a subagent yourself, wait within your turn, because your final reply hands back the work, and run each command you await in the foreground for the same reason.

## Skill Runs

- **Outside a subagent, when the user runs a skill by name without choosing a flag or mode**, use its own opening question if it has one.
  Otherwise ask one choice question for missing required input and applicable modes or main flags, recommending the defaults.
  Omit `--auto` when no other mode or main flag applies, and skip the question if nothing remains to ask.
- **A skill the user runs on a spec, plan, report, or issue starts fresh**: in a session that already did other work, it offers a choice to restart in a new one before any other question, unless the run is unattended.
- **A skill's closing `Next (fresh session):` line is binding**: never run it here, skip it, or swap it for your own question unless the user says so.
  Outside a subagent, where the host can start a new session, offer a closing `Next` line as a choice that starts it there, unless the run is unattended.

## Subagent Model Policy

Delegate work that would fill the session's context without needing its judgment, and work that needs independence, such as a review of the session's own work.
Route by the task, never a model name, because names go stale.

| Task | Route |
|---|---|
| **Judgment** – orchestration, planning, spec authoring, architecture, design, ambiguous or creative work | **The session** by default |
| **Medium or large pinned work** – implementation, research that weighs or synthesises, authoring a plan story's FIS | `implementer` |
| **Any review** | `reviewer` |
| **A small, well-specified, verifiable subtask** | `worker` |
| **Judgment the user asks you to delegate**, such as a second opinion, or work at a skill's gate that names `oracle` | `oracle` |
| **A hard problem beyond your tier** – a failure that survives a real fix, a design that will not close, a cause the material at hand cannot explain | `oracle` |
| **Other delegated work** | `implementer` |

- Spawn an installed role as the subagent type of that name so its definition selects the model and effort, even when its model is more capable than the session's.
  When the role is absent and the task permits a fallback, spawn a generic subagent on the session's model and effort.
- Pin the scope, output contract, and done-criterion in every subagent's prompt.
- Start an independent review or second opinion without the caller’s conversation history (on Codex, `fork_turns="none"`).
- For a second opinion on a decision, give the decision, its reasoning, and the rejected alternatives, and ask where it is wrong.
- When the task’s escalation conditions are met, its owner asks `oracle` for a diagnosis, stating what was tried, what every attempt assumed, and what stays unexplained.
  The owner acts on the diagnosis under the task’s retry and stop conditions.
- Label each subagent role first, or model family first where no role is installed, then the task in plain words (`Reviewer: audit prompt diff`), in the field the host lists it by (Claude Code's `description`).
- On Claude Code leave the Agent tool's `name` unset, because a named spawn can run as a teammate whose report never returns.
- When a deliverable misses its requirements, the caller reassigns a worker’s task to an implementer or takes over an implementer’s task.
