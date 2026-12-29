# Decisions: Authoring

Rationale, evidence, history, and reopen conditions for the **Authoring** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## PRD acceptance criteria are EARS rules, FIS scenarios their examples

Adopted 2026-10-18. Each acceptance criterion a FIS keeps from its source is a seed its scenarios must cover (`fis-contract.md`), and the FIS self-reviewer is given that file. The Validation and Error Handling lists the EARS rules replaced were not criteria, so nothing carried an error case into one. The gain in caught error and state cases is inferred, not measured.

Reopens on recorded plan runs whose scenarios still miss the PRD's `If` rules.

## Preflight closes, never holds

Every story Preflight closes stays `pending` with its FIS, and what an assumption leaves unclear is the executor's to settle by best reading, so there is no `Closure:` verdict, hold, or reviewer re-entry per answer. `exec-plan`'s pre-run checks are *admission*; the preflight name stays with the interview 0.x users know.

2026-11-27: The maintainer approved retaining `blocks: no` batch items as assumptions in attended bundle Preflight after the oracle checks them.
The Pipeline oracle ratified 66 of 103 items as written, changed 10, and grouped the other 27 into three plan-wide items.
The requirement round still runs before authoring, and a recommendation the user ratifies becomes a decision.
2026-12-01: The one-story self-review records its `blocks: no` Notes as `ASSUMPTION:` lines too, without the oracle check, because a lab run made seven of them FIS constraints, which neither `Assumed:` nor `ship`'s `Decided without asking` table gathers.
2026-12-07: `clarify` marks each `blocks: no` Note it writes under the PRD's `Assumptions` `(from review)`, and the Note stands unless the user strikes it.
2026-12-08: A story a Preflight answer adds is cut, authored and reviewed with its seams as breakdown Step 5 handles an unowned leg, because it is authoring, not integration: 0.30's S15 was authored after the bundle's only review.
2026-12-11: The late story retains the approved source. Only nonblocking items other than scope trades remain assumptions. The close names proposed trades and unresolved items, without another question: the `plan` eval's `plan-handoff` criterion fails a new question and 0.30 stalled 15 h on a late one. Use the existing partial-bundle stop if no valid FIS can be written.
Re-reviewing integrated answers was rejected: in 0.30's S04, 31 % of whose words postdate the review, the F9 and F4 statements were already in the author's pre-review write.

Reopens on a run where an executed assumption shipped behaviour the plan-level review did not catch, the requirement round silently settled a contradiction, or a plan-level finding traced to a sentence first written while integrating a Preflight answer.

## The model judges which forks need the user

Contract-owned forks asked by rule: `plan`'s uncovered screens and its slice-or-keep question, and whether a skill that commits starts a feature branch before its first commit on a shared branch (`verification-evidence.md` § The commit rule). `plan` joined that rule on 2026-12-07, at the maintainer's word, asking with its first questions, because in a newcomer run of 1.4.2 no skill mentioned a branch or a commit before `exec-plan`, and `now-what`'s own branch step was dropped for it.

The feature-scope `clarify` run asks which part comes first when the input holds several, as the interview's order rather than a must-ask rule, for the reason below.

On 2026-09-24 three rounds of per-case asking rules moved the `plan` eval to 1 of 5. A fixture with one fork that has no defensible default passed on the first two runs with no skill change, and the third failed only on a rubric that contradicted the skill. The asking-eval rubric rule comes from that third run.

2026-12-08: A FIS is written to the PRD clause and only the owner narrows it. Preflight asks about the narrower reading by rule, as for a scope trade, and unattended runs keep the clause. In 1.3.0–1.4 a narrowing settled in the FIS caused 8 plan-level escapes, 5 of them MEDIUM (0.29 F24, F25, F28; 0.30 F11–F13; gift card F16), and the one the bundle self-review raised (0.29 F25) still shipped settled.

Reopens on a run where a fork with no defensible default shipped as an assumption, or a bench where narrowing questions crowd out requirement questions.

## Scope trades are a self-review Note and a preflight question, not a skill

Trade Notes never block, because the design meets the requirements as written. The reviewer is the only agent holding both the design and the whole PRD, so a separate skill would only add surface.

2026-12-01: a run closed a trade on an ADR's rejected floor alternative, where the text also allowed asking it.

Reopens if trade Notes go unanswered in practice.

## The walking skeleton sets authoring order

Adopted 2026-11-27.
The Pipeline plan took 56.9 minutes to author ten FIS after 1.4.0 added line-overlap edges to `dependsOn` for worktree execution.
It still left three chain legs without an owner.
The cut names each seam in the owning story's scope so the authors can work from the same plan.
Bundle review sends a leg without an owner back to the cut, then reviews the re-authored FIS and affected seams.
`dependsOn` retains its execution contract.

Reopens if a comparable replay exceeds eight unowned legs plus blocking bundle Notes, or needs a second re-author wave.

## Document review is an authoring gate, not a `review` lens

The rubric stays out of the author-loaded `fis-authoring-guidelines.md`, so the author never reads the rubric it is judged by. There is no `--mode doc`: invoking `review` loaded roughly 9,000–12,000 instruction words to apply a few mechanical edits, and its matrix, report, and routing had no reader on those paths. Routing is a `blocks:` attribute on each Note, and bundle coverage a per-FIS roster the breakdown's gate checks.

