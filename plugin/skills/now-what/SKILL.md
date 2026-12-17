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
  Advice gives one recommendation without running it.
  Neither authorizes setup, project edits or external writes.

## Workflow

### 1. Find the work

Match the requested outcome or reply against the Project Document Index and existing work, including older plans.
Without an Index, check conventional locations and search for plans.
Check every current plan's summary and story scopes, opening requirements and FIS files where overlap is unclear.
For a match, follow its PRD and source references even outside the plan folder.
Sharing a module alone leaves the request independent, even when a plan is ready or blocked.

Ask which target when several fit.
If an interrupted story or plan run lacks its plan bundle or working copy, block the affected step here and name the missing files and who holds them.

Count as active:

- `intent.md`, `prd.md`, `plan.json`, FIS files (`s[0-9][0-9]-*.md`)
- review reports with unaddressed findings (`*-review-*.md`; a clean or remediated report alone, or one whose `**Target**` names a `plan.json` that no longer exists, is retained evidence, not active state)
- the most recent architecture or domain report (`*-architecture-*.md`, `*-domain-*.md`)
- ui-ux-design output (wireframes, Mockups, design system) that differs from the default branch's, until it is implemented and any wireframes or Mockups among it are visually validated on this branch, because merged or finished output is a standing document

Exclude `superseded/`, bundles marked `shipped` and standalone PRDs stamped `Shipped` from continuation.
Their applicable requirements still govern.
Check for later agreements even beside a retained plan.
For delivery, distinguish local edits, commit, preparation, local PR draft, push, hosted PR (including draft), merge and deployment.
Report the last confirmed stage and next action.
Check host evidence before suggesting a retry.
Name actual branches, reviewed, prepared and current revisions, changes since review, missing evidence, where to find it and who owes which check.
Name actual approvals by action and revision.
A role alone grants none.

Take the first match.

- For an explicit requirements interview, use the `andthen:clarify` skill with the request and its matching source even when requirements look complete.
- For a changed promise, including a later agreement awaiting implementation, use Step 3 on its PRD or issue even after cleanup.
- For a failure against settled behavior outside active work, use Step 2 with the reproduction, affected groups and what must stay unchanged.
- For continuation, overlap or no named task with active work, use Step 3 on the matching work only.
- For independent work use Step 2.
- With nothing to resume and no request, offer the first local `Roadmap` entry or ask what the user wants to do.

### 2. Start new work

Use the skills' descriptions, resolving overlap by what remains uncertain.
For advice on open requirements, include the first question in the recommendation.
Ask openly what the person needs to accomplish only when the need is unknown.
For a known goal, lead with a concrete proposed behavior and its consequence, even if implementation details remain open.

- An unexplained failure goes to the `andthen:triage` skill.
- A small change settled by the request and existing decisions goes to the `andthen:implement-fix` skill, even with precise acceptance criteria.
  A binding conflict blocks the change pending a decision.
- Open requirements, a whole product or several independently useful features go to the `andthen:clarify` skill.
  For broad work, identify the affected systems and pass the source with a recommendation for the first useful feature and why.
- A single larger feature with sufficient requirements goes to the `andthen:plan` skill, even across several stories.
- For a request specifically about business boundaries without a `Domain Map` (formerly `Context Map`), offer the `andthen:domain` skill first outside libraries and CRUD tools.
  On decline continue with the request.
- Compare technical options through the `andthen:decide` skill or, when only measurement can settle them, the `andthen:spike` skill.

### 3. Continue or reconcile

For a matching plan apply [`plan-schema.md`](../../references/plan-schema.md) § Story prerequisites and the Shipping rule.
Use the latest adjacent report whose `**Target**:` is `plan <plan.json>`, checking its Revision against current work.
On resuming a delegated whole build, credit only complete scope and passing integrated checks for this plan and the current revision, uncommitted changes included.
With that proof, stop at the build result unless review was ordered.
Credit an ordered review only when the independent report covers the requested scope on that verified revision.
If ordered repairs remain, continue from that report through the finding routes below.
At either completed endpoint wait for a new order.

Take the first applicable row per affected outcome.
An unanswered requirement blocks only work depending on it.

- **`intent.md` alone** – the `andthen:clarify` skill on that source.
- **Open PRD question affecting this outcome for a person or team named by `For:`** – recommend the `andthen:clarify` skill on that PRD with any supplied answers or pointer.
  Name who still owes what, without offering planning.
  Without answers or a pointer give the blocker instead.
  A recommendation is no answer and `For: technical decision` names no person.
- **Changed promise missing approval or scope in its source** – use the `andthen:clarify` skill for a PRD, otherwise block on the issue owner.
- **Approved change affects started work or the story list in an active, started plan** – block replacement until the person running the plan has preserved the plan and FIS files under `superseded/`.
- **Approved change affects an active plan’s pending work or story list** – read `plan-schema.md` § Story revision and the affected FIS files.
  For a revision, prepare that section’s complete request.
  Before planning, take the first applicable comparison or design-first route below on the PRD, carrying the revision request as follow-up context.
  For design, request the design-system mode first where the project has none.
  Otherwise offer the revision, or continue below if none is needed.
