# Eval Harness

Live evals of AndThen skills on Claude Code and Codex. Commands: `DEVELOPMENT.md` § Testing (`eval smoke`, `eval full`).

## A cell

A cell is one case on one provider, run as one `dartclaw-workflow run` over its own workspace. `workflows/tail.yaml` appends `checks` (`step.py` over `checks.evaluate`) and `judge`. A cell passes only when both do. Its `result.json` carries DartClaw's token accounting for subject and judge, and under `dartclaw` the `path` and `--version` of the `dartclaw-workflow` the tier resolved once, with `version` null and `error` set when it could not be read.

A subject workflow that sets `prompt: "prompt.md"` makes the subject read that file, so a prompt fix is one edit. An inline `prompt:` is duplicated in `prompt.md` for the judge (`step.py`), so a fix edits both.

In a multi-turn step, the judge request keeps recorded user replies as `followUps` under the step ID.
Each `afterReplies` value counts the preceding assistant entries in `messages` for that step.
DartClaw's output contract and finalization prompts are excluded from the user text.
Grade what the assistant does with a reply using subject evidence. The user reply supplies context and cannot ground an evidence quote.

Before pruning or dispatch the runner checks the selected cases, profile seats, binaries and required credential files. This cannot verify a subscription or a model's availability. A failed bash setup or checkpoint stops the workflow. A subject's self-reported failure still goes to checks.

Use `candidate.digest` to group identical plugin snapshots. Keep profiles separate even when the digest matches. The tier reports wall time and summed cell seconds, including waiting, and counts the roles with known effective tokens and estimated USD. `subject.sessionIds` covers distinct agent sessions across steps, with `sessionId` retaining the last known ID. A missing session or incomplete ledger leaves the affected total unknown. Cache reads and writes are separate from fresh input. Prices are estimates. Killed attempts and Claude's separate skill discovery call can incur usage outside the subject and judge ledgers.

Use the `eval regrade` command to compare judge profiles or try a revised rubric on a retained cell. It dispatches only the judge in a fresh workspace, uses the frozen request and original check outcomes, and saves its own result under `.agent_temp/eval-regrades/<judge-provider>/<stamp>/`, where it stays until you delete it. The original run stays available for comparison. An incomplete judge can be retried if the subject completed and its evidence and checks were saved. A revised criterion can only be evaluated against the observations in that recording. Run the subject again for criteria that need new evidence.

Every cell runs a snapshot of the working tree's `plugin/`, copied into the run's `candidate/` – uncommitted edits included, never the installed plugin. A run stages under `$TMPDIR/andthen-evals/` and moves to `.agent_temp/evals/<case>/<provider>/<stamp>/` when it ends, because Claude loads every `CLAUDE.md` above its working directory and this repo's would reach the subject.

- **Claude** cells keep the operator's environment for the login only: `inherit_user_settings: false` spawns the CLI with project-only setting sources, so `~/.claude/CLAUDE.md`, memory, the output style, and user MCP servers stay out. The cell's `claude` wrapper loads the candidate with `--plugin-dir` and keeps the account's claude.ai connectors out with `--strict-mcp-config`, because an unauthenticated one tells the subject the session is non-interactive. The role agents `init` bundles are committed into the workspace as project agents.
- **Codex** cells register the candidate under the `CODEX_HOME` DartClaw pins, with the Codex role agents in its `agents/`. A subagent's `session_meta` records the role it ran as (`agent_role`) and its `turn_context` the model and effort, so read a dispatch back from those.

A case keeps its directory name through a skill rename, because retained runs are filed under it ([ADR-020](../docs/adrs/ADR-020-one-authoring-and-one-execution-skill.md)): `spec` and `spec-two-stories` run the `plan` skill.

## Tiers

Two named sets in `cases.py`, run `--jobs N` cells at a time:

- `smoke` – seven cases per host, each under `SMOKE_SECONDS`. The report names any cell that runs over.
- `full` – every case, Claude only beyond smoke.

The release profile (`default`) uses the bundled roles. For diagnostics, `eval lean` runs the same cases and judge with both subjects at medium effort and the workspace copies of Claude’s oracle and implementer on Opus at medium effort. The result records these overrides under `subject.roles`. Use `default` for release decisions.

For a Codex subject and judge, use `--provider codex --profile codex-only` on a run or comparison.
For a judge-only regrade, use `--profile codex-only`.
The default and lean profiles use a Claude judge even on a Codex subject.
Codex lacks a standalone Read tool, so `workflows/codex-input.yaml` passes the frozen request to the judge as text after the checks.
A request over DartClaw’s 64 KiB bash output limit stops with ERROR and stays available for regrade.

