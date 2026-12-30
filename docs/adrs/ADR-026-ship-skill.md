# ADR-026: Ship the branch with a `ship` skill

## Status
Accepted. Recorded 2026-10-03.

Supersedes the Still Current note "No `close-plan` verb", deleted from `Decisions` with this record, and `plan-schema.md` § Shipping's "The user ships it, and no skill does". It also replaces the "commit and open the PR yourself" guidance that took the place of `quick-implement`'s PR creation. `implement-fix` itself still never commits.

*Amended 2026-10-06: story commits no longer carry each FIS's Intent and Expected Outcomes, and `ship` no longer keeps them unsquashed. Squash merging is the common case, and it keeps no branch commit in the base branch's history, so in the common case the commits are no durable record. A squash message listing every story's message also does not scale. The requirements file and the PR body, which `ship` writes from each FIS before deleting the bundle, carry the intent. `ship` never repoints a link at a branch commit, and it leaves the squash message to the host and the merger.*

*Amended 2026-10-06: the PR body also states whether the change is a one-way or two-way door and its blast radius, linking the ADR that settled a one-way door, so the reviewer knows which changes to read slowly. It is always written, because a missing line reads as two-way, and it adds no ask.*

*Amended 2026-10-15: on the remote's default branch, outside `--auto`, `ship` asks once before its first commit whether to start a feature branch, as `exec-plan` does, because the pull request opens from the current branch. The push keeps its one ask. Without a remote there is no pull request, so nothing is asked.*

*Amended 2026-10-21: `ship` no longer deletes the bundle unasked. Deletion is asked inside the one existing question, step 5 for a ready plan and step 1's ship-anyway question while the plan is not ready, and the recommendation is delete for a ready plan, keep otherwise. The reason is that the maintainer wants the option of keeping specs as a record past the merge. A ready plan whose bundle stays, kept or untracked, carries `shipped: {at, pr}` in `plan.json` unless the push is declined, and a deletion stamps a `> **Shipped**:` header line into the `prd.md` it keeps, because a squash merge erases the deletion and file content survives it. Either way `now-what` reads the bundle as a record and not as mid-flow work. With no remote the bundle question is the only ask, and `--auto` takes the recommendation and records an `ASSUMPTION:` line.*

*Amended 2026-10-22: a declined push also leaves the bundle undeleted. The deletion, the `> **Shipped**:` stamp, and the `shipped` marker happen only when the push goes ahead, with no remote, or under `--auto`, which writes `pr` as null. Until then the bundle, `prd.md`, `plan.json`, and design folders stay as they were for the next `ship` run.*

*Amended 2026-10-23: the PR body ends on a fixed `## Ship summary` section, a contract a viewer parses: andthen-studio 0.2 joins a shipped PR to its PRD requirements, each outcome's proof, each lens's verdict, and the read-closely items with no agent run. Its shape lives in `ship`'s `references/pr-section.md`, and `scripts/fixtures/renders/pr-description.md` is the sample a viewer pins, so changing a heading, label, table header, or token breaks it. It repeats the prose and never replaces it, and a body without it stays valid. Markdown tables were chosen over a hidden JSON comment, which GitHub hides and which drifts from the prose, and over a flat outcome list, which loses which story delivered what. Requirement IDs are traced through each story's `sourceRefs` to the PRD's `#### FRn:` headings, with no FIS template change, because FIS files already in flight carry no such tag.*

*Amended 2026-11-10: `implement-fix` commits its verified change, reversing "`implement-fix` itself still never commits", which this record carried over without a reason. The maintainer saw `review --fix` leave its fixes uncommitted where `exec-plan` commits, while `ship`'s own rule says a commit needs no ask because the branch history keeps it. One rule, `verification-evidence.md` § The commit rule, now covers `exec-plan`, `implement-fix`, both `review --fix` paths, `triage`, and `simplify-code`: commit only green work, by path, leaving a file that holds another session's edit uncommitted, and report the commit. On the remote's default branch, outside `--auto`, a run that will commit first asks once whether to start a feature branch, as `exec-plan` and `ship` already did. Those two keep their own copy of that sentence, because `exec-plan` asks before it loads the reference and `ship` never loads it. A run another skill invoked leaves its change for that skill, except an `exec-plan` story run, so a story keeps one commit. `testing` stays out, because a Prove-It test is red by design and written tests belong to the fix or story that commits them. `ship` still commits whatever a run left in the tree. Accepted gap: `review --fix` on a failed story's paths commits without the story's trailers, so that story's simplify pass misses those paths.*

