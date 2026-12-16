---
description: Choose where to start from a request or resume work in progress. Trigger on 'where do I start', 'what next', 'continue where we left off', or a change whose scope is unclear.
argument-hint: "[brief description of what you want to do]"
---

# Now What

Find the next action for the user's goal.

## Input

`$ARGUMENTS` is the request, including any earlier request it refers to.

## Rules

- Use the user's words and ask only what the project and prior answers leave open.
- For discussion, answer in conversation and stop.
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

Count as active:

- `intent.md`, `prd.md`, `plan.json`, FIS files (`s[0-9][0-9]-*.md`)
- review reports with unaddressed findings (`*-review-*.md`; a clean or remediated report alone, or one whose `**Target**` names a `plan.json` that no longer exists, is retained evidence, not active state)
- the most recent architecture or domain report (`*-architecture-*.md`, `*-domain-*.md`)
- ui-ux-design output (wireframes, Mockups, design system) that differs from the default branch's, until it is implemented and any wireframes or Mockups among it are visually validated on this branch, because merged or finished output is a standing document

Exclude `superseded/`, bundles marked `shipped` and standalone PRDs stamped `Shipped` from continuation.
Their applicable requirements still govern.
Check for later agreements even beside a retained plan.
Distinguish approval, merge and customer deployment by their own evidence.
Name missing evidence and where or from whom to get it.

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

Use the first applicable row for the affected outcome.
The plan review is the latest report beside `plan.json` whose `**Target**:` is `plan <plan.json>`.
For a matching plan read [`plan-schema.md`](../../references/plan-schema.md) § Story prerequisites while stories remain, else § Shipping.

- **`intent.md` alone** – the `andthen:clarify` skill on that source.
- **A PRD Open Question still awaits a person or team named by `For:`** – for an unplanned PRD or a requirement the affected or next story needs, recommend the `andthen:clarify` skill on the PRD path **and** any answers or pointer supplied, even for a partial reply.
  With a partial reply, name who still owes what after that amendment and leave planning out of the handoff.
  Without answers or a pointer, end on `Next: blocked –` with each question and who must answer it before resuming with the `andthen:clarify` skill.
  A recommendation is no answer, and a label like `For: technical decision` names no person.
- **Changed promise missing approval or scope in its source** – use the `andthen:clarify` skill for a PRD, otherwise block on the issue owner.
- **Approved change affects started work or the story list in an active, started plan** – block replacement until the plan owner preserves the plan and FIS files under `superseded/`.
- **Approved change missing from an active plan’s pending work** – recommend the `andthen:plan` skill on the first affected story with the change and regression scope.
- **Requirements without an active plan** – first match:
  - A superseded plan awaiting replacement → the `andthen:plan` skill on its source, naming the vacated directory, change, completed work to exclude and highest prior ID.
  - An explicit request here or in the PRD to compare open technical options or a reversal of an accepted technical decision → the `andthen:decide` skill with the full request, delegation and cited fork.
  - Its `Decisions Log` puts design before planning and no wireframes or Mockups cover it yet → the `andthen:ui-ux-design` skill.
  - An approved amendment → the `andthen:plan` skill on its source for just the change with regression tests.
  - Otherwise use Step 2 with the source.
- **`plan.json` with a story neither `done` nor `skipped`** – check prerequisites for the affected story, or for general continuation the first dependency-ready story in source order.
  Offer the `andthen:exec-plan` skill on its FIS only when ready.
  Name unmet dependencies or sign-offs as blockers.
- **All stories `done` or `skipped`, with a plan review** – take the first blocker route matching the current disposition, or continue below:
  - **Open CRITICAL or HIGH finding is a PRD-side outcome gap or unsettled reconciliation** – the `andthen:clarify` skill on the PRD with the gap, or the `andthen:decide` skill on the report with the design decision needed.
  - **Open CRITICAL or HIGH finding has an authorized repair in `implement-fix` scope still to attempt** – the `andthen:implement-fix` skill on the report with the finding and any decision authorizing its repair.
  - **CRITICAL or HIGH finding is still open as a Note, `DEFERRED` or `UNRESOLVED`** – `Next: blocked –` with each finding and what clears it.
    A `PARTIALLY RESOLVED` finding is an attempted Fix even if it originally routed Note.
  - **Load-bearing check still failing** – the `andthen:triage` skill with the failure and report.
    Credit newer verification for the current tree when the review predates a repair.

- **Review report present (any lens) with findings and no `## Remediation Status`, not retained evidence** – the `andthen:implement-fix` skill.
- **All stories `done` or `skipped`, no plan review** – the `andthen:review` skill on `<plan.json>` with `--fix`.
- **All stories `done` or `skipped`, partial Fix or CRITICAL or HIGH repair since the plan review's Revision with independent regression coverage still due** – the `andthen:review` skill with `--fix` on the same target and lenses, naming the report and what still needs review.
- **All stories `done` or `skipped`** – the `andthen:ship` skill on `<plan.json>` if § Shipping holds, else `Next: blocked –` with the unmet condition.
- **A domain report whose `contexts` run first registered the `Domain Map`'s Bounded Contexts, and the `Roadmap` document holds a line** – the `andthen:clarify` skill in `--mode feature` on its first line.
- **Architecture or domain report present (any mode), its recommended next step not yet taken** – that step, else the `andthen:decide` skill on the report.
- **UI/UX wireframes, Mockups, or design-system output not yet implemented, no plan** – the `andthen:plan` skill on the requirements they were drawn from.
- **UI/UX wireframes or Mockups implemented, no visual validation on this branch** (no captures newer than the implementation, where the `Visual Validation` document puts them, else in `.agent_temp/validation/`) – the `andthen:visual-validation` skill.
- **User says "stuck" with work in progress** – ask: "What did you last do, and what's not behaving as expected?"

### 4. Check setup

A blocker ends routing before setup.

When the project lacks an Index or the work needs a setup gap filled, offer the `andthen:init` skill for just those gaps with the selected action.
For active work, fill only a gap that blocks the selected step.
Mapping an existing codebase without a filled Architecture document is optional through the `andthen:describe` skill.

## Output

Name the next action and print one complete invocation in the host's syntax, preserving requested flags without adding unattended mode.
Inside the command, keep the primary request, path or URL distinct from accompanying context:

- the goal, source, constraints, answers and authorized stopping point
- the intended absolute working copy and branch under project rules, with instructions to verify both and the target before writing and stop on mismatch
- who approved which check for which story, or an accessible evidence source.

For shipping, prefix the complete `andthen:ship` skill invocation on `<plan.json>` with `Next (fresh session):` and label the working branch as the source, separate from the PR base.
Stop there.
For a blocker print only `Next: blocked –` with what is missing and who or what clears it, without commands, and stop.

## Follow-up

For advice or a declined start, stop without writes.
For setup, request approval for the gaps and name what will resume.
For other proposed starts, ask `Run it? (Y/n)`.
On acceptance or an explicit order, start the authorized action as a standalone run with its normal approvals and commit.