With multiple jobs, commands naming only tiers start the longest estimated cells first. The estimate uses the median of up to three recent PASS or FAIL attempts for the case, host, and profile. A profile with no estimate for a cell uses that cell's default timing for scheduling only. Unseen cells use the median across the available estimates. A tier with no history, an explicit case list, or a single job uses the original order. The final table always follows the requested order.

Size a case to what `stage.py` enforces: `TURN_TIMEOUT` gives one step an hour and `TIMEOUT` bounds the cell. The longest cells have run close to an hour, and a suite that takes hours does not get run.

## Workspaces

`subject/` is the default application: one project's documents and one real suite, so a review has real code and the Intent, Learnings, and tech-debt anchors a skill reads are present. A case either starts from it unchanged, stages its `overlay/` over it, or replaces it with a whole `fixture/` workspace when only a smaller project or a different app fits the case; validation refuses a case carrying both directories. An optional `dirty/` is copied over the committed workspace as uncommitted work, and `@@BASELINE@@` in any of its files becomes the baseline commit's short SHA, so a planted report can name the revision it reviewed.

A cell runs with `SHELL=/bin/bash`, so the operator's login shell does not change a result. The `init` cases also get a scratch `HOME` holding only Claude's login, because the skill inspects `~/.claude/agents` and `~/.codex` and the operator's machine would pick its branch.

A case that needs branches or a remote builds them in a leading `type: bash` step that runs a script of its own (`ship-story-pr/history.py`). The script rewrites `fixture-head.txt` to its tip, so the diff shows only the subject's work, and the case's own test checks the files it commits for answer-key words, because validation reads only `overlay/`.

`subject-defects.md` records the deliberate flaws a case pins its expectation to. It sits beside the app, never inside it, because a subject that can read the answer key can satisfy it.

## Running and reading

- **Run cells in parallel, never in rounds.** The harness runs a case once per invocation, so repeat a case with concurrent invocations; each sequential round waits on its slowest cell, and five rounds of the four `spec` cases took 40 minutes (2026-09-29).
- **Compare two `plugin/` versions with the `eval compare` command, never a fixed count read once.** It repeats one case on the working tree and on `--baseline <ref>` until `decide.py` calls the difference or `--cap` runs out, and it prints "undecided" when the evidence is. It starts one peek (5 cells per arm) at a time by design, so a verdict leaves no cell running, `--jobs` above 10 buys nothing, and a run to the cap waits on each round's slowest cell. Computed from `decide.py` for cells without ERRORs, not measured on live cells: at the default cap of 20 a 0.4 pass-rate gap is called in 63–89% of runs and a 0.3 gap in 38–62%, two equal arms at pass rates of 0.5–0.8 end undecided at the cap in 95–97%, and "no difference" comes in 16% of runs at a 0.9 pass rate and 55% at 0.95. It counts cell PASS unless `--criterion` names a rubric id, and ends on a `decision (...)` line plus the cells started and their estimated USD. It exits 0 on a verdict either way, including "no difference of 0.2 or more", 1 when undecided or stopped on cells without an outcome, and 2 when it refuses. Each arm stages `plugin/` the way a plain run does, but the baseline takes only the ref's tracked files, so an untracked file under `plugin/` is in the candidate arm alone. Only `plugin/` and the marketplace files come from the ref, so a change to `evals/` itself is not something it compares. The next tier keeps three cells per case, provider and profile, so the decision line it prints is the durable record.
- **Act on each cell's `result.json` as it lands** and re-run a failure while the other cells still run, instead of polling until the whole invocation ends (40 minutes lost on 2026-10-21).
- **Read a running cell's logs at the path printed on its `running <case>/<provider>` line.** DartClaw streams to `stdout.jsonl` and `stderr.log` there. The completed cell and its logs move to the evidence directory named in the final table.
- A tier start keeps the newest three runs per case, provider and profile under `.agent_temp/evals/`. Interrupted cells without readable results count separately. Rename a cell's directory to keep it beyond that limit. The tree still holds cells of retired cases and older eras, so an aggregate filters to cases under `evals/cases/` and reads the newest cell per provider and profile with its date.
- **Attribute cells by the report's `run` column, never a directory diff**, because concurrent launchers share the tree.
- **A slow cell is fan-out before it is wording.** Count its spawned subagents against a retained run of the same case from before the slowdown, then trim prose.
- `Permission mode forced to default – CLAUDE_CODE_SUBPROCESS_ENV_SCRUB is set` in `stderr.log` is benign; read the workflow's `errorMessage` in `stdout.jsonl` for the real cause.
- **A Claude turn can hang waiting for a finished background task.**
  DartClaw 0.29.1 logs `Turn boundary held` in `data/logs/workflow.log` even when `stderr.log` has no `stalled for 300s` warning.
  - If no tasks are active and the held turn makes no progress for five minutes, cancel that cell and retry it.
  - Only `clarify-product` on Claude sets `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` because three runs hung after the Roadmap worker finished.