*Amended 2026-11-10: the `## Ship summary` section, like per-story detail, sits in a `<details>` block where the host renders one, because its tables restate the prose for tooling and a reviewer scrolled past them. No heading, label, table header, or token changed: both parsers read the exact heading line to the next `## ` and skip the tag lines, so a body with or without the block parses the same, and andthen-studio renders the block collapsed.*

*Amended 2026-11-11: a pull request covers the stories whose `plan.json` rows its branch's own commits changed, every story when the base has no `plan.json`. On a team's per-story PRs into a milestone branch, the body had restated every merged story and listed its issues to close again. With no review report, the body no longer says no review ran, because each story's quick review writes none.*

*Amended 2026-11-15: `ship --auto` supplies consent for the branch push, required `Record: tracker` publication, and PR creation, so a runner can automate the outer loop through an open PR.
On the remote's default branch it starts a feature branch before editing, because pushing the default branch would publish the changes before PR creation fails.
This reverses the local-only `--auto` decision below and the 2026-10-22 amendment's always-null `pr`: a kept bundle records the PR URL once it opens in either mode.
Unattended runs take the cleanup recommendations; deletion, stamping, and marking happen when the push proceeds or there is no remote.
Attended runs keep the preview and one question before publication.*

*Amended 2026-11-18: the pull request's images are part of its publication, so `--auto`'s consent to open it covers them.
`ship` attaches step 3's SVGs and the screenshots through the host's upload, and recommends screenshots in the one existing question where the `Visual Validation` document exists.
An image that fails to upload is listed and the pull request still opens, because the merge decision does not rest on it.*

*Amended 2026-11-19: the PR body lists what a run decided without asking, in a visible `## Decided without asking` section holding one table (choice, where recorded, what would change it), because the FIS files that record those `ASSUMPTION:` lines, Drift Notes, and Interpretations go with the bundle and the reviewer answers for the choices.
It is a second parsed section outside the `<details>` blocks, not a fourth Ship summary table: andthen-studio 0.2.2's parser fails the whole Ship summary on a fourth table and ignores a section outside it, and the Ship summary sits collapsed where a reviewer does not read.
No Ship summary heading, label, table header, or token changed, and `pr-description.md` in the corpus carries the new section.
`Decisions` § Execution holds the rest.*

*Amended 2026-11-23: one pull request per story is a route `ship` and `exec-plan` name, where it lived only in the Cookbook. Four gaps closed, each read from the skill text, with no run behind them.*

- *The base had no rule. It is the request's target, else the base of the branch's open pull request, else the one other remote branch that holds the plan and heads no pull request, open or merged, into a branch holding it, else the default branch. Git records no branch a branch was cut from, and merged story branches stay on the remote, so the rule reads pull requests, and a base still ambiguous is asked, and unattended ends on `BLOCKED:`. A teammate's pushed branch with no pull request yet is the case left ambiguous.*
- *Open work no longer counts what a pull request does not ship. A covered story neither `done` nor `skipped` is open, unless no covered story has started. The plan-level conditions apply once every story is finished, on a pull request into the default branch or one whose base holds no `plan.json`. So a story's pull request and a plan's own pull request ask nothing in step 1, where step 1 had asked "ship anyway?" with no stated recommendation. Where work is open the recommendation is to finish first, and `--auto` ends on `BLOCKED:` before any push. A plan that is not ready keeps its bundle, and the 2026-10-21 question about it is asked only where step 1 asks.*
- *`exec-plan`'s hand-off named the next story after every story, which on a story's own branch stacks the next story onto it. It names `ship` where another remote branch already holds the plan and the branch has finished exactly one story, unless that story finished a plan the default branch holds, where the plan-level review comes first. Accepted: a branch meant to carry several stories, cut after the plan merged, gets that line once.*
- *A story's `Reviewed:` line had no home a fresh-session `ship` reads. The story run now appends it to the FIS's `## Implementation Observations`, and `ship` quotes it under Proof. The lens table still reads `not reviewed`, because a quick review gives no verdict. Rejected: an optional `verified.review` field in `plan.json`, a schema and parsed-contract change for a line whose findings already sit in the FIS.*

