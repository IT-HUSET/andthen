# Decisions: Execution

Rationale, evidence, history, and reopen conditions for the **Execution** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## `--auto` is the only unattended trigger

A host with approvals off does not count, because a host that cannot prompt still leaves the caller free to read the reply. A project-rules "never ask" line is no substitute either: attended sessions read the same file.

A 2026-09-25 change removed the flag and named the caller sentence `This run is unattended: no one can answer until it ends.` instead; its own acceptance gate reverted it two days later, when the `plan` and `architecture` eval cases failed with the sentence in place of the flag. It cost more surface than the flag it replaced (a definition, two disambiguating sentences, a load line in ten skills, and a test pinning them) while hosts still inferred the mode from context, and the load line made attended `implement-fix` read the unattended rules and stop on a trivial question.

Reopens if a caller needs the mode without control of the argument line.

## No skill settles questions its own text asks

`unattended-runs.md` carried a § Headless-First naming four skills (`spec`, `exec-spec`, `triage`, `simplify-code`) that answered routine questions themselves even in an attended run. That set was the set which had linked the retired `automation-mode.md`: a packaging fact about where the `--auto` rules lived, read as a statement about who should ask. It contradicted `spec`'s two ask points and `triage`'s "asked once, recommendation first", and the other two carry no ask contract for it to override. On the `plan` eval it cost the ask it was meant to preserve: attended, no flag, Codex settled the PRD's self-contradiction itself in 3 of 3 runs, Claude in 2 of 3.

Reopens if an executor is measured stopping on a question its own text does not ask.

## A question goes where the run stops for it

Codex's `plan` run asked all four contested items through `request_user_input_async`, a channel that does not end the turn, slept 50s, got `{"accepted":true}` with no answers, and finished on a report. The reply a caller read showed a settled plan, and the four unanswered items shipped as specified behaviour.

The old test was suitability ("where it fits", "suited to the question"), which a multi-choice tool with a preselected recommendation passes perfectly; turn-holding is the property that matters, and it is host-agnostic. Turn-holding is not sufficient, because it is a property of the host's tool and the model judges it wrong (Codex reached for the non-blocking channel in 15 of 15 cells), so the duty is stated about the run's own output and binds whichever channel carried the ask. That is a clarity edit, not a fix: measured 0 of 6 on Codex, where `<collaboration_mode>` licenses continuing whatever our text says. It is a host limitation, not a wording defect, which is why a Codex `plan-asks` failure is recorded as such and there is no third wording attempt.

The five ask sites disagreed before this: `tracker` and `architecture` required an answer before proceeding, `clarify`, `preflight.md` and `plugin/README.md` did not. `tests/test_unattended_runs_load.py` now pins every site that routes an ask to a structured tool (five at 2026-09-28).

"Only where" restricted the tool without preferring it: on 2026-10-04 a Claude Code `plan` Preflight bound to "one sitting" put twelve items in the reply, past `AskUserQuestion`'s four per call, so every site now prefers the tool and every batching site splits a round over consecutive calls.

Separately and not fixable here: DartClaw's Codex adapter accepts that call and neither delivers an answer nor surfaces the request, so on that host the channel is a dead end.

Reopens if a host offers a non-blocking channel that does reliably deliver.

## What a skill asks up front and offers at its close lives in the critical-rules starter, not in each skill