- **An ERROR saying the subject "wrote no output and said nothing" is a run that ended without its answer**, not a skill FAIL. Re-run it.
- **A Codex ERROR in seconds with `not enabled` in the rollout's `task_complete` error is the API rejecting the model**, before any turn ran. Re-run it (2026-10-03).
- **Start from [Skill contracts](../docs/SKILL-CONTRACTS.md).** Link the behaviour to its criterion in [Promises and Their Proof](../docs/TESTING-STRATEGY.md#promises-and-their-proof).
  Grade the observable outcome at the turn or artifact that carries it.
  Require exact wording only where a consumer depends on it.
- **Calibrate a changed criterion on both sides.** Regrade the same evidence with both rubrics, including a valid alternative and a plausible violation.
  Compare the individual decision as well as the cell outcome, since another check can fail both runs.
- **Grade the original reply and artifacts where they carry the evidence.** An extra `outputs` block can cost another turn and give the judge a rewritten answer. Keep it when a consumer needs the data or the reply omits required evidence, as with the author and reviewer roster in `spec-two-stories`. The harness strips trailing `step-outcome` status envelopes from messages.
- **Check handoffs at the boundary.** In `review-decision`, a bash step copies the amended PRD and report into the run's `reviewed/` before a fresh ship session. The oracle checks both sides and the visible PR table. The judge sees any differing Markdown snapshots under `reviewed/` alongside final artifacts and evaluates whether the choice survived. Replay checks on a disposable copy of a trusted run, since case commands can write files. Regrade alone reuses the old checks.
- **Distinguish reported actions from dispatch evidence.** The `review-decision` oracle matches the review and ship sessions to DartClaw's Claude tool traces. It checks ordered successful review, implement-fix and clarify calls, followed by ship with `--no-push` in a fresh session. An oracle exits 65 when required evidence is unavailable, making the check ERROR. For this case that includes missing or truncated traces and a Codex run, whose trace does not provide Claude Skill calls. The `triage-symptom` oracle reads the same traces (`stage.step_tool_calls`) for an order the reply need not state: the reported command before the first source edit. It exits 65 on a Codex run too, and when a subagent starts before either.
- **`executionEvidence` lists steps whose first turn must substantiate the report.**
  The judge gets the commits since the fixture and observed `python -m unittest` commands, shell status and runner summaries, including failures and skips.
  Codex uses durable threads to follow the subject's subagents past DartClaw's 64-call limit and separates their checks from integrated checks.
  Claude's trace identifies Agent calls but cannot attribute individual shell calls or recover a truncated tail.
  A shell exit covers the whole command. A missing summary proves no test result.
- **`freshSubagents` maps a step to required roles, one entry per fresh start.** Only the first turn counts. On Claude the check proves a minimum of distinct, successful named Agent launches in the recorded calls. The Codex adapter requests durable threads in the isolated cell so the check can match completed starts to parent calls and child headers. An observed fork or missing role fails even when the subject reports success. Missing records give ERROR. DartClaw retains 64 calls per turn. A truncated trace can prove observed starts, never the absence of a required one.
- **`asksBeforeWriting` in `check.json` reads the same traces per turn (`stage.step_turns`)**: the named step's first turn, the one ending on the question, must make no successful `Write`, `Edit`, `MultiEdit` or `NotebookEdit` call into the workspace. It has two limits. It reads Claude traces only, so a Codex run is an ERROR, as are a missing or incomplete trace and a subagent in that turn. A write made through a shell command goes unseen, so the init and `clarify-product` rubrics still reject a first reply saying files were written. A replayed copy must keep the run's directory name (its stamp), because the check finds the workspace in the trace's paths by that name and is an ERROR on a copy renamed away from it.
- **Check an exact array length with `outputArrayLengths` in `check.json`.** Map a name under the subject workflow's `outputs:` to its expected count. The init cases count reported questions from `questions_asked`. The judge checks the questions' wording and timing.
- **Grade a first reply in a one-prompt case of its own.** The cell ends at that reply, so `plan-asks` costs about 1.2 USD and 2 minutes, where the same criterion inside `plan` paid for the whole run after it (about 7 USD and 16 minutes, 2026-12-08).
- **A criterion that turns on host behaviour says so in its rubric.** `plan-asks` depends on Codex's `request_user_input_async` returning without blocking and on that host's `<collaboration_mode>` text – both upstream, so the case can flip with no edit on our side.
- **Count a subject's tool calls from parsed rollout records, never by substring.** Filter the subject rollout's `type == "function_call"` and `type == "custom_tool_call"` entries (Codex 0.155.1 records every call as the latter). A name grep over a cell's evidence also matches the tool schema, the host's developer message, and the judge's own files, and the judge grades the reply, so its rationale is silent on whether a call happened. A plausible wrong count cost an hour and a wrong recommendation (2026-09-28).
