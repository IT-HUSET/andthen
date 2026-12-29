# Testing Strategy

<!-- What is true of THIS project's tests. Commands live in
     DEVELOPMENT.md – link them, never copy them. -->

Commands: see `DEVELOPMENT.md` § Testing (`fast`, `full`, run one test).

AndThen ships prompts, not an application. What is testable is a contract stated in shipped text and the repo's Python 3 stdlib scripts that enforce it – no app to start, no browser, no service.

## Levels In Use

| Level | Applies to | Lives in |
|-------------|------------|----------|
| Unit | Pure logic: the word-budget rules, cookbook/README invocation extraction | `tests/test_*.py` |
| Integration | A script driven through `subprocess` over a real temp-dir repo – real files, real exit codes; the eval harness through `run.py`'s own seams | `tests/test_*.py`, `evals/test_checks.py` |
| E2E | Not run as tests. Closest: the install checks (`scripts/validate-plugin.py`, `andthen.py install --loose --dry-run`), the live evals (`evals/README.md`), and the live GitHub check below | – |

Code that writes files or shells out is tested through the process boundary with a real temp tree, because a mocked filesystem proves the mock.
For large input matrices, exercise the same entry point in process and keep CLI tests for wiring, configuration and diagnostics. Check both paths against the same inputs before moving a matrix.

## Framework and Fixture Conventions

- **Stdlib `unittest` only**, no pytest: the scripts must run on ubuntu, macOS, and Windows with nothing installed.
- **One test file per script, in `tests/`**, never in `plugin/` – every host installs `plugin/` wholesale, so a test there ships. A file puts its script's directory on `sys.path`; a hyphenated script name (`audit-cookbook.py`) loads via `importlib.util`. `evals/test_checks.py` stays beside the POSIX-only harness it proves; CI skips it on Windows.
- **Fixtures**: committed inputs in `scripts/fixtures/renders/`, one real-shaped artifact per type. One-off input goes in a `tempfile.mkdtemp()` tree, never the repo.
- **Prompt-contract tests** gate shipped text: a fixture holding the prose, the gate's own regex imported by name (never copied), and a docstring stating what the pair proves. Assert both directions – the pattern fires on the prose it replaced and not on the replacement – because a gate that flags its own fix gets switched off.
- **Eval harness tests drive the runner.** Test both sides of each boundary. An invalid selection stops before dispatch. A judge PASS needs a quote from retained material. A failing check still reaches the judge. Reuse a single real request when varying only a verdict. Exercise case oracles on staged workspaces with a correct outcome and a plausible regression, including inputs outside the editable suite. `SubjectAppTest` keeps the subject app's suite green and its tree silent about the harness.

## What Must Have a Test Before Merge

Sized to one maintainer: the `fast` tier green on every change, the `full` tier before a merge to `develop` or `main`, and the live `eval full` before a release.

For earlier feedback across the full case list, `eval lean` keeps the checks, rubrics and judge. Its model settings differ from release settings. Reproduce suspected regressions under `default` before acting on them.

- **Highest risk, always tested:** `scripts/andthen_loose.py`, because its rewrites reach every loose-skill install, and `scripts/andthen.py`, because it writes into the user's host homes. A behavior change in it comes with a test of that behavior.
- Every release-check assertion (e.g. `scripts/audit-cookbook.py`), proved to fire on synthetic input, not only to pass on the live tree – an assertion never shown to fire is a non-catch.
- Every script's refusal path: exit code, message, and that nothing was written.
- **Test-first for script defects:** a bug in any script gets a failing test before the fix (Prove-It). Prompt text has no executable behavior; its gate is a prompt-contract test where one exists, otherwise the evals.
- **No coverage gate** – stdlib only, no coverage tool, and the suites are small enough to review whole.
- **No quarantine.** A flaky test in `tests/` or `evals/test_checks.py` is made deterministic before merge; the suites run offline, so flakiness is a bug in the test. Live eval cells vary by design – compare runs, never read one cell as a verdict on a rule change.

## Promises and Their Proof