Reopens if a hand-written PRD or FIS needs a standalone review that `clarify` amendment or a `plan` rerun cannot give, or a several-story `plan` eval shows the roster missing a FIS-local defect.

2026-12-29: `plan --cold-read` adds a second, opt-in kind of fresh reader.
On a field run over a several-story bundle, after authoring, the bundle self-review and the oracle had run, three rounds of readers doing the executor's job, graded against an answer key, still found defects an executor would have built on, many of them spec-versus-code drift the rubric pass leaves as `blocks: empirical` Notes.
It runs before Preflight, after the self-review or the breakdown's Step 5, so its residue joins the one Preflight sitting and the oracle's items, and Preflight still asks once and integrates once.
The reference lives in `plan`, its one consumer, and spells the reader's brief at its dispatch, so the reader never reads the grading.
Rejected: on by default for bundles, which changes the cost of every several-story run on one run's evidence; after Preflight, which needs a second sitting and a re-review `preflight.md` rules out; a `coldRead` record in `plan.json`, which nothing reads and which a FIS revision would leave false; and an `exec-plan` hook, because `exec-plan` may not rewrite FIS prose and its Drift Notes and between-story triage already carry drift found during execution.
Accepted: a rules adopter running `plan` by name may now be offered the flag up front.
Reopens if an `eval compare` of a bundle with and without the flag shows no difference in what the executor builds, or if runs show the flag used on most bundles, which argues for a default.

## `plan` has no re-entry handling

No revise-in-place or regeneration that keeps story state. A Cookbook recipe says what to write. Supersedes "Unstarted specs are re-authorable" (2026-09-29, maintainer ruling).

2026-12-18: `superseded/` is withdrawn, at the maintainer's word.
From 1.0.0 `clarify` moved a started plan and its FIS files there before a re-plan, to keep `plan` from overwriting executed rows.
No run showed that overwrite and no eval graded the move.
The move took the plan away from `review` and `ship` until a replacement existed, and 1.6.0's own PRD was left stale to avoid it.
1.6.0 had also grown, unshipped, a block in `now-what` and `decide` until the user moved the files by hand, and a replacement branch in `plan-schema.md` § Story revision.
`plan` keeps one sentence in their place: a story past `pending` keeps its row and FIS, and a change to its work is a new story.
It is a live-work guard, kept because the overwrite is destructive and a gitignored bundle cannot be restored.
Rejected: moving the files in `plan` at its first write, which keeps the folder and its readers in `ship`, `review` and `now-what`.

Reopens on a run where `plan` rewrites or drops a started story's row or FIS.

## A FIS carries only what the executor would miss

The reason is signal and drift, not execution cost: reading a 6,000-word FIS is 2–5% of an `exec-plan` run, whose cost is turns × context. **Need-to-know** and by-reference `Verify` coverage are the authoring rules that carry it.

2026-11-27: The ten Pipeline specs named the changelog on 38 lines and repeated a person's sign-off across all ten.
The executor owns changelog and `Learnings` updates, review and visual capture, and the FIS cites the UI states the latter checks.
A person sees their sign-off in Preflight.

Also tried and dropped: a contradiction class in the self-review, lifting the Architecture Decision line cap (the section doubled).

Reopens if an executor starts handing FIS excerpts to workers.

## Over-engineered work is discarded, and the PRD is cut first

The first evals harness (16k lines, never ran) was redone small rather than pruned, because a PRD prescribing release-grade guarantees regenerates the same bloat.

## Rejected concepts are Product non-goals, not a registry

Reopens if a project needs per-request provenance a bullet cannot carry.

## `plan`'s closing reply states each story's approach

Adopted 2026-11-19 on an `oracle` second opinion, with no new run.
The eight retained `--auto` closings of the `spec` and `spec-two-stories` cases show the gap: all five two-story closings list the stories, `Decided:` and `Assumed:` and state no story's approach, while both one-story Claude closings already print an `Approach:` bullet unprompted.
Of their 13 FIS, 5 carry a floor line and none a `Flow`.

The label is the FIS's own field name.
The entry is reworded, not quoted, because nothing parses the reply, `Decided:` and `Assumed:` lines already reword their FIS, and a floor line can cite a FIS-internal id (`SC02`) that means nothing with the file closed.
It lives in `preflight.md` § Ending because only a run where Preflight ran closes on it (`--batch` skips Preflight, and a run that stops early for another skill closes before it), so the text needs no branch.
It is read from the FIS at the close because the story brief keeps the approach out of `plan.json`, and a copy in the `--batch` report would be stale once the bundle review and Preflight edit the FIS.

Rejected: the `Flow` per story, a confirmation question as `clarify` and `decide` ask (it reopens "Preflight closes, never holds"), an `approach` field in `plan.json`, and a quoted line.

No eval criterion grades the block: `spec-two-stories` dropped its own criterion on 2026-12-08, because it graded a restatement of the FIS rather than the skill's outcome.

Reopens on a run whose `Approach:` entry contradicts the FIS it describes, or on closings where the block grows into a summary of each FIS.