*Accepted the same day: on a story's own branch, discovery triage can append a requirement to a FIS a teammate is already building from. It arrives late, not silently: the merge usually stops on a conflict in that FIS, and the plan-level gap review now gives each Discovered Requirement a Coverage Matrix row (`lens-gap.md`). Rejected: a `ship` clause naming the append, which repeats `Decided without asking` and fires on a whole-plan pull request; projecting discoveries into the child issue; comparing FIS text across branches.*

*Amended 2026-11-20: § The commit rule commits a run's own hunks of a file that also holds another session's edits, through `git apply --cached`, reversing the 2026-11-10 amendment's "leaving a file that holds another session's edit uncommitted", because a path commit takes the file whole and the critical-rules starter already commits by hunk.
A file whose hunks cannot be separated still stays uncommitted and goes in the report.*

*Amended 2026-12-07, at the maintainer's word: the commit rule now covers `plan`, the first skill in the spec-driven path that commits. It commits the plan's directory and each uncommitted document the plan depends on, because the runs that wrote them commit nothing, and asks its feature-branch question with its first questions rather than before its first edit. `plan` prints no push command, so publication stays with `ship`, and `now-what` no longer starts a branch itself. In a newcomer run of 1.4.2, five skills left 24 planning files untracked on `main`, and no skill mentioned a branch or a commit before `exec-plan`.*

*Amended 2026-12-07, at the maintainer's word: the 2026-11-23 route for one pull request per story is cut back to what it cannot do without. `ship` no longer takes the one other remote branch holding the plan as the base, so on a story branch the user names it, and `exec-plan` no longer prints `ship` on a story's own branch. Kept: a pull request into a branch holding `plan.json` covers only the stories its branch's commits changed (2026-11-11), and the per-story open-work rule, without which every story pull request asks "ship anyway?" and `ship --auto` ends on `BLOCKED:`. Both cut gaps were read from the skill text with no run behind them; the Cookbook's team flow is now one pull request per feature. The same day, `ship` draws an SVG only when the request asks for one, so the 2026-11-18 amendment's SVGs are those; Mermaid or a text block stays the default.*

*Amended 2026-12-08: the 2026-11-10 amendment's accepted gap is moot. A story simplifies its own hunks before its proofs and review, inside its one commit, so no later simplify pass exists to miss the paths `review --fix` commits.*

*Amended 2026-12-09, at the maintainer's word: the feature-branch question and `--auto`'s branch start fire on a shared branch, the remote's default or one the project's written convention says pull requests merge into, because a project integrating into `develop` committed there unasked. The base gains the branch that convention names, between the open pull request's base and the default branch. Closing links still need a pull request into the default branch, a platform fact.*

*Amended 2026-12-10: `ship --no-push`, with or without `--auto`, leaves the push and the pull request to the caller and does everything else.
A workflow host that runs `ship --auto` and then pushes and opens the pull request itself, under its own approval of the reviewed commit, got a pull request it did not open, and its own publish failed.
The same day's first contract, `--no-publish`, published nothing and was replaced before release, because a host-delivered pull request then had no screenshots or recordings, and a published plan whose bundle the run deleted got no issue refresh.
The tracker writes need issue rights, not push rights, so they run under the flag with the same consent, before the deletion, and the captures are of the handed-off commit.
That closes `--no-publish`'s accepted gap of stale issues, and a failed `publish <plan.json>`, under any flags, now keeps the bundle, so its command can still run.
The run writes `pull-request.json` (base, head, headSha, title, body, attachments) and the attachment files into `--output-dir`, a host contract fixed in `ship`'s `references/pull-request-handoff.md`, because a pull request's images upload only once it exists. Version 2 binds delivery to the prepared commit so a later branch update cannot inherit its captures or approval.
The deletion, the `> **Shipped**:` stamp, and the `shipped` marker go ahead as if the push does, because the caller pushes those commits, and a kept bundle's `pr` stays null for the caller to set.
This brings back the original decision's local-only `--auto` for the push and the pull request as an opt-in, and leaves the 2026-11-15 amendment standing for runners that automate through the open pull request.
The flag removes a publication, not a question, so "only `--auto` reduces a run's asks" holds: attended, the one question covers the tracker preview, the bundle and design folders, and the capture offer.
A failed tracker write never ends the run on `BLOCKED:`, because the caller still owns the delivery.
Accepted: re-shipping after a caller that never pushed starts by reverting the deletion commit.
Rejected: `--no-publish`'s nothing-published contract, which the requesting host had asked for, because its pull requests lacked the captures and the issue refresh an attended run gives; and keeping it as an alias, because 1.5.0 had not shipped it.*