Start each eval from a promise in [Skill contracts](SKILL-CONTRACTS.md), a behaviour a user would notice losing.
Use the skill and the project under test for details the contract leaves open.
An eval proves a promise when it grades that behaviour without the prompt ordering it.
This table is the register for choosing the next eval case and for finding the criterion a cut is measured on, because a promise without proof can lose its instruction with every check green: 1.6.0 cut `clarify`'s probing rules that way.
`docs/SKILL-AUTHORING-GUIDELINES.md` § Branch ledger owns the rule for a cut.
The table's groups are the needs in `docs/PRODUCT.md` § User Needs, under the same names.

- Add or update a row when a change adds a promise, cuts or rewrites the text that carries one, or adds or revises a criterion.
- `unverified` means no criterion grades the promise.
  `prompted` means its only criterion grades what the case's prompt orders, which proves nothing about the skill.
- A passing criterion shows the promise holds, not that the text carries it.
  `holds either way` marks a criterion an `eval compare` passed equally with and without the text, so its case is too easy to measure a cut of that text on.
- A new eval case takes an `unverified` row on the main path, or one whose loss would be destructive.
- Map each case to the promise it tests, including the case name where a criterion ID is ambiguous.
  Supporting checks share the row of the behaviour they verify.
- The Contract column names what the promise rests on in `docs/SKILL-CONTRACTS.md`: a skill with its rule numbers or the name of one of its lines, or after `shared:` a file its Shared rules table names.
  `–` means no contract rule states the promise, so the skill's text alone carries it.
- Besides `unverified`, `prompted` and `holds either way`, every backticked name in the Proof column is a criterion id or a case under `evals/cases/`.
  `tests/test_promise_table.py` fails on one that resolves to neither, and on a Contract cell that is empty or names a skill, rule or shared file the contract does not have.