- **Requirements without an active plan** – first match:
  - A superseded plan awaiting replacement → read and follow `plan-schema.md` § Story revision with the preserved plan and change.
  - An explicit request here or in the PRD to compare open technical options or a reversal of an accepted technical decision → the `andthen:decide` skill with the full request, delegation and cited fork.
  - Its `Decisions Log` puts design before planning and no wireframes or Mockups cover it yet → the `andthen:ui-ux-design` skill.
  - An approved amendment → the `andthen:plan` skill on its source for just the change with regression tests.
  - Otherwise use Step 2 with the source.
- **Delegated whole build missing that proof** – use the `andthen:exec-plan` skill on the plan for all eligible work through integrated verification, carrying the requested stop.
- **Unfinished plan** – offer the `andthen:exec-plan` skill on the requested FIS or first eligible one in source order.
  Name unmet dependencies.
- **Requested plan review still missing** – the `andthen:review` skill in a fresh independent session on this plan and revision, adding `--fix` only for requested repairs.
- **All stories `done` or `skipped`, with a plan review** – take the first blocker route matching the current disposition, or continue below:
  - **Open CRITICAL or HIGH finding is a PRD-side outcome gap or unsettled reconciliation** – the `andthen:clarify` skill on the PRD with the gap, or the `andthen:decide` skill on the report with the design decision needed.
  - **Open CRITICAL or HIGH finding has an authorized repair in `implement-fix` scope still to attempt** – the `andthen:implement-fix` skill on the report with the finding and any decision authorizing its repair.
  - **CRITICAL or HIGH finding is still open as a Note, `DEFERRED` or `UNRESOLVED`** – `Next: blocked –` with each finding and what clears it.
    A `PARTIALLY RESOLVED` finding is an attempted Fix even if it originally routed Note.
  - **Load-bearing check still failing** – the `andthen:triage` skill with the failure and report.
    Credit newer verification for the current tree when the review predates a repair.

- **Active review with findings and no `## Remediation Status`** – offer the `andthen:implement-fix` skill on the report, keeping any repair limits.
- **Finished plan without review, partial Fix or missing independent coverage of a CRITICAL or HIGH repair** – offer the `andthen:review` skill with `--fix` on `<plan.json>`.
  For follow-up keep the target and lenses and name the report and outstanding coverage.
  For limited repairs without another authorized round, omit `--fix` and specify a report-only stop.
- **All stories `done` or `skipped`** – the `andthen:ship` skill on `<plan.json>` if § Shipping holds, else `Next: blocked –` with the unmet condition.
- **A domain report whose `contexts` run first registered the `Domain Map`'s Bounded Contexts, and the `Roadmap` document holds a line** – the `andthen:clarify` skill in `--mode feature` on its first line.
- **Architecture or domain report present (any mode), its recommended next step not yet taken** – that step, else the `andthen:decide` skill on the report.
- **UI/UX wireframes, Mockups, or design-system output not yet implemented, no plan** – the `andthen:plan` skill on the requirements they were drawn from.
- **UI/UX wireframes or Mockups implemented, no visual validation on this branch** (no captures newer than the implementation, where the `Visual Validation` document puts them, else in `.agent_temp/validation/`) – the `andthen:visual-validation` skill.
- **User says "stuck" with work in progress** – ask: "What did you last do, and what's not behaving as expected?"

### 4. Check setup

A blocker ends routing for that work before setup.

When the project lacks an Index or the work needs a setup gap filled, offer the `andthen:init` skill for just those gaps with the selected action.
For active work, fill only a gap that blocks the selected step.
Mapping an existing codebase without a filled Architecture document is optional through the `andthen:describe` skill.

## Output

Name the action and print one complete invocation in host syntax for manual starts.
Preserve requested flags without adding unattended mode.
For plan work use § Story prerequisites.
Otherwise include the goal, source, constraints, answers, stopping point and approvals inside the invocation, separate from the target.
Supply the absolute working copy and branch with instructions to verify both and the target before writing and stop on mismatch.

When publication must wait, omit shipping entirely, even for a prepared PR.
For shipping offers prefix the invocation with `Next (fresh session):` and distinguish source branch from PR base.
Stop there.
Replace a blocked command with `Next: blocked –` naming missing input, owner, evidence and what waits.
That reply prints no command for the blocked work, even an example for later, because a pasted command starts a fresh session without the warning.
Continue routing independent authorized work.

## Follow-up

For advice or a declined start, stop without writes.
For setup, request approval for the gaps and name what will resume.
Delegated plan steps follow § Story prerequisites.
For other proposed starts within the requested stopping point, ask `Run it? (Y/n)`.
For ordinary starts the user accepts or orders, launch only the authorized action as a standalone run with its usual approvals and commit rules.