*Amended 2026-12-10 after branch review: `plan` selects individual output and dependency files for its commit. A directory pathspec can include another session's changes, including when the PRD is at the repository root. `ship` keeps the bundle after a failed parent lookup so it can resolve the tracker route and retry with the same files.*

*Amended 2026-12-30. One ask means one approval round on the complete preview. Separate prompts in that round let the user approve delivery, tracker writes and cleanup independently. Earlier branch or open-work decisions grant no publication consent. Declining applicable delivery still prevents deletion. A changed preview needs renewed approval under `ship` rule 1.*

## Context

**The workflow ends on a checklist.** Once a plan's stories are done and its plan-level review is clean, `review`, `implement-fix` on that review's report, and `now-what` print `Next: ship –` with four steps for the user:

1. Commit the fixes left in the working tree.
2. Land what is worth keeping from each FIS's Implementation Observations in `Learnings` or `Decisions`.
3. Delete `plan.json` and the FIS files.
4. Open the PR, keeping the story commits' messages, the only record left of each story's Intent and Expected Outcomes.

**Step 2 is judgment and can be skipped without a trace, and step 3 destroys its input.** andthen-studio's only close-out (`8d16a71`, 2026-09-17, a 0.x run) deleted 10 FIS files, 3,275 lines, and added no `Learnings` or `Decisions` entry. Its three doc edits only repointed links to the deleted bundles. One of those FIS, S02, recorded an unused `trellis_shelf` dependency, still in `pubspec.yaml` and recorded nowhere since. It also recorded that the generated embed map goes stale after a template edit, which the project's `AGENTS.md` covers only for a fresh clone.

1.0 already routes the actionable half. The plan-level review reads a FIS's open observations as findings (`full-review.md`), and `implement-fix` defers what it cannot fix to Tech Debt. Traps and design changes have no route but step 2. The evidence is one case, from 0.x, so the decision rests on it together with the next two points.

**The steps are spelled out in eleven places**: `plan-schema.md`, `now-what`, `full-review.md`, `implement-fix`'s close, three places in `plugin/README.md`, and five in the Cookbook. The Lean principle asks for one source per fact.

**Every comparable library ships this step** (survey of 2026-10-03): Superpowers `finishing-a-development-branch`, Compound Engineering `ce-commit-push-pr` and `ce-compound`, Anthropic's `commit-commands`, Matt Pocock's `pr`, GSD `ship`, Spec Kit's `git` extension and its community `ship`. Adoption is demand, not evidence under the Decision Rule, so it is context only.

## Decision

**A `ship` skill ships the current branch.** It is the 19th skill and the one owner of the close-out.

- **Any branch, input read leniently.** With a plan bundle on the branch, `ship` runs the plan close-out: it lands what the FIS observations hold worth keeping, then deletes the bundle, keeping the requirements file. Without one, it commits and opens the PR.
- **Open work is asked about, not gated.** An unfinished story or an open CRITICAL or HIGH finding is named and asked about once, recommendation first, per the Still Current note "A decision never stops a run".
- **All four steps, one ask.** The commit and the bundle deletion run without asking, because the branch history keeps both. One question before push and PR shows the title and body built from the FIS files and the plan's source. Under `--auto` the run stops before the push and prints the push and PR command, because opening a PR needs consent.
- **Written to intent.** The skill states outcomes and the reason behind each of its few hard rules: land before delete, carry story intent into the PR body, ask once before publishing. Routine git and host work is left to the model, per the Product principles Flexible and Intent-driven and the Skill-authoring guidelines.
- **The printers hand off.** `review`, `implement-fix`, and `now-what` close a ready plan on one `Next (fresh session):` line invoking `ship`, in place of the spelled-out steps.
- **It lands in the 1.0 RC line.**

## Consequences

**Easier**
- The knowledge step runs whenever a plan ships, by an agent applying the `Learnings` admission test, before the deletion that would lose it.
- The close-out has one source; the eleven restatements shrink to a `Next` line or a pointer.
- A branch without a plan still gets a commit and a PR.

**Harder**
- 19 skills, and one more always-loaded description against Codex's shared description budget.
- The skill needs a budget raise, partly offset by the removed restatements.
- AndThen now pushes and opens PRs, an outward-facing action, behind the one ask.
- The docs naming the close-out change: README, `plugin/README.md`, Cookbook, CHANGELOG, two migration-guide rows, and the Architecture document's artifact-lifecycle paragraph.