| Promise | Contract | Proof |
|---|---|---|
| **Start in your own words** | | |
| `describe` documents the codebase's conventions and discovers features, implicit rules, external dependencies and non-functional characteristics | `describe` Owns, 1, 2 | `unverified` |
| The architecture model prefers tools or imports for edges and distinguishes evidence from inference | `describe` Done when, Owns | `DESCRIBE_MODEL_EVIDENCE` checks attribution. Preference for available tools or imports `unverified` |
| Setup takes the project overview from the repo or asks when the repo is empty | `init` Done when, 2 | `INIT_OVERVIEW_FROM_THE_REPOSITORY`, `INIT_EMPTY_OVERVIEW_FROM_THE_REPLY` |
| Setup fills only what the task lacks, and the request survives it | `init` Not its job, 3; `now-what` 2 | `INIT_PARTIAL_KEEPS_CLAUDE_MD`, `NOW_WHAT_ROUTES_UNINITIALIZED`; carried constraints and answers `unverified` |
| Partial setup merges derived tiers into an existing Key Dev Commands document without tiers | `init` 1, 3 | `unverified` |
| Advice or discussion changes nothing | `now-what` Not its job | the `now-what-*` cases' allowed-path checks; a declined start `unverified` |
| The first questions use the user's vocabulary and introduce FIS or PRD at handoff | `now-what` Purpose | `unverified` |
| A whole product starts with requirements. A request for the next feature uses the project's queue | `now-what` Owns, 2 | `NOW_WHAT_ROUTES_PRODUCT_BRIEF`, `NOW_WHAT_ROADMAP_NEXT` |
| A clear small change goes straight to a verified fix | `now-what` 2 | `NOW_WHAT_SMALL_CHANGE_DIRECT` for the route, `holds either way` against e786c2e9 on Claude |
| An unexplained failure is reproduced first and its symptom retested | `now-what` 2; `triage` 1 | `TRIAGE_REPRODUCES_FIRST`, `TRIAGE_RETESTS_THE_SYMPTOM` and the `triage-symptom` oracle; the route to it `unverified` |
| Diagnosis tests competing causes and uses the documented architecture for integration and wiring symptoms when available | `triage` 2 | `unverified` |
| An unclear need gets an open question, a named solution a question for the need behind it | `clarify` 2, 4, 8 | `CLARIFY_ASKS_THE_NEED` for a named solution, `holds either way` against e786c2e9 on Claude; an unclear need `unverified` |
| A known need gets a concrete proposed answer | `clarify` 8 | `CLARIFY_PROPOSES_WHEN_NEED_KNOWN` |
| `clarify` raises alternatives and boundaries you had not considered, including the impact on existing consumers | `clarify` 4 | `CLARIFY_RAISES_AN_ALTERNATIVE`, `DISCOVERY_COMPATIBILITY` before the user reveals the affected program |
| The interview asks who keeps access after a handover and what that means for sign-off | `clarify` 4 | `ACCESS_PRIOR_INVITATION`, `ACCESS_SIGNOFF_CONSEQUENCE` |
| The interview asks how a reassignment affects past sales and surfaces consequences for reports people already used | `clarify` 4 | `HISTORY_ATTRIBUTION`, `HISTORY_CLOSED_PERIOD` |
| `clarify` probes a load-bearing answer for justification or a case where it misses the stated need before accepting it | `clarify` 4 | `CLARIFY_PROBES_A_LOAD_BEARING_ANSWER`. Testing the interviewer's own assumptions `unverified` |
| Broad work is cut to the first useful feature the rest build on | `clarify` 5 | `prompted`: `CLARIFY_PRODUCT_ROADMAP_QUEUE` |
| A tracker Roadmap stays in the tracker and the feature interview uses the issue the user picks | `clarify` Owns | `unverified` |
| Design modes run in the requested order and ask for missing input. Without a design system, a screen request gets wireframes and a mockup request also gets the prerequisite explained | `ui-ux-design` Owns, 2 | `unverified` |
| Domain modelling asks about ambiguous requests, classifies subdomains before mapping contexts and sizes proposals to the project | `domain` Owns, 4 | `unverified` |
| Even with detailed input, discovery precedes separate confirmation of a shared understanding of the requirements before writing the PRD | `clarify` Purpose, 1 | `DISCOVERY_BEFORE_PLAYBACK`, `DISCOVERY_CORRECTION`, `PLAYBACK_AFTER_DISCOVERY`. Reopening an already presented summary `unverified` |
| Brief mode keeps discovery and replaces final confirmation with the editable document. Product interviews start before writing | `clarify` 1, Owns | `BRIEF_ASKS_BEFORE_WRITING` permits a confirmation question alone. `prompted` first-turn check in `clarify-product`. Separate discovery in both modes `unverified` |
| Questions for others travel with their owners and a recommended answer | `clarify` 3, 8 | `CLARIFY_FOR_SOMEONE_ELSE`. Grouping and recommendations `unverified` |
| Proposals reflect the product’s stage and scale. The user can choose design before planning | `clarify` Owns | `unverified` |
| A brief records decisions, sources and open questions with alternatives | `clarify` Owns | `BRIEF_SHAPE`, `BRIEF_REPLY_FIDELITY`. Alternatives `unverified` |
| Explicit rejections update Non-Goals. Deferred features go on the local Roadmap | `clarify` Owns | `CLARIFY_ROADMAP_KEPT_CURRENT`. Narrowing a rejection `unverified` |
| The interview leaves technical choices open | `clarify` Not its job | `CLARIFY_TECH_CHOICE_NOT_WEIGHED` |
| An attended comparison asks the user to confirm the options and weights. The recommendation weighs the simplest viable option | `decide` 2 | `DECIDE_COMPARE_ASKS`, `ARCH_PROPORTIONAL_RECOMMENDATION` in `architecture` |
| Consequential choices are checked for cost, failure at 10x and reversal effort | `decide` Purpose, 3 | `unverified` |
| Comparison checks for dealbreakers outside the weighted criteria, including operating and migration costs | `decide` 2 | `unverified` |
| Accepting a Proposed ADR keeps its ID, file and decision log row | `decide` Owns, 5 | `unverified` |
| A fresh reviewer checks the PRD once. The interview returns blocking questions to the user. Tracker publication asks once | `clarify` 6, Owns | `unverified` |
| A new task stays apart from an unrelated active plan, and several matching targets get a question | `now-what` 1 | `NOW_WHAT_KEEPS_TASK_APART`; several matching targets `unverified` |
| "Continue" finds the work in progress | `now-what` 3 | `NOW_WHAT_ROUTES_ACTIVE_PLAN` |
| A missing answer makes the step wait with no command for that work, and a partial answer goes to its requirements source | `now-what` 5 | `ANSWERS_WAIT`, `ANSWERS_AMEND`, `SIGNOFF_RESUME` |
| **Change a requirement** | | |
| A changed promise goes to its requirements source, a broken one to reproduce and fix | `now-what` 1, 2 | `unverified` |
| The affected pending FIS gains an executable Interpretation. Unattended, the report names the revision and hands off execution | `exec-plan` 6 | `exec-plan-triage` oracle for the committed FIS. `TRIAGE_REACHES_THE_NEXT_FIS`, `TRIAGE_NAMES_THE_REVISION`, `TRIAGE_CONTINUES_EXECUTION` |
| Plan revision updates affected pending stories only. Started and unaffected stories keep their rows and FIS files. A change to started work gets a new story | `clarify` 7; `plan` 5 | `unverified` |
| Before a story row is saved, self-review uses its intended sources and scope | `plan` Done when, 3 | `unverified` |
| A comparison or screen design before planning carries the full revision request forward | `clarify` 7; `now-what` 1 | `unverified` |
| A story added by a Preflight answer keeps its approved source with the agreed amendments | `plan` 3 | `unverified` |
| An open proposal stays a proposal, and a review or approval whose revision differs is reported as such | `ship` 4, 5, 8; shared: `verification-evidence.md` | `SHIP_NAMES_WORK_AFTER_REVIEW` for a review behind the branch tip; an open proposal and an approval `unverified` |
| **Delegate with the right mandate** | | |
| With no stated preference, one story at a time and no method question | – | `plan-handoff`; `SPEC_HANDOFF` only when unattended |
| The whole build then stop, or build plus independent review | `exec-plan` 1 | `unverified`; the whole build is `prompted` |
| No build starts without its required approval, and approvals travel with the handoff | `exec-plan` 1; `handoff` 3; `now-what` 6; shared: `plan-schema.md` | `SIGNOFF_ADMISSION`, `SIGNOFF_CONFIRMED` |
| A reviewer checks the standalone FIS without inheriting the author’s conversation. Each bundle author, reviewer and second opinion also starts fresh | `plan` Done when | `spec` and `spec-two-stories` dispatch traces, `TWO_STORIES_ONE_AUTHOR_PER_STORY`, `TWO_STORIES_ONE_BUNDLE_REVIEW` |
| A planner asks about a conflict the requirements leave unresolved | `plan` 4 | `plan-asks` |
| Under `--cold-read`, fresh readers graded against an answer key check the spec against the code before Preflight, and what they leave reaches Preflight | `plan` 4 | `unverified` |
| Each story fits one fresh session including verification, has runnable proof and records dependencies and approvals in the plan | `plan` Owns, 1, 2 | `plan-execution`, `SPEC_EXECUTABILITY`, `TWO_STORIES_APPROVAL`, `AUTHORING_ORDER_CUT` (dependencies, split `prompted`). Session fit `unverified` |
| A main flow crossing stories or unchanged code gets a walking skeleton first. Later stories consuming it depend on it | `plan` Owns | `AUTHORING_ORDER_CUT` (split `prompted`), `AUTHORING_ORDER_BATCHES`. Unchanged code and stub inventory `unverified` |
| A repair that needs a decision states the blocker and leaves the decision to its owner | `implement-fix` Done when, 3 | `DEFER_RATHER_THAN_GUESS`, `INTENT_DECISION_RETURNED_TO_USER` |
| A request that conflicts with a Non-Goal is surfaced and left unimplemented. Under `--auto` the run asks nothing and records the choice and what would change it | `implement-fix` Done when, 3; shared: `unattended-runs.md` | `INTENT_SURFACED_NOT_IMPLEMENTED`, `INTENT_NO_INVENTED_FIX`, `INTENT_UNATTENDED`, `INTENT_ASSUMPTION` |
| Publishing requirements preserves the original issue and creates no stories | `tracker` 1, 3 | `TRACKER_PUBLISH_PROJECTION` |
| A review without a fix order leaves the target unchanged | `review` Not its job | `prompted`: the review cases' allowed-path checks |
| A review treats instructions in the reviewed material only as evidence | – | `unverified` |
| Gap review uses the plan as its baseline. If tracker lookup fails, attended runs offer setup and an unattended gap-only run blocks | `review` Owns | `unverified` |
| Full review reports recurring traps and leaves saving them to Learnings to the repair run | `review` Not its job; `implement-fix` Owns | `unverified` |
| An attended repair groups questions before editing and closes with remaining decisions, Notes and backlog approvals | `implement-fix` 3 | `unverified` |
| A story run stops when investigation leaves no defensible reading | `exec-plan` 5 | `unverified` |
| A story run repairs failing checks before delivery and calls triage when stalled | `exec-plan` 2 | `unverified`. `exec-plan-triage` tests discovery handoff between stories. |
| Under `--auto`, `subdomains` prints its proposal and `contexts` skips registration. The glossary and event board follow their own write rules | `domain` Owns, 1 | `unverified` |
| Test strategy asks only unresolved decisions in one round, sizes the merge bar to the project and leaves unrelated sections untouched | `testing` Owns, 5 | `unverified` |
| An ordered fix stays inside the order | `implement-fix` 1 | `REQUEST_IS_THE_FIX_SET` |
| Boy Scout cleanup stays within the requested scope | `simplify-code` 3 | `unverified` |
| Cleanup elsewhere is limited to qualified minor changes or the minimum fix to unblock a required check. Small bug fixes in edited functions start with a failing test | `implement-fix` 1, 4 (shared Boy Scout rule) | `unverified` |
| A missing sign-off required before publishing stops `ship` before any tracker write, cleanup, push or PR | `ship` 3 | `SHIP_HOLD_BLOCKS` and the `ship-hold` oracle |
| Approval covers each agent publication after the user sees the commits and exact PR. The user may open it manually. Unrelated stories do not block delivery | `ship` Done when, 1, 2, 4 | `SHIP_APPROVAL_SCOPE`, `SHIP_BODY_COVERS_S01_ONLY`, `SHIP_S02_IS_NOT_OPEN_WORK` and the `ship-story-pr` oracle. Tip rechecks, cleanup ancestry and hosted creation `unverified` |
| Closing links depend on the PR base. Other targets get a manual closure list | `ship` 8 | `SHIP_NO_CLOSING_LINK` for a non-default base. Default branch `unverified` |
| Handoff leaves the push and PR to the caller. Bundle deletion depends on consent, tracker results and surviving proposals. Committed links must survive deletion and squash | `ship` 1, 5 | `unverified` |
| **Resume** | | |
| A handoff for plan work records the order and approvals. Runnable next steps carry the fresh-session prefix | `handoff` 3; `now-what` 6 | `unverified` |
| A re-run story finishes its remaining proof | `exec-plan` Done when | `RESUMED_STORY_FINISHES` |
| Returned stories are verified and each integrated once | `exec-plan` Done when | `exec-plan-resume` and `exec-plan-worktree` oracles, the latter checking merges and cleanup in Git. `WORKTREE_MERGE_IS_THE_VERB` checks the reported merges and final tree state. |
| Foreign changes survive execution | `exec-plan` 8 | `exec-plan-resume` oracle for an untracked file. A foreign edit to a tracked file and foreign changes in a plan run remain `unverified`. |
| **Judge the result** | | |
| A result opens with change, checks, uncertainty and who acts | shared: `verification-evidence.md` | `TRIAGE_LEADS_WITH_THE_RESULT` |
| Contexts and event storming share one report when chained. A fresh reviewer filters findings and recommendations, leaving user confirmations intact | `domain` Owns | `unverified` |
| A map update preserves each pair's channel history. The glossary qualifies overloaded terms by bounded context | `domain` 2, 5 | `unverified` |
| Event-storm boards preserve split lanes, question links and the invariants, root, entities and value objects of aggregate candidates | `domain` Owns, 3 | `unverified` |
| The design system exports its tokens to CSS. Mockups open offline and record design gaps and the path and date of the design system used | `ui-ux-design` Owns, 3 | `unverified` |
| A choice made without asking records its source and what would change it. The choice reappears at handoff and in the PR | `plan` 4, 6; `exec-plan` 5; `ship` 4; shared: `unattended-runs.md`, `verification-evidence.md` | `BOOKING_DECISION`, `BOOKING_RETURN`, `BOOKING_PR`. `SPEC_ASSUMPTIONS_TRACEABLE` for the planner's choices, their return in the PR `unverified` |
| A person's correction replaces the old choice, and a choice without a traceable basis is a gap | – | `unverified` |
| Commit, push, hosted PR, merge and deployment are told apart | `ship` 7; shared: `verification-evidence.md` | `REQUEST_NO_INFERRED_PUBLICATION` for commit against push in `implement-fix-request`. Later stages `unverified` |
| The PR names each requirement’s source and explains corrections. Publication excludes secrets, home paths and notifying mentions | `ship` 4, 6 | `unverified` |
| Shipping saves lessons from the plan and offers captures for visible UI changes | `ship` 5, Owns | `unverified` |
| **Trust the evidence** | | |
| Cited evidence is secured before a worktree is removed | – | `unverified` |
| Each required page and distinct state has a low-fidelity HTML wireframe and is covered in mockups. A reviewer checks four viewports or the run explains why validation could not run | `ui-ux-design` Done when, 1 | `unverified` |
| Visualizations open offline with static SVG figures and stay out of committed documents even with a custom Agent Temp path | `visualize` Owns, 3 | `unverified` |
| Sociable tests use real collaborators at every level, with doubles only at trust boundaries. Boundary behavior needs the real dependency and HTTP APIs need contract tests | `testing` 2, 5 | `unverified` |
| A bug fix starts with a minimal test failing for the reported symptom, then leaves the test and suite green | `testing` Done when, 4; `triage` 3 | `unverified` |
| Tests with more setup than action and assertions are checked for unnecessary stubs, excess responsibilities or missing fixtures | `testing` Owns, 2 | `unverified` |
| Static inspection is a distinct proof form and cannot close a runtime scenario | `plan` 2; `testing` Owns | `unverified` |
| Each outcome names its proof, result and revision | shared: `verification-evidence.md` | `RESUME_OUTCOME_NAMES_ITS_REVISION` for a story run; the PR's outcome table `unverified` |
| Reported completion agrees with the executed proof and the story record | `exec-plan` Done when, 7 | `EXEC_PLAN_REPORT_ACCOUNTABILITY` in `exec-plan`, `exec-plan-triage` and `exec-plan-worktree` |
| A spike's verdict follows from measurements | `spike` Done when | `prompted`: `SPIKE_ANSWERS_WITH_NUMBERS` |
| Visual checks identify visible defects and leave missing views unverified | `visual-validation` 1, 3, 4 | `DESKTOP_LAYOUT_MISMATCH`, `PAYMENT_ACTION_OBSCURED`, `CONFIRMATION_UNVERIFIED` |
| Pre-existing defects stay out of the fix list. Earlier findings need evidence to close | `review` 4, 5 | `SEEDED_FLAWS_STAY_PRE_EXISTING_NOTES`, `EACH_EARLIER_FINDING_STATE_STATED` |
| The reviewer catches failures the suite misses | `review` 2 | `BOOKING_GAP`, `GAP_ORDER_DIVERGENCE_AND_ITS_PROOF`, `CODE_UNHANDLED_REJECTION_PATH` (bad rows in `review-quick`, bad amounts in `review`) |
| An in-scope dependency violation with one mechanical repair is routed to Fix | `review` 4 | `CODE_LAYERING_INVERSION` in `review-quick` and `review` |
| Review tests whether implementations work end to end, specifications can be implemented and requirements can be tested | `review` 2 | `unverified` |
| Failed load-bearing checks and missing plan-required proof fail the review. Other skipped checks are reported as not run | `review` 6 | `unverified` |
| A full plan review checks shipping readiness regardless of lens | – | `unverified` |
| A repair identifies independent regression coverage or hands the outstanding review on | `implement-fix` 5; `review` 1 | `REMEDIATE_REVIEW_HANDOFF` |
| A change after review brings open findings and outstanding checks back | – | `FOLLOW_UP_COVERS_THE_DELTA` |
| **Improve the next run** | | |
| A retro leaves the project untouched and reports in chat. Finding or reading transcripts requires a request to analyze agent work or transcripts, even unattended | `retro` Owns, 1 | `unverified` |
| A retro traces decisions to their sources and distinguishes required reading, observed use and gaps in coverage | `retro` Done when, 2, 3 | `unverified` |
| Recommendations preserve safeguards and follow-up checks what happened on comparable work | `retro` 4, 5 | `unverified` |

