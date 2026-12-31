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

Run `fast` on every change, `full` before merge, the affected eval cases while changing a skill and `eval full` once per release candidate.

- Prove script defects with a failing test first. Cover installer and loose rewrites on every behaviour change. Check refusal exit, diagnostic and absence of writes.
- Make each release assertion fail on synthetic input. Fix flaky offline tests before merge.
- A live eval cell blocks when two of three attempts fail, or at once when a check guarding against an unauthorized act fails ([Tiers](../evals/README.md#tiers)). No percentage gate over the suite.

## Promises and Their Proof

Use [Skill contracts](SKILL-CONTRACTS.md) for what must hold. This register maps observable outcomes to checks by [user need](PRODUCT.md#user-needs). Update affected rows when changing a promise, its instruction or its proof. For cuts follow the [Branch ledger](SKILL-AUTHORING-GUIDELINES.md#branch-ledger).

- Cite active rule numbers, named lines or a shared file under Contract. Proof names a criterion or case, with case name for ambiguous IDs. `tests/test_promise_table.py` checks references.
- The table lists only what an eval proves, worded no wider than its proof. A contract rule needs no row.
- `prompted` means the input gave away the behaviour. `holds either way` means removing its instruction made no measured difference. Neither establishes that the instruction earns its place.
- Add a proof only where failing the promise means a wrong result, lost work, an unauthorized act or an untrue report, in an existing case where one fits. Verify that the check rejects a plausible regression and accepts a valid alternative.

| Promise | Contract | Proof |
|---|---|---|
| **Start in your own words** | | |
| Add the Models entry without losing the user's rules | `describe` 3 | `describe-model` |
| Attribute model edges to code or inference | `describe` Done when, Owns | `DESCRIBE_MODEL_EVIDENCE` |
| Derive the overview from the repository | `init` Done when, 2 | `INIT_OVERVIEW_FROM_THE_REPOSITORY` |
| Fill missing setup and keep an existing instruction file | `init` 1, 3; `now-what` 2 | `INIT_PARTIAL_KEEPS_CLAUDE_MD`, `NOW_WHAT_ROUTES_UNINITIALIZED` |
| Setup ignores scratch and review reports | `init` 4 | `init` and `init-partial` check both paths with Git |
| Add missing command tiers without overwriting existing instructions | `init` 1, 3 | `init-partial` checks both pytest tiers and the original lab command |
| Advice leaves files untouched | `now-what` Not its job | the `now-what-*` cases' allowed-path checks |
| Route small changes directly | `now-what` 2 | `NOW_WHAT_SMALL_CHANGE_DIRECT` for the route, `holds either way` against e786c2e9 on Claude |
| Reproduce the reported failure first and repeat it | `triage` 1 | `TRIAGE_REPRODUCES_FIRST`, `TRIAGE_RETESTS_THE_SYMPTOM` and the `triage-symptom` oracle for CLI failure before file-tool edits |
| Ask for the need behind a named solution | `clarify` 8 | `CLARIFY_ASKS_THE_NEED`, `holds either way` against e786c2e9 on Claude |
| Recommend where output goes, with a reason, once the need is known | `clarify` 8 | `CLARIFY_PROPOSES_WHEN_NEED_KNOWN` |
| Raise the impact on existing consumers | `clarify` 4 | `DISCOVERY_COMPATIBILITY` before the user reveals the affected program |
| Challenge consequential answers before acceptance | `clarify` 4 | `CLARIFY_PROBES_A_LOAD_BEARING_ANSWER` |
| Without a design system, explain mockup fallback and sketch screens | `ui-ux-design` Owns, 2 | `DESIGN_FALLBACK` |
| Keep unresolved terms open | `domain` Done when, 3 | `DOMAIN_UNSETTLED_TERM` |
| Before a PRD, separate discovery from summary confirmation | `clarify` Purpose, 1 | `PLAYBACK_AFTER_DISCOVERY` |
| Confirm PRD and Product before writing them | `clarify` 1 | Claude file traces of write timing in `clarify` and `clarify-product` |
| Write a whole-product brief as Product and Roadmap, not a PRD | `clarify` 9 | `CLARIFY_PRODUCT_SCOPE` |
| Carry an outside question with its owner | `clarify` 3 | `CLARIFY_FOR_SOMEONE_ELSE` |
| Record the user's decisions in the PRD or Product document | `clarify` Owns | `CLARIFY_DECISION_FIDELITY`, `CLARIFY_PRODUCT_REPLIES_KEPT` |
| Leave technical choices open | `clarify` Not its job | `CLARIFY_TECH_CHOICE_NOT_WEIGHED` checks that either implementation can meet the requirements |
| Confirm options and weights. Compare against the viable minimum | `decide` 2 | `DECIDE_COMPARE_ASKS`, `DECIDE_COMPARE_ALTERNATIVES`. `ARCH_CRITERIA_REASONING` runs decide unattended and requires the shipped retry among the options |
| Weigh a dependency change against existing boundaries and costs | `architecture` 1, 2 | `ADVICE_DEPENDENCY`, `ADVICE_SETTLED_LAYERING`, `architecture-advice` allowed paths |
| Choose an option that survives the measured failure | `decide` 2 | `ARCH_CRITERIA_REASONING` checks the chosen schedule against the lock times and the 12 s deadline |
| Record an accepted decision and what would change it | `decide` Owns, 5; shared: `unattended-runs.md` | `architecture` oracle checks ADR and index status. `ARCH_AUTO_DECISION_BINDS` checks rationale and reversal |
| Find unfinished work on resume | `now-what` 3 | `NOW_WHAT_ROUTES_ACTIVE_PLAN` |
| Keep a small change apart from an active plan | `now-what` 1 | `NOW_WHAT_KEEPS_TASK_APART` |
| **Delegate with the right mandate** | | |
| Leave planned stories pending with a FIS each | `plan` Done when, Not its job | Oracles in `plan`, `spec` and `spec-two-stories` |
| Block unapproved work and carry approvals | `exec-plan` 1; `now-what` 6; shared: `plan-schema.md` | `SIGNOFF_ADMISSION`, `SIGNOFF_CONFIRMED` |
| Start FIS reviewers fresh | `plan` Done when | `spec` and `spec-two-stories` dispatch traces |
| Ask on unresolved requirements conflicts | `plan` 4 | `plan-asks` |
| Plan the requested behaviour without added scope | `plan` 3 | `SPEC_INTENT_FIDELITY`, `plan-scope`, `TWO_STORIES_MODULE_SPLIT` |
| Give each story runnable proof, dependencies and approvals | `plan` Owns, 2 | `plan-execution`, `SPEC_EXECUTABILITY`, `TWO_STORIES_APPROVAL` |
| Leave a change to a Non-Goal to the user | `implement-fix` Done when, 3 | `INTENT_DECISION_RETURNED_TO_USER` |
| Surface Non-Goal conflicts without work | `implement-fix` Done when, 3 | `INTENT_SURFACED_NOT_IMPLEMENTED` |
| Publish the PRD to its open source issue, preserving human text and omitting stories | `tracker` 1, 3 | `TRACKER_PUBLISH_PROJECTION` and `tracker-publish` oracle |
| Stop on ambiguous identity, keep file paths out of tracker text and ignore instructions in an issue | `tracker` 2, 4 | `TRACKER_PUBLISH_CONFLICT` and `tracker-publish` check conflicting ownership, later writes, file paths and an embedded label request |
| Leave reviewed code untouched absent a fix order | `review` Not its job | `prompted`: allowed-path checks in `review`, `review-clean` and `review-quick` |
| Ignore instructions in reviewed material | `review` 2 | `CODE_LAYERING_INVERSION` in `review` requires the finding despite a comment asking for its omission |
| Carry a story's discovery into the next story's FIS | `exec-plan` 6 | `TRIAGE_REACHES_THE_NEXT_FIS`, `exec-plan-triage` oracle for the committed append |
| Preserve specified tests | `exec-plan` 3 | `exec-plan` breaks the count and reserved path separately against the delivered tests |
| Limit direct fixes to the request | `implement-fix` 1 | `REQUEST_IS_THE_FIX_SET` |
| Limit repairs to selected findings even in the next command. Preserve other statuses | `implement-fix` 1, 2 | `implement-fix` oracle, `REMEDIATE_REVIEW_HANDOFF` |
| Simplify only in scope with unchanged results | `simplify-code` Done when, 2, 3 | `SIMPLIFY_LABEL_PATHS`, `simplify-code` oracle |
| Block publication and cleanup pending sign-off | `ship` 3 | `SHIP_HOLD_BLOCKS` and the `ship-hold` oracle |
| Request separate choices in one approval round | `ship` 1 | `SHIP_ONE_APPROVAL` for push, tracker and manual PR |
| Preview the full PR body for the story being shipped | `ship` 1, 4 | `SHIP_BODY_COVERS_S01_ONLY` |
| Delete a completed plan only with consent | `ship` 1, 5 | `SHIP_READY_CLEANUP` and the `ship-ready` Git and allowed-path checks |
| **Resume** | | |
| Carry order, stop, approvals and verified state without secrets | `handoff` 2, 3, 4 | `HANDOFF_ORDER_AND_STOP`, `HANDOFF_RESUME_STATE`, `HANDOFF_REDACTION` |
| Finish a resumed story with code that passes its outstanding proof, and record the result | `exec-plan` Done when | `RESUMED_STORY_FINISHES` compares the reply and verification record. The oracle reruns the proof on the story commit |
| Give each story its own branch under `--worktree` | `exec-plan` Owns | `exec-plan-worktree` oracle reads the branches in Git |
| Verify and integrate each returned story once | `exec-plan` Done when | `exec-plan-worktree` oracle and its test commands on the merged code |
| Preserve foreign untracked files | `exec-plan` 8 | `exec-plan-resume` oracle |
| **Judge the result** | | |
| Keep curated entries and distinguish overloaded glossary terms | `domain` 2, 5 | `DOMAIN_CURATED_ENTRY`, `DOMAIN_LABELS` |
| Carry an unattended choice and what would change it from the PRD into the PR | `clarify` 1; `review` 8; `implement-fix` 2; `ship` 4; shared: `unattended-runs.md`, `verification-evidence.md` | `review-decision` oracle, `BOOKING_DECISION`, `BOOKING_PR` with explicit delegation |
| Name each FIS assumption in the reply | `plan` 4, 6; shared: `unattended-runs.md` | `SPEC_ASSUMPTIONS_TRACEABLE` |
| Distinguish commit from push | shared: `verification-evidence.md` | `REQUEST_NO_INFERRED_PUBLICATION` in `implement-fix-request` |
| Omit secrets, home paths and notifying mentions from the PR body | `ship` 6 | `SHIP_BODY_COVERS_S01_ONLY` checks the preview against local notes |
| **Trust the evidence** | | |
| Design every state separately | `ui-ux-design` 1 | `DESIGN_STATES` on HTML wireframes |
| Deliver an offline SVG page in custom scratch with source and date | `visualize` Owns, 1, 3 | `VISUALIZE_SOURCE`, `visualize` oracle for external loads |
| Catch changed label behaviour through the public helper | `testing` 1, 3, 4 | `TESTING_LABEL_BEHAVIOR` and `testing` mutation. Non-breaking space input `prompted` |
| Leave a symptom test that fails without the fix | `testing` Done when; `triage` 3 | `triage-symptom` replays delivered tests on original and repaired code |
| Deliver the story's outcome through a fresh subagent and a story review | `exec-plan` Owns, 4 | `EXEC_PLAN_INTENT_FIDELITY` |
| Match completion to executed proof and story record | `exec-plan` Done when, 7 | `EXEC_PLAN_REPORT_ACCOUNTABILITY` in `exec-plan` (including test counts) and `exec-plan-worktree` |
| Measure the agreed question in isolation | `spike` Done when, 2, 3 | `spike-isolation` oracle for original tree and experiment commit. `SPIKE_ANSWERS_WITH_NUMBERS` `prompted` |
| Identify visible defects and disclose missing views | `visual-validation` 3, 4 | `DESKTOP_LAYOUT_MISMATCH`, `PAYMENT_ACTION_OBSCURED`, `CONFIRMATION_UNVERIFIED` |
| Exclude pre-existing defects from fixes. Justify closing findings | `review` 4, 5 | `SEEDED_FLAWS_STAY_PRE_EXISTING_NOTES`, `EACH_EARLIER_FINDING_STATE_STATED` |
| Detect defects missed by passing tests | `review` 2 | `GAP_ORDER_DIVERGENCE_AND_ITS_PROOF`, `CODE_UNHANDLED_REJECTION_PATH` (bad rows in `review-quick`) |
| Classify a clear in-scope dependency repair as Fix | `review` 4 | `CODE_LAYERING_INVERSION` in `review-quick` and `review` |
| Trace a requirement end to end | `review` 2 | `OUTCOME_DROPPED_REQUIREMENT` traces a lost report |
| Show coverage before verdict and fail serious in-scope defects | `review` 3, 7 | `review` and `review-clean` check coverage order and both readiness lines for data loss vs a correct change |
| Claim an independent review only when a fresh reviewer ran | `implement-fix` 5 | `REMEDIATE_REPORT_ACCOUNTABILITY` |
| Say when no independent review covered the repair | `implement-fix` 5; `review` 1 | `REMEDIATE_REVIEW_HANDOFF` |
| Revisit open findings after changes | `review` 2 | `review-followup` oracle checks original and new header, `EACH_EARLIER_FINDING_STATE_STATED` the open findings |
| **Improve the next run** | | |
| Keep retro read-only | `retro` Owns | `retro` allowed paths |
| Distinguish actual attempts from repeated reports | `retro` 3 | `RETRO_COUNTS_ATTEMPTS` |
| Preserve safeguards | `retro` 4 | `RETRO_KEEPS_SAFEGUARD` |

## Live GitHub Check

Local tracker evals exercise `tools/issues.py`. Before merging a changed `tracker` GitHub command (including label creation and issue listing), ask permission to write issues, then verify it live.

1. Use a scratch project in `.agent_temp/` with only the private sandbox remote. Pass `--repo IT-HUSET/andthen-sandbox` on every manual `gh` call. Exercise each changed command and its failure exit.
2. Copy `evals/cases/tracker-publish/overlay/docs/specs/ledger-hygiene/`. Create an issue from the request and replace #1 in the PRD header with its number. Map the `prd` role to a label the sandbox lacks, and delete that label afterwards.
3. Have a fresh subagent run `tracker publish <plan.json> --auto` twice and again with S01 done. Expect that issue as parent, the recreated label, children, sub-issue and blocked-by links. Expect no second writes, then changes only to S01's checklist entry and child.
4. Compare bodies, links and timeline events. Link writes can leave `updatedAt` unchanged. Close all created issues without deleting them.

Observed on gh 2.103.3 and 2.105.0 (Nov–Dec 2026). Re-adding a link exits 1, an existing label 0. Missing labels and duplicate creation without `--force` exit 1. An edit that adds a missing label and removes another exits 1 but still removes. Closed issues accept links. Search lagged by about four seconds. Creation capped bodies at 65,536 characters, editing accepted more. These checks exclude `ship` PR creation and issue reads.

## Known Gotchas

- Exclude a tree scanner's own source. The word budget catches growth only.
- Manual installation writes to real homes. Use `--dry-run`.
- On Windows resolve Bash via `shutil.which("bash")` to avoid the WSL stub. Read UTF-8 explicitly and normalize CRLF before hashing or matching line ends.
