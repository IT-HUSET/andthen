---
description: Choose where to start from a request or resume work in progress. Trigger on 'where do I start', 'what next', "I'm stuck", 'continue where we left off', or a change whose scope is unclear.
argument-hint: "[brief description of what you want to do]"
---

# Now What

Find the next action for the user's goal.

## Input

`$ARGUMENTS` is the request, including any earlier request it refers to.

## Rules

- Use the user's words and ask only what the project and prior answers leave open.
  A first-time user does not know "FIS" or "PRD", so introduce the term at handoff.
- Before committing to a route, ask two questions at most and offer no menu of routes: one to hear the idea, one to disambiguate.
  Then commit to the likeliest route, because the downstream skill redirects if it is wrong.
- For discussion, answer in conversation and stop.
  Answer what a skill does from its `description`, or its SKILL.md for flag or mode depth, never from memory, because the installed version may differ.
  When the user asks for advice, give one recommendation and do not run it.
  A discussion or advice request authorizes no setup, project edit or external write.

## Workflow

### 1. Find the work

Match the outcome the user asks for, or their answer to an earlier question, against the Project Document Index and existing work, including older plans.
Without an Index, check conventional locations and search for plans.
Check every current plan's summary and story scopes.
Where overlap is still unclear, read that plan's requirements and FIS files.
For a match, follow its PRD and source references even outside the plan folder.
Treat a request that only touches a module an existing plan also touches as independent work, even when that plan is ready or blocked.

Ask which target when several fit.

Count as active:

- `intent.md`, `prd.md`, `plan.json`, FIS files (`s[0-9][0-9]-*.md`)
- review reports with unaddressed findings (`*-review-*.md`; a clean or remediated report alone, or one whose `**Target**` names a `plan.json` that no longer exists, is retained evidence, not active state)
- the most recent architecture or domain report (`*-architecture-*.md`, `*-domain-*.md`)
- ui-ux-design output (wireframes, Mockups, design system) that differs from the default branch's, until it is implemented and any wireframes or Mockups among it are visually validated on this branch, because merged or finished output is a standing document

Exclude bundles marked `shipped` and standalone PRDs stamped `Shipped` from continuation.
The requirements of an excluded bundle still bind new work where they apply.
Look for requirement changes agreed after a plan shipped, even when that shipped plan is still on disk.

For delivery, report the last confirmed stage and next action.
Before suggesting a retry of a delivery step, check what the Git host shows for it.

Take the first match.

- For a change to an agreed requirement, including one agreed later and not yet built, use Step 3 on its PRD or issue, even when `ship` has deleted the plan.
- For continuation, overlap or no named task with active work, use Step 3 on the matching work only.
- For independent work use Step 2.
- With nothing to resume and no request, offer the first local `Roadmap` entry or ask what the user wants to do.

### 2. Start new work

Match the request against the skills' frontmatter `description` fields.
Where two fit, choose the one whose job is what the request still leaves uncertain.

- An unexplained failure goes to the `andthen:triage` skill.
- A small change settled by the request and existing decisions goes to the `andthen:implement-fix` skill, even with precise acceptance criteria.
- Open requirements, a whole product or several independently useful features go to the `andthen:clarify` skill.
  For broad work, pass the source with a recommendation for the first useful feature and why.
- A single larger feature with sufficient requirements goes to the `andthen:plan` skill, even across several stories.
- For a request specifically about business boundaries without a `Domain Map` (formerly `Context Map`), offer the `andthen:domain` skill first outside libraries and CRUD tools.
  On decline continue with the request.
- Compare technical options through the `andthen:decide` skill or, when only measurement can settle them, the `andthen:spike` skill.

### 3. Continue or reconcile

When continuing work, do not onboard: no recap.

For a matching plan apply [`plan-schema.md`](../../references/plan-schema.md) § Story prerequisites and the Shipping rule.
*The plan review* is the latest review report beside `plan.json` whose `**Target**:` is `plan <plan.json>`.
Check its Revision against the current work.

When resuming a whole-plan build the user ordered, count it done only when every story in scope is complete and the integrated checks pass for this plan on the current revision, uncommitted changes included.
With that proof, stop at the build result unless the user ordered a review.
Count an ordered review done only when an independent review's report covers the requested scope on that verified revision.
If ordered repairs remain, continue from that report through the finding routes below.
When nothing the user ordered remains, wait for a new order.

Take the first applicable row per affected outcome.
An unanswered requirement blocks only work depending on it.

- **`intent.md` alone** – the `andthen:clarify` skill on that source.
- **Open PRD question affecting this outcome for a person or team named by `For:`** – recommend the `andthen:clarify` skill on that PRD with any supplied answers or pointer.
  Name who still owes what, without offering planning.
  Without answers or a pointer, print `Next: blocked –` with each question and who must answer it.
  A recommendation is no answer and `For: technical decision` names no person.
- **Changed requirement whose source lacks its approval or scope** – use the `andthen:clarify` skill for a PRD, otherwise block on the issue owner.
- **Approved change affects an active plan's work or story list** – read `plan-schema.md` § Story revision and the affected FIS files.
  For a revision, prepare that section's complete request.
  Before planning, take the first applicable comparison or design-first route below on the PRD, carrying the revision request as follow-up context.
  Otherwise offer the revision, or continue below if none is needed.