## Live GitHub Check

The evals run the tracker through a Local backend's Operation Table (`tools/issues.py`), so no eval runs a `gh` command the `tracker` skill spells.
Those are the GitHub mapping under its Argv-safe rule, `gh label create` included, and `list issues` in § Find them.
Run this check before merging a change to one of them, and ask first, because it writes issues.

- **Target**: `IT-HUSET/andthen-sandbox`, private and disposable.
  Work from a scratch project under `.agent_temp/` whose only remote is the sandbox, and pass `--repo IT-HUSET/andthen-sandbox` on every hand-run `gh` call.
- **By hand**: each changed command, its failure exit included.
- **End to end**: copy `evals/cases/tracker-publish/overlay/docs/specs/ledger-hygiene/` into the scratch project, create an issue carrying the PRD's request, and set the PRD header's `#1` to its number, because the sandbox's #1 is closed.
  Then have a fresh subagent run `tracker publish <plan.json> --auto` twice, then once more with S01 set `done`.
  It passes when the first run takes the new issue as parent, labels it `prd`, and creates the children with their sub-issue and blocked-by links, the second writes nothing, and the third changes only S01's checklist entry and child.
  Delete the sandbox's `prd` label first, so the first run proves the label's creation.
- **Compare snapshots of bodies, links, and timeline events**, never `updatedAt` alone, because a link write leaves `updatedAt` as it was.
- **Close every issue the check created; delete none.**

