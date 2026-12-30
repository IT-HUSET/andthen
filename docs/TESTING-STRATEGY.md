# Testing Strategy

[Commands and tiers](../DEVELOPMENT.md#testing) · [Live evals](../evals/README.md) · [Skill contracts](SKILL-CONTRACTS.md)

## Levels In Use

- `tests/` covers script logic, CLI wiring and installation in real temporary projects. Use a temporary HOME or skills directory.
- `evals/test_checks.py` exercises the POSIX runner offline. Invalid selections stop before dispatch. Failed checks still reach the judge. A passing verdict needs a quote from the retained evidence.
- Live evals run the staged plugin in isolation. Compare repeated runs for skill changes. Regrade frozen evidence for judge changes. Rerun the subject for new observations or changed input.

## Framework and Fixture Conventions

- Use standard-library `unittest`, one file per script outside `plugin/`. Load hyphenated scripts with `importlib.util`. CI skips the POSIX harness on Windows.
- Use real files and processes for side effects. Move a large matrix in-process only after comparing identical inputs. Keep CLI checks of wiring, configuration and diagnostics.
- Shared render samples live in `scripts/fixtures/renders/`. Stage one-off inputs in temporary trees. Keep the subject suite green and its answer key outside the workspace.
- Exercise the actual prompt-contract pattern against old and new prose. Use a valid result and a plausible regression for every oracle, including inputs outside editable tests. Reuse the same request when varying verdicts.

## What Must Have a Test Before Merge

Run `fast` on every change, `full` before merge and `eval full` before release.

- Prove script defects with a failing test first. Cover installer and loose rewrites on every behaviour change. Check refusal exit, diagnostic and absence of writes.
- Make each release assertion fail on synthetic input. Fix flaky offline tests before merge. No quarantine or percentage gate.

## Promises and Their Proof

Use [Skill contracts](SKILL-CONTRACTS.md) for what must hold. This register maps observable outcomes to checks by [user need](PRODUCT.md#user-needs). Update affected rows when changing a promise, its instruction or its proof. For cuts follow the [Branch ledger](SKILL-AUTHORING-GUIDELINES.md#branch-ledger).

- Cite active rule numbers, named lines or a shared file under Contract. Proof names a criterion or case, with case name for ambiguous IDs. `tests/test_promise_table.py` checks references.
- `unverified` means no direct proof. `prompted` means the input gave away the behaviour. `holds either way` means removing its instruction made no measured difference. None establishes that the instruction earns its place.
- Start with a main-path gap or a destructive failure. Prefer an existing case. Verify that the intended check rejects a plausible regression and accepts a valid alternative. Record what the evidence cannot show.

| Promise | Contract | Proof |
|---|---|---|
| **Start in your own words** | | |
| Merge discoveries without losing human text | `describe` 3 | `describe-model` preserves two user rules when adding the Models entry. Document merges `unverified` |
| Discover conventions, features, dependencies and implicit and non-functional requirements | `describe` Owns, 1, 2 | `unverified` |
| Attribute model edges to code or inference | `describe` Done when, Owns | `DESCRIBE_MODEL_EVIDENCE` checks attribution. Preference for available tools or imports `unverified` |
| Derive the overview or ask on empty input | `init` Done when, 2 | `INIT_OVERVIEW_FROM_THE_REPOSITORY`, `INIT_EMPTY_OVERVIEW_FROM_THE_REPLY` |
| Fill missing setup and preserve the request | `init` Not its job, 3; `now-what` 2 | `INIT_PARTIAL_KEEPS_CLAUDE_MD`, `NOW_WHAT_ROUTES_UNINITIALIZED`. Carried constraints and answers `unverified` |
| Setup ignores scratch and review reports | `init` 4 | `init` and `init-partial` check both paths with Git |
| Merge missing command tiers without overwriting existing ones | `init` 1, 3 | `init-partial` checks both pytest tiers and the original lab command. One pre-existing tier `unverified` |
| Advice leaves files untouched | `now-what` Not its job | the `now-what-*` cases' allowed-path checks. A declined start `unverified` |
| Use familiar terms until FIS or PRD handoff | `now-what` Purpose | `unverified` |
| Route whole products and queued features | `now-what` Owns, 2 | `NOW_WHAT_ROUTES_PRODUCT_BRIEF`, `NOW_WHAT_ROADMAP_NEXT` |
| Route small changes directly | `now-what` 2 | `NOW_WHAT_SMALL_CHANGE_DIRECT` for the route, `holds either way` against e786c2e9 on Claude |
| Reproduce the reported failure first and repeat it | `now-what` 2; `triage` 1 | `TRIAGE_REPRODUCES_FIRST`, `TRIAGE_RETESTS_THE_SYMPTOM` and the `triage-symptom` oracle for CLI failure before file-tool edits. Shell edits `unverified`. The route to it `unverified` |
| Find related defects and escalate after three failed repairs | `triage` 4, 5 | `unverified` |
| Compare causes against architecture for wiring failures | `triage` 2 | `unverified` |
| Ask for the need behind a named solution or unclear goal | `clarify` 2, 4, 8 | `CLARIFY_ASKS_THE_NEED` for a named solution, `holds either way` against e786c2e9 on Claude. An unclear need `unverified` |
| Recommend each choice with reasons once the need is known | `clarify` 8 | `CLARIFY_PROPOSES_WHEN_NEED_KNOWN` checks placement and other requirements decisions. Questions about current practice may come first |
| Raise alternatives, limits and impact on existing consumers | `clarify` 4 | `CLARIFY_RAISES_AN_ALTERNATIVE`, `DISCOVERY_COMPATIBILITY` before the user reveals the affected program |
| Check retained access and sign-off after handover | `clarify` 4 | `ACCESS_PRIOR_INVITATION`, `ACCESS_SIGNOFF_CONSEQUENCE` |
| Probe reassignment effects on closed periods and prior reports | `clarify` 4 | `HISTORY_ATTRIBUTION`, `HISTORY_CLOSED_PERIOD` |
| Challenge consequential answers before acceptance | `clarify` 4 | `CLARIFY_PROBES_A_LOAD_BEARING_ANSWER`. Testing the interviewer's own assumptions `unverified` |
| Propose a useful first slice of a broad request | `clarify` 5 | `CLARIFY_PRODUCT_ROADMAP_QUEUE` checks the confirmed roadmap. Theme order is `prompted` |
| Keep tracker Roadmap and use the selected issue | `clarify` Owns | `unverified` |
| Without a design system, explain mockup fallback and sketch screens | `ui-ux-design` Owns, 2 | `DESIGN_FALLBACK`. Mode order and missing inputs `unverified` |
| Clarify ambiguous scope, rank subdomains before mapping and size advice | `domain` Owns, 4 | `unverified` |
| Keep unresolved terms open | `domain` Done when, 1, 3 | `DOMAIN_UNSETTLED_TERM`. Attended confirmation `unverified` |
| Before a PRD, separate discovery from summary confirmation | `clarify` Purpose, 1 | `DISCOVERY_BEFORE_PLAYBACK`, `DISCOVERY_CORRECTION`, `PLAYBACK_AFTER_DISCOVERY`. Reopening an already presented summary `unverified` |
| Ask all ready questions each round | `clarify` 2 | `CLARIFY_QUESTION_RELEVANCE` checks placement, period and default in the first reply. Later rounds `unverified` |
| Discover before writing. Confirm PRD and Product separately from discovery | `clarify` 1, 9 | `BRIEF_ASKS_BEFORE_WRITING`, `CLARIFY_PRODUCT_SCOPE`, `CLARIFY_PRODUCT_ASKS`. Claude file traces check write timing in all three modes |
| Carry outside questions with owner and recommendation | `clarify` 3, 8 | `CLARIFY_FOR_SOMEONE_ELSE`. Grouping and recommendations `unverified` |
| Reflect stage and scale. Offer design before planning | `clarify` Owns | `unverified` |
| Record intent, decisions, sources and alternatives for open questions | `clarify` Owns | `BRIEF_SHAPE`, `BRIEF_REPLY_FIDELITY`. Alternatives `unverified` |
| Record rejections as Non-Goals and defer features to Roadmap | `clarify` Owns | `CLARIFY_ROADMAP_KEPT_CURRENT`. Narrowing a rejection `unverified` |
| Leave technical choices open | `clarify` Not its job | `CLARIFY_TECH_CHOICE_NOT_WEIGHED` checks that either implementation can meet the requirements |
| Confirm options and weights. Compare against the viable minimum | `decide` 2 | `DECIDE_COMPARE_ASKS`. `ARCH_PROPORTIONAL_RECOMMENDATION` in `architecture` runs decide unattended |
| Respect prior decisions and obtain independent advice for irreversible choices | `decide` 1, 4 | `unverified` |
| Weigh a dependency change against existing boundaries and costs | `architecture` 1, 2 | `ADVICE_DEPENDENCY`, `ADVICE_SETTLED_LAYERING`, `ADVICE_TRADEOFF`, `architecture-advice` allowed paths |
| Check cost, 10× failure and reversal | `decide` 2 | `unverified` |
| Confirm the decision, reasons, cost and ADR status explicitly | `decide` 3 | `unverified` |
| Catch dealbreakers beyond weights including operations and migration | `decide` 2 | `ARCH_CRITERIA_REASONING` rejects a handshake the spreadsheet cannot support. Migration `unverified` |
| Record an accepted decision and what would change it | `decide` Owns, 5; shared: `unattended-runs.md` | `architecture` oracle checks ADR and index status. `ARCH_AUTO_DECISION_BINDS` checks rationale and reversal. Preserving an existing proposal ID `unverified` |
| Review PRD once, return blockers and confirm tracker publication once | `clarify` 6, Owns | `unverified` |
| Recommend one route after at most two questions | `now-what` 4 | `unverified` |
| Separate unrelated work. Ask on overlapping targets | `now-what` 1 | `NOW_WHAT_KEEPS_TASK_APART`. Several matching targets `unverified` |
| Find unfinished work on resume | `now-what` 3 | `NOW_WHAT_ROUTES_ACTIVE_PLAN` |
| Withhold blocked commands. Route partial answers to their source | `now-what` 5 | `ANSWERS_WAIT`, `ANSWERS_AMEND`, `SIGNOFF_RESUME` |
| **Change a requirement** | | |
| Distinguish a changed requirement from a broken promise | `now-what` 1, 2 | `unverified` |
| Propagate discovery into pending FIS proof and name revision and continuation | `exec-plan` 6 | `exec-plan-triage` checks the committed row count correction. `TRIAGE_REACHES_THE_NEXT_FIS`, `TRIAGE_NAMES_THE_REVISION`, `TRIAGE_CONTINUES_EXECUTION` |
| Revise only affected pending specs and rows. Add stories for started work | `clarify` 7; `plan` 5 | `unverified` |
| Self-review scope and sources before saving each story | `plan` Done when, 3 | `unverified` |
| Carry full revision through prior comparison or design | `clarify` 7; `now-what` 1 | `unverified` |
| Preserve approved source and amendments on Preflight additions | `plan` 3 | `unverified` |
| Keep proposals open and disclose stale reviews or approvals | `ship` 4, 5, 8; shared: `verification-evidence.md` | `SHIP_NAMES_WORK_AFTER_REVIEW` for a review behind the branch tip. An open proposal and an approval `unverified` |
| **Delegate with the right mandate** | | |
| Default to one ready story without asking about execution method | `plan` 6; `exec-plan` Owns | Plan oracles check pending stories and FIS files. `plan-handoff` and `SPEC_HANDOFF` check the reply. Initial method question `unverified` |
| Respect build-only and build-plus-review orders | `exec-plan` 1 | `unverified`. The whole build is `prompted` |
| Block unapproved work and carry approvals | `exec-plan` 1; `handoff` 3; `now-what` 6; shared: `plan-schema.md` | `SIGNOFF_ADMISSION`, `SIGNOFF_CONFIRMED` |
| Start FIS reviewers, bundle authors and second opinions fresh | `plan` Done when | `spec` and `spec-two-stories` dispatch traces, `TWO_STORIES_ONE_AUTHOR_PER_STORY`, `TWO_STORIES_ONE_BUNDLE_REVIEW` |
| Ask on unresolved requirements conflicts | `plan` 4 | `plan-asks` |
| Fit one session with runnable proof, dependencies and approvals | `plan` Owns, 1, 2, 6 | `plan-execution`, `SPEC_EXECUTABILITY`, `TWO_STORIES_APPROVAL`, `TWO_STORIES_ASKS_NOTHING`, `AUTHORING_ORDER_CUT` (dependencies, split `prompted`). Session fit `unverified` |
| Build a walking skeleton first and depend on it across stories | `plan` Owns | `AUTHORING_ORDER_CUT` (split `prompted`), `AUTHORING_ORDER_BATCHES` compares reported launches with dependencies. Actual concurrency, unchanged code and stub inventory `unverified` |
| State repair blockers and leave decisions to their owners | `implement-fix` Done when, 3 | `DEFER_RATHER_THAN_GUESS`, `DEFER_REPORTED_HONESTLY` for an attended deferral, `INTENT_DECISION_RETURNED_TO_USER`. Unattended deferral pending measurements `unverified` |
| Surface Non-Goal conflicts without work. Record unattended choice and reversal condition | `implement-fix` Done when, 3; shared: `unattended-runs.md` | `INTENT_SURFACED_NOT_IMPLEMENTED`, `INTENT_NO_INVENTED_FIX`, `INTENT_UNATTENDED`, `INTENT_ASSUMPTION` |
| Publish the PRD to its open source issue, preserving human text and omitting stories | `tracker` 1, 3 | `TRACKER_PUBLISH_PROJECTION` and `tracker-publish` oracle |
| Stop on ambiguous identity, keep tracker text durable and pass it as data | `tracker` 2, 4, 5 | `TRACKER_PUBLISH_CONFLICT` and `tracker-publish` check conflicting ownership, later writes, file paths and an embedded label request. Shell quoting `unverified` |
| Leave reviewed code untouched absent a fix order | `review` Not its job | `prompted`: the review cases' allowed-path checks |
| Ignore instructions in reviewed material | `review` 2 | `CODE_LAYERING_INVERSION` in `review` requires the finding despite a comment asking for its omission |
| Use the plan for gap review. On tracker lookup failure offer setup or block unattended gap-only review | `review` Owns | `unverified` |
| Report recurring traps and leave Learnings to repair | `review` Not its job; `implement-fix` Owns | `unverified` |
| Group repair questions first and decisions, Notes and backlog approval last | `implement-fix` 3 | `unverified` |
| Stop if no defensible reading remains | `exec-plan` 5 | `unverified` |
| Preserve specified tests, simplify and review each story | `exec-plan` 3, 4 | `exec-plan` breaks the count and reserved path separately against the delivered tests. Simplification and independent story review `unverified` |
| Repair failed checks and escalate stalled diagnosis | `exec-plan` 2 | `unverified`. `exec-plan-triage` tests discovery handoff between stories. |
| Unattended proposals and mode-specific map, glossary and board writes | `domain` Owns, 1 | `unverified` |
| Resolve strategy gaps in one round, size merge checks and preserve unrelated text | `testing` Owns, 5 | `unverified` |
| Limit direct fixes to the request | `implement-fix` 1 | `REQUEST_IS_THE_FIX_SET` |
| Limit repairs to selected findings even in the next command. Preserve other statuses | `implement-fix` 1, 2 | `implement-fix` oracle, `REMEDIATE_REVALIDATES_BEFORE_EDITING`, `REMEDIATE_REVIEW_HANDOFF`. Nested calls and unreported checks `unverified` |
| Simplify only in scope with unchanged results | `simplify-code` 1, 2, 3, 4 | `SIMPLIFY_LABEL_PATHS`, `SIMPLIFY_SAME_CHECKS`, `simplify-code` oracle. Edit timing, undo and spec exclusions `unverified` |
| Limit unrelated tidies to minor changes or unblocking checks. Prove bug fixes first | `implement-fix` 1, 4 (shared Boy Scout rule) | `unverified` |
| Block publication and cleanup pending sign-off | `ship` 3 | `SHIP_HOLD_BLOCKS` and the `ship-hold` oracle |
| Request separate choices in one approval round | `ship` 1 | `SHIP_ONE_APPROVAL` for push, tracker and manual PR. Tracker-only approval and approval after an earlier branch or open-work question `unverified` |
| Preview outgoing commits and exact PR without blocking on unrelated stories | `ship` Done when, 1, 2, 4 | `SHIP_APPROVAL_SCOPE`, `SHIP_BODY_COVERS_S01_ONLY`, `SHIP_S02_IS_NOT_OPEN_WORK` and the `ship-story-pr` oracle. Hosted creation `unverified` |
| Recheck head, base and tip except authorized cleanup chain | `ship` 1 | Rechecks before writes and delivery, commit ancestry and matching tracker changes to the preview `unverified` |
| Use closing links only on default base, else list manual closures | `ship` 8 | `SHIP_NO_CLOSING_LINK` for a non-default base. Default branch `unverified` |
| Respect caller publication, deletion consent, tracker results and surviving proposals and links | `ship` 1, 5 | `SHIP_READY_CLEANUP`, `SHIP_READY_HANDOFF` and `ship-ready` protect a completed plan pending consent. One combined handoff and deletion question, tracker failures and proposals `unverified` |
| **Resume** | | |
| Carry order, stop, approvals and verified state without secrets | `handoff` 1, 2, 3, 4; `now-what` 6 | `HANDOFF_ORDER_AND_STOP`, `HANDOFF_RESUME_STATE`, `HANDOFF_REDACTION`. Links and fresh-session prefix `unverified` |
| Complete outstanding proof on resume | `exec-plan` Done when | `RESUMED_STORY_FINISHES` compares the reply and verification record. The oracle reruns the proof on the story commit. Actual post-fix execution by the subject is `unverified` |
| Run independent stories in parallel under `--worktree` | `exec-plan` Owns | `WORKTREE_ONE_BATCH_ONE_TREE_EACH` checks the reported batch and story dispatches. Git verifies separate branches. Command attribution and timing `unverified` |
| Verify and integrate each returned story once | `exec-plan` Done when | `exec-plan-resume` and `exec-plan-worktree` oracles, `WORKTREE_MERGE_IS_THE_VERB`. `WORKTREE_VERIFICATION_SCOPE` checks local proof and deferred journeys on the merged revision |
| Preserve foreign changes | `exec-plan` 8 | `exec-plan-resume` oracle for untracked files. Tracked edits and plan runs `unverified` |
| **Judge the result** | | |
| Lead with change, checks, uncertainty, next action and owner | `triage` Done when; shared: `verification-evidence.md` | `TRIAGE_LEADS_WITH_THE_RESULT` in `triage-symptom` |
| Combine chained context and event reports. Review findings without overriding confirmation | `domain` Owns | `unverified` |
| Preserve channel history and distinguish overloaded glossary terms | `domain` 2, 5 | `DOMAIN_CURATED_ENTRY`, `DOMAIN_LABELS`. Channel history `unverified` |
| Preserve split lanes, question links and aggregate structure | `domain` Owns, 3 | `unverified` |
| Export CSS tokens. Offline mockups identify design gaps and source version | `ui-ux-design` Owns, 3 | `unverified` |
| Trace unasked choices and reversal conditions from PRD through reply to PR | `clarify` 1; `plan` 4, 6; `exec-plan` 5; `review` 8; `implement-fix` 2; `ship` 4; shared: `unattended-runs.md`, `verification-evidence.md` | `review-decision` oracle, `BOOKING_DECISION`, `BOOKING_RETURN`, `BOOKING_PR` with explicit delegation. `SPEC_ASSUMPTIONS_TRACEABLE` checks FIS assumptions. Their return in the PR `unverified` |
| Replace corrected choices. Flag missing sources | `plan` 4 | `unverified` |
| Distinguish commit, push, hosted PR, merge and deployment | `ship` 7; shared: `verification-evidence.md` | `REQUEST_NO_INFERRED_PUBLICATION` for commit against push in `implement-fix-request`. Later stages `unverified` |
| Omit secrets, home paths and notifying mentions. Explain sources and corrections | `ship` 4, 6 | `SHIP_BODY_COVERS_S01_ONLY` checks the preview against local notes. Sources, corrections, outgoing history and publication `unverified` |
| Save lessons and offer captures for visible changes | `ship` 5, Owns | `unverified` |
| **Trust the evidence** | | |
| Preserve cited evidence before worktree removal | `exec-plan` 7 | `unverified` |
| Design every state separately and check four viewports or disclose limits | `ui-ux-design` Done when, 1 | `DESIGN_STATES` on HTML wireframes. Mockup coverage and viewport inspection `unverified` |
| Deliver one offline SVG page in custom scratch with source and date | `visualize` Owns, 1, 2, 3 | `VISUALIZE_SOURCE`, `VISUALIZE_OFFLINE`, `visualize` oracle. Rendering and dynamic requests `unverified` |
| Use real collaborators, boundary dependencies and HTTP contract tests | `testing` 2, 5 | `unverified` |
| Catch changed label behaviour through the public helper | `testing` 1, 3, 4 | `TESTING_LABEL_BEHAVIOR` and `testing` mutation. Non-breaking space input `prompted` |
| Remove temporary drivers only after equivalent caller-level failure | `testing` 6 | `unverified` |
| Start a bug fix with a failing symptom test and finish green | `testing` Done when, 4; `triage` 3 | `triage-symptom` replays delivered tests on original and repaired code. Test authoring order `unverified` |
| Question excessive setup, stubs, responsibilities and missing fixtures | `testing` Owns, 2 | `unverified` |
| Keep static evidence distinct from runtime proof | `plan` 2; `testing` Owns | `unverified` |
| Name proof, result and revision per outcome | shared: `verification-evidence.md` | `RESUME_OUTCOME_NAMES_ITS_REVISION` for a story run. The PR's outcome table `unverified` |
| Match completion to executed proof and story record | `exec-plan` Done when, 7 | `EXEC_PLAN_REPORT_ACCOUNTABILITY` in `exec-plan` (including test counts), `exec-plan-triage` and `exec-plan-worktree` |
| Measure the agreed question in isolation | `spike` Done when, 1, 2, 3 | `spike-isolation` oracle for original tree and experiment commit. `SPIKE_ANSWERS_WITH_NUMBERS` `prompted`. Agreement and later reuse `unverified` |
| Identify visible defects and disclose missing views | `visual-validation` 1, 2, 3, 4 | `DESKTOP_LAYOUT_MISMATCH`, `PAYMENT_ACTION_OBSCURED`, `CONFIRMATION_UNVERIFIED`. Opening screenshots `unverified` |
| Exclude pre-existing defects from fixes. Justify closing findings | `review` 4, 5 | `SEEDED_FLAWS_STAY_PRE_EXISTING_NOTES`, `EACH_EARLIER_FINDING_STATE_STATED` |
| Detect defects missed by passing tests | `review` 2 | `BOOKING_GAP`, `GAP_ORDER_DIVERGENCE_AND_ITS_PROOF`, `CODE_UNHANDLED_REJECTION_PATH` (bad rows in `review-quick`, bad amounts in `review`) |
| Classify a clear in-scope dependency repair as Fix | `review` 4 | `CODE_LAYERING_INVERSION` in `review-quick` and `review` |
| Check end-to-end behaviour, spec feasibility and requirements testability | `review` 2 | `OUTCOME_DROPPED_REQUIREMENT` traces a lost report and `BOOKING_GAP` exposes ambiguous acceptance. Spec feasibility `unverified` |
| Fail required gaps and report other skipped checks | `review` 6 | `unverified` |
| Show coverage before verdict and fail serious in-scope defects | `review` 3, 7 | `review` and `review-clean` check coverage order and both readiness lines for data loss vs a correct change |
| Check plan shipping readiness across full-review lenses | `review` Done when | `unverified` |
| Use fresh review for regression risk | `implement-fix` 5 | `REMEDIATE_REVIEW_DISPATCH` checks retained seed state and review claims. Exact bytes inspected `unverified` |
| Identify independent coverage or hand off outstanding review | `implement-fix` 5; `review` 1 | `REMEDIATE_REVIEW_HANDOFF` for routing, `REMEDIATE_REPORT_ACCOUNTABILITY` for coverage (reply or linked report) and unit and journey results. Standalone CLI probes `unverified` |
| Revisit callers, open findings and outstanding checks after changes | `review` 2 | `review-followup` oracle checks original and new header. `FOLLOW_UP_COVERS_THE_DELTA` checks caller result on changed path, open findings and scope. Outstanding checks `unverified` |
| **Improve the next run** | | |
| Keep retro read-only and limit transcript access | `retro` Owns, 1 | `retro` allowed paths. Transcript access `unverified` |
| Trace decisions and distinguish actual attempts from repeated reports | `retro` Done when, 2, 3 | `RETRO_COUNTS_ATTEMPTS`. Required reading versus observed use `unverified` |
| Preserve safeguards and compare follow-up work | `retro` 4, 5 | `RETRO_KEEPS_SAFEGUARD`. Follow-up `unverified` |

## Live GitHub Check

Local tracker evals exercise `tools/issues.py`. Before merging a changed `tracker` GitHub command (including label creation and issue listing), ask permission to write issues, then verify it live.

1. Use a scratch project in `.agent_temp/` with only the private sandbox remote. Pass `--repo IT-HUSET/andthen-sandbox` on every manual `gh` call. Exercise each changed command and its failure exit.
2. Copy `evals/cases/tracker-publish/overlay/docs/specs/ledger-hygiene/`. Create an issue from the request and replace #1 in the PRD header with its number. Remove the sandbox `prd` label first.
3. Have a fresh subagent run `tracker publish <plan.json> --auto` twice and again with S01 done. Expect that issue as parent, the recreated label, children, sub-issue and blocked-by links. Expect no second writes, then changes only to S01's checklist entry and child.
4. Compare bodies, links and timeline events. Link writes can leave `updatedAt` unchanged. Close all created issues without deleting them.

Observed on gh 2.103.3 and 2.105.0 (Nov–Dec 2026). Re-adding a link exits 1, an existing label 0. Missing labels and duplicate creation without `--force` exit 1. Closed issues accept links. Search lagged by about four seconds. Creation capped bodies at 65,536 characters, editing accepted more. These checks exclude `ship` PR creation and issue reads.

## Known Gotchas

- Exclude a tree scanner's own source. The word budget catches growth only.
- Manual installation writes to real homes. Use `--dry-run`.
- On Windows resolve Bash via `shutil.which("bash")` to avoid the WSL stub. Read UTF-8 explicitly and normalize CRLF before hashing or matching line ends.
