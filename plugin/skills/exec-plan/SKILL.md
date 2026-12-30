---
description: Execute a FIS, or a plan directory with one fresh subagent per story (`--worktree` runs independent stories in parallel) – implement, verify against its own proofs, review, complete on executed proof. Trigger on 'implement this FIS', 'execute the plan', 'run the stories in parallel'.
argument-hint: "[--auto] [--worktree] [--no-full-tier] <path-to-fis | plan directory>"
---

# Execute Feature Implementation Specification

Execute a FIS, or a plan with one fresh subagent per story, verify against its proofs, and complete on executed proof.

## Input

`$ARGUMENTS`, minus flags and any accompanying sign-off evidence, is a FIS (`FIS_FILE_PATH`), or a plan directory or its `plan.json` (`PLAN_DIR` is the directory).

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.
- `--worktree` runs a plan run's ready stories in parallel worktrees.
- `--no-full-tier` selects fast and leaves full to the caller on the final tree.

## Rules

- Before writing, verify the target, actual working copy and branch against project rules and any handoff.
  Stop on mismatch.
- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

### Stop-the-Line

Fix every failing check before delivery, substance and wiring scan hits included.

- Invoke the `andthen:triage` skill if progress stalls.
- Stop on failure only if a repair through the `andthen:triage` skill fixes none of the failing checks.
- Never write `Done` on a broken tree.

### Resolution Ladder

For conflicting artifacts or ambiguity you cannot resolve locally, widen the search to the governing PRD, ADRs, decisions and code before settling on a reading.

- Weigh authority and trust first, and use specificity and recency only to break ties among peers.
- Resolve a conflict across authorities through an approved amendment or a user decision, if available.
- Take a question the sources leave open to the `andthen:architecture` skill for design or the `andthen:spike` skill for feasibility.
  Skip the spike during parallel work on a shared checkout.
- Where neither settles it, take the narrowest defensible reading.
  Record a discrepancy between code and FIS as a Drift Note, and any other reading as an `ASSUMPTION:` line or, if it adds a requirement, a Discovered Requirement.
- Never use a reading to bypass a gate.
- Stop on an open question only when no reading is defensible, naming what you tried.

### Subagents

- Start each subagent with no inherited conversation history.
- Use the named role if installed, else a generic subagent on the session's model and effort.
- Never pin the model or effort in the prompt.
- Keep failed or partial evidence.

Take a subagent's result from the dispatch's return, else the host's blocking wait, else its completion notice:

- never poll for it, because each polling turn re-reads your whole context;
- a progress message is not completion;
- take over its writes only after confirming it stopped or never started;
- as a subagent yourself, wait within your turn, because your final reply hands back the work.

## Workflow

### 1. Route

Read [`plan-schema.md`](../../references/plan-schema.md) § Story prerequisites before routing.
Use the first matching mode.

- **Dispatched story run**: a FIS, where your request says you are a story subagent of an `andthen:exec-plan` plan run.
- **Direct story run**: any other FIS, even with a `plan.json` beside it.
- **Plan run**: a plan directory or its `plan.json`.

Read every file marked for your mode, then follow its procedure to the end.

| File | Dispatched story run | Direct story run | Plan run |
|---|---|---|---|
| [`story.md`](references/story.md), the story procedure | yes | yes | |
| [`plan-run.md`](references/plan-run.md), the plan procedure | | | yes |
| [`between-stories.md`](references/between-stories.md), triage | no | yes | yes |
| [`story-worktrees.md`](references/story-worktrees.md) | | | under `--worktree` |
| [`fis-contract.md`](../../references/fis-contract.md) | yes | yes | |
| Rest of `plan-schema.md` | | | yes |
| [`fis-mutability.md`](../../references/fis-mutability.md), [`verification-evidence.md`](../../references/verification-evidence.md) | yes | yes | yes |

## Follow-up

A dispatched story returns to its caller without `Next`.
A plan run closes per `plan-run.md` Step 4.
In a direct story run, a missing prerequisite at admission or before the `Next` line ends the run on the blocker, with no `## Failed Story Report` and no command.

A failed story's route out is the `andthen:review` skill with `--fix` over the story's changed paths, for correctness and against its FIS, `<absolute FIS path>`, then this skill again on the same input.

For other admission stops, `done` or a `## Failed Story Report`, print one `Next (fresh session):` line for the first match.
Never run it or offer a menu or question.

- **No `plan.json` holds the story** – the `andthen:plan` skill on the tracker item the request named, else on this FIS.
- **The story failed** – its route out.
- **The user chose to revise or amend first (attended only)** – the skill and input chosen at discovery triage.
- **A dependency-ready story is left** – the `andthen:exec-plan` skill on the first such story's FIS, carrying `--auto` when unattended.
- **Every story is `done` or `skipped`** – the plan-level review.
- **Otherwise** – this skill on the plan directory.

Plan-level review uses the `andthen:review` skill on `{plan.json}`:

- **The user ordered it** – omit `--fix` unless they ordered repairs too.
  Whether this run starts it or hands it off, use a fresh independent reviewer session on the verified revision and return its report and findings.
- **Nobody ordered it** – recommend it with `--fix`.
- **This run follows an unattended review repair** – make it a follow-up of that review's report, on its target and lenses.