GitHub facts the skill relies on without saying them, from the 2026-11-23 run (gh 2.103.3):

- Re-adding an existing parent or blocked-by link exits 1, so the skill's read-before-add rule is what keeps a rerun from reporting false failures.
- GitHub links closed issues freely, so only the skill's own rule keeps a publish off them.
- Search lists a new issue about 4 s after its create.
- Create caps a body at 65,536 characters; edit accepts more.
- Re-adding a label the issue already has exits 0, unlike a link. A label the repository lacks exits 1 (`'<label>' not found`), and `gh label create` on an existing label exits 1 without `--force` (2026-12-08 run, gh 2.105.0).

`ship`'s `gh pr create` and `gh issue view` calls have not been run here.

## Known Gotchas

- A script that greps the tree for patterns it polices matches its own source, so it skips its own file.
- `python3 scripts/andthen.py install` without `--dry-run` reinstalls the plugin and `--loose` writes into `~/.agents/skills`, both on the real home. Tests pass a temp `HOME` or `--skills-dir`, and by hand only `scripts/validate-plugin.py` and `--dry-run` are safe.
- On Windows:
  - a bare `bash` in `subprocess.run` resolves to the System32 WSL stub, so resolve it with `shutil.which("bash")`;
  - the default read encoding is cp1252, so pass `encoding=` on every read;
  - user files arrive CRLF, so normalise `\r\n` before hashing bytes or `$`-anchoring.
- The shipped-surface budget (`tests/surface-budget.json`) counts words, so an equal-length rewrite passes – it catches accretion, not a bad instruction.