Asked for on 2026-11-24, so a person need not know a skill's arguments or paste a `Next` command into a session they open by hand.
A per-skill version was built first: a flag offer in each `## Input`, and the `Next` offer in each `## Follow-up`.
It passed an `oracle` second opinion and two skill-reviews, then gave way to two lines in the starter, because the behaviour is one cross-skill rule.
Per skill it was a no-op in five skills, and in four it was a second rule beside Step 1's mode ask.
The trigger is a run the user starts by name, a slash command or a `$` mention, with no flag or mode chosen, so a path alone, as in the `exec-plan <plan.json>` a `plan` run's `Next` line prints, still asks; naming any flag, `--auto` included, marks the run as configured, and a mode or flag the request names in words counts as one.
A skill the agent picks from a request's wording, such as "review the auth diff", does not ask, because the words already carry the user's intent.
It never fires in a subagent, which reads its dispatch prompt as the user's turn, in an eval cell, which loads no starter, or where another skill invokes it, as `now-what` does after its own `Run it?`.
A scripted attended run, such as `claude -p "/andthen:review src/"`, now stops on the question, because `--auto` is the only unattended signal.
The first starter trigger, an input with no default, fired only where the skill asked anyway, because `review`, `testing`, `describe`, and `simplify-code` default their mode or input; it gave way on 2026-11-25, because the user wants a skill to ask rather than take a default.
The second, a run without arguments, gave way on 2026-11-26, because a path counts as an argument, so `exec-plan <plan.json>` never offered `--worktree` (oracle, 2026-11-26).
Only a mode or flag that applies to the input is offered, so a single FIS is not offered `--worktree`, a plan-run flag, and a skill with nothing to choose, such as `handoff`, runs without a question.
When `--auto` is the only applicable option, `implement-fix` and other skills skip the mode question and ask only for any missing required input.
Each default is recommended, so it stays one choice away, and an input with a default is not asked for.
In a session that already did other work, the fresh-session offer below comes before this question, so a restarted run asks it once, in the new session.
A skill with its own opening question, as `init`, `now-what`, `architecture`, `domain`, and `ui-ux-design` have, keeps it, so the run asks once (oracle, 2026-11-25).
The `Next` offer stays out of subagents, because a review a subagent runs hands its next step to its orchestrator and Claude Code filters its question tool out of them.
There is no "here" option: `simplify-code`, `implement-fix`, `review --fix`, and a plan run hand off to a reader who did not write the change, and their lines are printed, never invoked.
The rule says "choice question", not "structured user-input tool", because `tests/test_unattended_runs_load.py` would otherwise pull the full ask contract into the starter, which loads every turn and must stay compact.
Accepted: only projects or users that adopted the rules get either line, and on a host that cannot start a session, such as the Claude Code CLI, the printed line stays the whole hand-off.

Reopens if users ask to run a hand-off that is not a review in the same session, or on a run that puts an offer in its reply.

## An assumption records a choice left to the run

The old wording keyed an assumption on a question "nobody answered", which the run certifies about itself: Codex closed the `plan` case with "Unanswered choices … are recorded as assumptions in the specs", having asked nothing. Asked-then-unanswered is a fact about the transcript, so it can be checked, but only if "asked" means the run stopped for the answer: a question sent down a channel the run continued past satisfied the weaker reading, which is how six Codex cells wrote their own choice into the specs.