- **Requirements without an active plan** – first match:
  - An explicit request here or in the PRD to compare open technical options or a reversal of an accepted technical decision → the `andthen:decide` skill with the full request, delegation and cited fork.
  - Its `Decisions Log` puts design before planning and no wireframes or Mockups cover it yet → the `andthen:ui-ux-design` skill.
  - Otherwise use Step 2 with the source.
- **A whole-plan build the user ordered, still without the proof above** – use the `andthen:exec-plan` skill on the plan directory, which builds the remaining stories through integrated verification, carrying the requested stopping point.
- **Unfinished plan** – offer the `andthen:exec-plan` skill on the requested FIS or the first dependency-ready one in source order.
  When the requested FIS, or every story, waits on an unfinished dependency, name the unmet dependencies.
- **Requested plan review still missing** – the `andthen:review` skill in a fresh independent session on this plan and revision, adding `--fix` only for requested repairs.
- **All stories `done` or `skipped`, with a plan review** – take the first blocker route matching the current disposition, or continue below:
  - **Open CRITICAL or HIGH finding is a PRD-side outcome gap or unsettled reconciliation** – the `andthen:clarify` skill on the PRD with the gap, or the `andthen:decide` skill on the report with the design decision needed.
  - **Open CRITICAL or HIGH finding has an authorized repair in `implement-fix` scope still to attempt** – the `andthen:implement-fix` skill on the report with the finding and any decision authorizing its repair.
  - **CRITICAL or HIGH finding is still open as a Note, `DEFERRED` or `UNRESOLVED`** – `Next: blocked –` with each finding and what clears it.
    A `PARTIALLY RESOLVED` finding is an attempted Fix even if it originally routed Note.
  - **Load-bearing check still failing** – the `andthen:triage` skill with the failure and report.
    Credit newer verification for the current tree when the review predates a repair.

- **Active review with findings and no `## Remediation Status`** – offer the `andthen:implement-fix` skill on the report.
- **All stories `done` or `skipped`, and either no plan review, a partial Fix, or a CRITICAL or HIGH repair since the plan review's Revision that no independent review covers yet** – offer the `andthen:review` skill with `--fix` on `<plan.json>`.
  For a follow-up review, keep the target and lenses, and name the report and what still needs review.
  When the user's fix order named only some findings and authorized no further repair round, omit `--fix` and state in the invocation that the review stops at its report.
- **All stories `done` or `skipped`** – the `andthen:ship` skill on `<plan.json>` if § Shipping holds, else `Next: blocked –` with the unmet condition.
- **A domain report whose `contexts` run first registered the `Domain Map`'s Bounded Contexts, and the `Roadmap` document holds a line** – the `andthen:clarify` skill in `--mode feature` on its first line.
- **Architecture or domain report present (any mode), its recommended next step not yet taken** – that step, else the `andthen:decide` skill on the report.
- **UI/UX wireframes, Mockups, or design-system output not yet implemented, no plan** – the `andthen:plan` skill on the requirements they were drawn from.
- **UI/UX wireframes or Mockups implemented, no visual validation on this branch** (no captures newer than the implementation, where the `Visual Validation` document puts them, else in `.agent_temp/validation/`) – the `andthen:visual-validation` skill.
- **User says "stuck" with work in progress** – ask: "What did you last do, and what's not behaving as expected?"

### 4. Check setup

A blocker ends routing for that work before setup.

Judge setup by the root instruction file the host loaded into your context, never by reading it from disk.
Offer the `andthen:init` skill for just the missing parts, passing the action you selected so that skill can resume it, when:

- no root instruction file reached you;
- the one that did has no Project Document Index;
- the work needs a setup gap filled.

For active work, fill only a gap that blocks the selected step.
Mapping an existing codebase without a filled Architecture document is optional through the `andthen:describe` skill.

## Output

Name the next action and print one complete invocation in host syntax for manual starts.
Preserve requested flags without adding unattended mode.
Include the absolute path of the working copy and the branch in every invocation.
Tell the started session to check both and the target before it writes, and to stop on a mismatch.
For plan work, build the rest of the invocation as `plan-schema.md` § Story prerequisites says.
Otherwise include the goal, source, constraints, answers, stopping point and approvals inside the invocation, separate from the target.

When publication must wait, omit shipping entirely, even for a prepared PR.
For shipping offers prefix the invocation with `Next (fresh session):` and distinguish source branch from PR base.
After a `Next (fresh session):` shipping line, end the run.
When the selected work is blocked, print `Next: blocked –` in place of its command, naming the missing input, its owner, the evidence and what waits.
That reply prints no command for the blocked work, not even an example for later, because a pasted command starts a fresh session without the warning.
After it, continue routing other work the user authorized that does not depend on the blocker.

## Follow-up

For advice or a declined start, stop without writes.
For setup, request approval for the gaps and name what will resume.
Start a plan step the user ordered to run without another yes as `plan-schema.md` § Story prerequisites says.
For other proposed starts within the requested stopping point, ask `Run it? (Y/n)`.
For ordinary starts the user accepts or orders, launch only the authorized action as a standalone run with its usual approvals and commit rules.