**Unchanged**
- `exec-plan` commits per story as before. (`implement-fix` never committing was reversed on 2026-11-10, see the amendment above.)
- Working artifacts stay branch-scoped, and the non-goal against keeping specs past merge stands; `ship` is now what enforces it.
- The plan-level review stays the judge of readiness.

## Alternatives Considered

1. **Fold the knowledge step into the runs that print `Next: ship –`.** Rejected: one procedure spread over three skills, and `now-what` would turn from router into executor.
2. **Plan branches only.** Rejected: an input gate no contract needs (Product, Flexible). A branch without a plan needs only commit and PR, which the same skill does with no extra rule.
3. **Steps 1–3, never push.** Rejected: the step that carries story intent into the PR stays manual.
4. **All four steps, no ask.** Rejected: nothing previews the PR body before it is published.
5. **After 1.0.** Rejected: the RC cycle still admits skills (ADR-025), and the docs describing the workflow's end change once rather than twice.
6. **Floor option: keep the printed checklist.** Rejected: the knowledge step stays skippable with no trace (studio `8d16a71`), and the eleven restatements stay.

## Implementation Notes

Plan it with the `andthen:plan` skill from this ADR. The items left open for that plan's Preflight settled on 2026-10-04:

- **PR body layout.** The project's PR template or named PR process sets it. The body states the intent, the outcomes, and their proof for a reviewer deciding whether to merge, from the plan's source (its requirements file or tracker item), each FIS's Intent and Expected Outcomes, each story's `verified.summary`, and the latest review's verdict, because the bundle and the review report never merge.
- **Commit message shape.** Left to the model and the project's conventions.
- **A design-changing Drift Note.** A recommended `Decisions` line, or a `decide` run where alternatives are open. `ship` writes only `Learnings` traps and never a decision record, as `handoff` does.
- **A host without a CLI.** The run ends on the title, the body, and the commands still to run.

1. `plugin/skills/ship/SKILL.md` and `agents/openai.yaml`, authored per `docs/SKILL-AUTHORING-GUIDELINES.md` and reviewed with the `skill-review` skill.
2. `plan-schema.md` § Shipping keeps the readiness condition; the steps and "no skill does" move to the skill. `exec-plan`'s `plan-run.md` line on leaving the bundle in place names `ship`.
3. `review` (`full-review.md`), `implement-fix`, and `now-what` close a ready plan on `Next (fresh session):` invoking `ship`, and `now-what` routes a request to ship or open the PR to it.
4. Installer arrays for any shared reference `ship` loads, and the Architecture document's skill list and artifact-lifecycle paragraph.
5. Docs: README (count, and the figure via `scripts/skills-overview.py`), `plugin/README.md` (a `ship` section and the three closing lines), Cookbook (close-out, the Ship row, PR timing, the worked example), the migration guide's `quick-implement` rows, the rc.4 CHANGELOG, and the Ubiquitous Language if "ship" settles as a term.
6. `tests/surface-budget.json` raised in the same commit; `UNATTENDED` gains `ship` if it takes `--auto`.

## Project Compliance

- **Product Decision Rule.** It names the failure it prevents, observations deleted unread (studio `8d16a71`, one case), and the outcome it enables, one owner for the close-out.
- **Lean, Flexible, Intent-driven, Robust.** One source for the close-out; any branch, lenient input, no input checks; hard rules only where a contract needs one.
- **Non-goals.** It enforces "no specs kept past merge", and it opens a PR through the host without adding tracker state or a service.
- **Still Current notes.** "A decision never stops a run", "`--auto` is the only unattended trigger", "A question goes where the run stops for it", and "A fresh-session hand-off says so in the line it prints" all hold.
- **ADR-003.** `ship` deletes `plan.json` only once no story run is writing it.
- **ADR-018.** The description stays under the cap, and the surface raise is the reviewed act in `tests/surface-budget.json`.

## Reopens

- If several shipped plans show the knowledge step landing nothing worth keeping, which would make it ceremony.
- If every supported host ships its own commit-and-PR command that makes that half redundant.

## References

- This session's competitor survey and interview with the maintainer, 2026-10-03.
- andthen-studio commit `8d16a71`.
- Related: ADR-003, ADR-018, ADR-024, ADR-025.