Both `unattended-runs.md` and `preflight.md` tie an unanswered question to the run stopping for it.
Preflight's asking reply answers nothing because a question behind its own recorded answer reads as settled.
The separate route for nonblocking items is recorded under [Preflight closes, never holds](authoring.md#preflight-closes-never-holds).

## A decision never stops a run

`BLOCKED:` is defined once in `unattended-runs.md`. The dropped markers and per-skill trigger lists had no reader: nothing parsed them, and DartClaw reads its own step-outcome envelope.

Reopens if an orchestrator needs a stop reason beyond `BLOCKED:` versus failure.

## `exec-plan` never stops on FIS detail

The FIS is the executable brief, and authoring polices its detail. The orchestration stops that remain are unresolvable provenance, unfinished dependencies, missing required input and an unsafe action. For a foreign change overlapping the story's hunks, only the commit has to stay separate, never the work.

## No edge-case knobs, no strictness blocks, one verification run

Reopens on a case a frontier model running in the repo cannot handle without it.

## Plan-bundle paths start at the project root, not the git root

The 2026-12-01 lab audit ran a project one directory below its git root: `plan`, `exec-plan` and `review` wrote project-root paths against "repo-root-relative", and a run that followed a git-root reading needed a FIS Constraint to tell document paths from `Verify` targets. "The code root is the git root" retired `--code-dir` (`17544a4`) and never set this base.

Accepted: a sub-project bundle cannot cite a file outside its project root, and a `Plan:` trailer repeats across sub-projects that share a feature directory name and story id on one branch.

Reopens on a trailer or tracker-identity collision seen in a run, or a plan that must cite across sub-projects.

## A plan run hands off the plan-level review

The hand-off works because `implement-fix` already owns review → fix → closure, including findings the per-story review left open.

Reopens on evidence that a fresh-session review misses cross-story defects the run session caught.

## A plan runs story by story by default

Adopted 2026-10-17. Discoveries go into the unstarted FIS before the story's commit, as a plan run does between stories, because the next run treats an uncommitted edit to its own FIS as foreign. Story by story pays one full tier per story where a plan run pays one on the final tree. `plan --auto` prints the first story because `--auto` makes the authoring run unattended, not the execution, and a runner that chains `Next` lines still finishes the plan.

The pause is where a person adjusts the spec ahead (2026-10-19): a yes to a contradicting or scope-changing discovery makes the `Next` line that revision, `plan` with the discovery in its request (since `plan` has no re-entry handling), or `clarify`'s amendment. Attesting inherited Discovered Requirements puts them in front of the next story's reviewer.

Reopens on evidence that the pause between stories catches nothing a plan run's discovery triage would not.

## Each story is simplified before the next builds on it

Adopted 2026-10-18, replacing the once-per-plan pass in place since rc.4. A story run simplifies after its commit, a plan run after each story. The pass runs per story because an agent adds code but never volunteers repair. The premise changed, not the evidence: the once-per-plan pass assumed no reader between stories, which the story-by-story default ended. Its cost argument stands, one pass per story. Its duplication argument holds only for parallel siblings, which the batch pass sees merged, because a sequential pass sees every earlier story in the tree. `implement-fix` skips it because its trace test edits back any hunk no finding maps.

Reopens on shipped duplication where an earlier story's code repeats a helper a later story added: that story's pass may not edit the earlier code, so only the reader and the plan-level review catch it.

Amended 2026-12-08: the pass moved inside the story, after its last task's `Verify` and before its Direct Checks, proofs, and review, scoped to the lines the story changed and committed with the story. Before, its edits landed after the review, unreviewed, and one DartClaw 0.29 pass changed behaviour. The per-batch pass under `--worktree` went with it: 19 passes found no duplicate across stories, the plan-level review found 5 of 5, and whole-file edits in parallel worktrees raise merge conflicts. Under `--worktree` the fast tier now runs on each merged batch, the check that had served only as the batch pass's baseline.

## The `Product` document is read where scope is chosen or the result validated, never where code is transformed

`plan` already distilled what binds, and a behavior-preserving or finding-bounded change cannot choose scope; the review after a transforming step catches an accidental breach. An inline request adds the Non-Goals because no spec distilled them.

Reopens on a run where a transforming step shipped a change the `Product` document forbids.

## A fresh-session hand-off says so in the line it prints

The line takes the first case of the skill's Follow-up that applies. The Architecture document's Conversation Boundaries map is for maintainers; the user sees only the printed line. 0.x carried clean-session tips, 1.0 trims dropped them, and a 2026-09-24 manual `plan` run closed on a bare `exec-plan` command. One shape, because a 2026-10-02 audit found two: `clarify` and `plan` printed prose that does not paste. It also found menus in `ui-ux-design` and `review`, and `decide` and design reachable only by an aside.

2026-12-07: `clarify` may print one `Or:` line under its `Next` line: at feature scope offering `decide` where the PRD leaves open a technical choice that binds beyond the work or is costly to reverse, at product scope offering `domain` where the interview named several teams. `decide` is the `Next` line only when the user asked to compare options or a PRD row reverses a recorded decision, because in the 1.5.0 newcomer run that single line cost 21 questions and $10.87 before planning started. Whether users take the `Or:` line is untested.
2026-12-07: at product scope `clarify` also offers `decide` on an `Or:` line where the `Product` document leaves open a technical choice every feature builds on, so both product-scope `Or:` lines can print, and a `decide` run that served the `Product` document closes on the Roadmap's first line.
2026-12-14: `clarify` never weighs a technical choice inside the interview: it stays an Open Question on the `Or:` route above, because technical decisions follow the requirements, and in an observed run a subagent scored such a choice inline with criteria weights the user never set. A question only someone else can answer stays an Open Question marked `For:` with who answers it, and the run closes on `clarify` to run with their answers, as an ordinary amendment. A 2026-12-11 mid-interview pause that handed a technical choice to `decide` and back was withdrawn before release, with the pause marker it needed.

Reopens if a host starts skill hand-offs in a fresh context on its own.

## The `Next` line outranks a host's keep-it-here default, through the critical-rules starter

On 2026-11-25 an arch-site run (issue #23), in a Claude desktop session that had spent its context on research, ran `exec-plan` there on the user's "Start with #23", hand-wrote a one-story `plan.json` to pass admission, and closed on its own "ship now or keep building?" instead of the `Next` line, skipping the plan-level review.
The desktop system prompt keeps follow-up work in the session and asks one decision in its end-of-turn box; nothing in AndThen said which wins, and the user's starter copy lacked the 1.4.0 `Next` offer.
The precedence lives in the starter, whose header already overrides harness defaults, plus "never a menu or a question of your own" at `exec-plan`'s close, the one close site that lacked "never a menu".
A clause at every close site was rejected (oracle, 2026-11-25): it reverses the starter-only decision above on evidence that does not reopen it, because the failing run had a stale starter, not none.
The fresh-session offer covers a skill the user invokes on a spec, plan, report, or issue, the inputs a `Next (fresh session):` line hands over, so it names no skill; `handoff` and `now-what`, which work on the session itself, take none of them. A first version named `exec-plan` alone, which the user found odd in a cross-skill rule (2026-11-25).
It is an offer, not a refusal, because a decision never stops a run, and it binds only a run the user starts, so `now-what`'s in-session route and `--auto` runs are untouched.
A FIS no `plan.json` holds goes to `plan` on the tracker item the request named, else the FIS, because `plan` writes the plan beside a FIS it has reviewed and a story run never writes the schema; that admission stop used to fall to a dead-end `Next` line.
Accepted: non-adopters get only the skills' "never a menu", and no eval runs the desktop host, so whether the wording beats its prompt is unverified; `plan` on a hand-written FIS re-authors it and may write over it, inferred from its Output rule, not run.

Reopens if an adopted starter still loses to a host's keep-it-here default in a recorded run.

## Per-story parallelism is plain git in the run session, not AndThen scripts

A worktree comes from `git worktree add`, one per story of a batch of the wave, merged per return. Each story carries its code, FIS appends, and its own `plan.json` row, edited in place so sibling rows merge cleanly and nothing is reconciled. A failed story reports the conflicting paths. The flags and the `merge-resolve` squash protocol were dropped because Agent Teams is host-experimental, and squash was what made rollback, the `Squashed-story:` trailer, and `branch -D` necessary.

## The `ops` skill and its script are retired

The one-writer rule closes the 0.14.4 concurrent-writer collision (`e5202ed`) without reconciliation code, since no copy of the file has two writers at once. A story run of `exec-plan` (direct on a FIS, or a plan run's story subagent) writes `status: in-progress` before its first edit, then at Step 4 `fis`, `completedTaskIds`, `verified: {at, summary}`, and `status: done`. Under `--worktree` the row is edited in place (2026-09-29): a review found no silent rule whose absence yields a row that fails validation or is misread (serialisation layout is valid either way, only two hand-started direct runs in one tree could race), and each story run loads about 620 fewer words. Reopens if a story-written row fails validation or is misread on a recorded run.

No script parses an agent-read document (FIS, Index, Key Dev Commands, Learnings) for meaning: each parser pinned its document's shape (the Index could not stop being a table, a FIS bullet could not gain a word before its id), and that cost was paid on every edit of the document. No validator for plans or models: none caught anything on a recorded run, a dangling FIS pointer surfaces when the FIS is opened, and producers check their candidate against the schema shipped beside its reference. Reopens on a run where a hand-written row breaks execution or a consumer refuses a model.

## `exec-plan` carries minimal resume text

The lines that stay: a re-run's own edits are not foreign, because finishing an interrupted story is the Resume need's main path and `RESUMED_STORY_FINISHES` grades it; a failed worktree story keeps its branch and worktree, and a rerun resumes on them, because a new worktree beside them can lose the story's work (2026-09-29, narrowed 2026-12-19 at the maintainer's word).
Withdrawn 2026-12-19, as recovery text whose absence is visible rather than destructive: the review and fix of a failed worktree story running in its preserved worktree.
The line that a resumed `story/{id}` may be a descendant of the base had already left the skill text.

1.6.0's story S03 added recovery steps for an interrupted run (matching worktrees, the stopped writer, lost returns) from a spec outcome, though no recorded re-run had lost or duplicated work; they were withdrawn before release under this decision, and the Cookbook carries the user's recipe (2026-12-17).

Reopens on a recorded re-run that loses or duplicates work.

## Unattended remediation settles decisions and repairs findings within the authorized scope

The reviewer's `Fix` bar is unchanged, but an unattended run has nobody to answer the list an interactive `implement-fix` returns, and 1.0 runs left `Note` and `NOTICED BUT NOT TOUCHING` items piling up unread. An attended run lists every `DEFERRED` finding with its blocker and remedy, because the backlog should not grow without a human choosing it (2026-09-29).

In 1.5.0, pausing for an owner decision left unattended remediation unable to finish. The mode now delegates in-scope choices, records each choice as an `ASSUMPTION:` with its rationale, and uses the owning skill when the requirement or decision record needs to change. Scope and verification still govern which work can land.

Reopens if an eval shows it applying marginal observations.

## A change tidies what it finds

A tidy is a behavior-preserving fix in a function or doc section the change edits, or a minor mechanical or check-covered one elsewhere, or an obvious small bug in an edited function fixed under a test. The 0.15.1 default of surface-don't-fix sent a smell the implementer could fix in one edit through three passes: recorded in the FIS, read back by the review as a finding (a "did not touch" note inside the change is a MEDIUM finding by `review-calibration.md` rule 7), then applied by the fix round. Rule 7's radius matches the tidy's. The never-a-tidy list dates from 2026-10-03.

Widened from the files the change touches (2026-10-15), because reports still filled with minor issues a behavior-preserving edit could clear. A parallel story's own-files limit exists because a tidy elsewhere can conflict with a sibling at merge.
Widened again (2026-11-11) to the minimum fix, named in the report, for an issue elsewhere that blocks a required check, because Stop-the-Line orders the gate green while the tidy radius had no room for that fix.

Reopens if a review or eval shows a tidy hiding a regression.

## Test-first is a project convention, not a flag; Prove-It is mandatory

`testing --mode tdd`, `tdd-discipline.md` and `exec-plan --tdd` retired 2026-10-20: Böckeler, "TDD inside the agent loop – theater or actual value?" (martinfowler.com, 10 Aug 2026) measured 3–8.5× tokens and no measured gain, and the procedure restated canon the model knows. Prove-It rests on its own rationale, proof the bug existed and the retained regression guard, which those studies do not measure. `implement-fix` keeps test-first because, with no FIS, writing order is its only independence check.

Reopens on a measured gain from a TDD prompt that carries a test list.

## Tests enter where the caller acts, and a run deletes its own scaffolding

Adopted 2026-11-26 from `docs/temp/research/2026-11-20-testing-strategy.md` (F2, F8, F9). Agents over-produce narrow, weakly asserting tests: 80.2% of 86,156 agent test patches carry weak or no oracle (arXiv 2606.18168), and agents add mocks in 36% of commits against 26% (arXiv 2602.00409). Searls, Farley, Martin and Vaccari converge on an outer behaviour test with narrow tests under it only where they pay; no source measured a shift in test level, and none recommends more E2E.

- **Entry is not level.** "Pick the lowest effective level" read as "test the innermost function"; the level still counts trust boundaries crossed.
- **One exception to the Anti-Cheat Invariant, not a narrowed invariant**, because an enumerated protected class fails open and test edits are agents' main cheating route (ImpossibleBench). The exception is checkable: deleted while green, the covering test seen red for the same break, both named in the report. It covers only tests the run itself wrote, so `story.md`'s deleted-test gate stays whole: a test written and deleted before the story commit never reaches the diff, and an exception there could match only an older test.
- **Rejected**: scenario tests only (breaks dense-rule code and libraries, left to a project's `Testing Strategy`); a higher default level (E2E is slow, and agent-run E2E is unreliable); a `lens-code` clause routing scaffolding to `Fix` (in a shared worktree a reviewer cannot tell this change's tests from another session's, and it would add a third deleter); rewording the fast and full tiers (1.4.0 already did, and `full` must stay a superset).

Reopens if an eval shows deleted scaffolding hiding a regression a kept test missed, or a measured gain from narrow tests written alongside.

## What a run decided without asking is rolled up from the records that exist

Adopted 2026-11-19. The need rests on analysis under the Decision Rule, not on a failing run: `ASSUMPTION:` lines, best readings, Drift Notes, and Interpretations had no index, and the pull request is the only record left once `ship` deletes the bundle. A person who answers for the change could not find those choices short of reading it.

- **Two forms, both existing.** An `ASSUMPTION:` line, and a Drift Note or Discovered Requirement Interpretation whose reading the run chose. A Drift Note that a `sharedDecision`, a person's declined revision, or a `decide` pivot mandates is not the run's choice. `story.md` records a best reading as an `ASSUMPTION:` line, as the Resolution Ladder's fourth rung already did, because unmarked gap notes among findings and `NOTICED BUT NOT TOUCHING` items could only be gathered by judgment.
- **The pull request section is a second parsed contract.** `## Decided without asking` sits visible, outside any `<details>` block and above the Ship summary, and is its heading plus one table directly under it, `Choice | Where | Would change it`. andthen-studio 0.2.2's parser, run unmodified over variants of the corpus body on 2026-11-19, fails the whole Ship summary on a fourth table, and returns the same values with a section outside it; an unknown read-closely token fails it too. The Ship summary is also collapsed, where a reviewer does not read. The shape is fixed ahead of its reader because a viewer's decision inbox is the planned next step. A kind column was cut, since how a choice was recorded does not change what the reviewer does.
- **`ship` gathers by reading** the covered stories’ FIS files and shared decisions, branch review reports, commit messages and added lines.
  Current sourced decisions supersede history.
  A choice listed there is not repeated as a `no-check` read-closely item.

Rejected: rows in the Read closely table, which conflates where it could be wrong with what was chosen; a section inside the tooling `<details>`, which needs a visible duplicate; a clause in `unattended-runs.md`, which misses attended best readings and doubles the story rule on the dispatched path; a `plan.json` field or a new artifact, a second record deleted with the bundle; a kind for answers a person gave, which has every asking site write a marker.

Amended 2026-12-16.
In Relay, one PR writer missed a delegated fixer’s reconsideration condition until it was copied by hand into the FIS. Another listed an overturned assumption from git.
Record material choices at the first handoff and source corrections in the owning prose.
Use a standalone fix commit only when no writable artifact carries the choice. Keep story commits bodyless with their trailers.
Flag missing sources.

## A story report leads with what the person reads in place of the diff

Adopted 2026-11-19 with the roll-up above, on the same analysis: the report listed what was done, and what a story built and where it could be wrong existed only at `ship`, when the change is largest. The story-by-story default pauses for a person's read, so the report is what they read.

- **Dropped from the report**: per-task status, which a `done` row already implies and `completedTaskIds` holds, and the Chain Attestation, whose ID-level sentences are the reviewer's claims to falsify and say nothing of what exists. No eval rubric or test names either.
- **`Where to read closely` uses `ship`'s visible name and wording, with no tokens**, because nothing parses a report.
- **A plan run copies each story's `How it works` and `Reviewed:` verbatim**, because it never saw the code. It consolidates the other two into one list each and drops the checks its Step 3 has since run: a dispatched story defers the full tier, which would otherwise read as unchecked once per story beside `Verification: passed`.
- **No FIS home for where-to-read-closely items**: persisted, they go stale when the plan-level review covers what a story's quick review did not, and `ship` would have to reconcile them.

Known limit: `How it works` does not reach the pull request, where `ship` states intent and outcomes as specified.

Reopens on a shipped pull request whose read-closely list missed an item a story report named, or on reports that restate the task list under `How it works`.
