# Between Stories

## Discovery triage

Triage the finished story's `## Discovered Requirements` and `## Implementation Observations`, including Drift Notes, for each affected unstarted story.

- **Constraint** – append it under that story's `## Discovered Requirements` per `fis-mutability.md`.
  A contradiction with a scenario or Expected Outcome calls for FIS revision by the `andthen:plan` skill per `plan-schema.md` § Story revision.
- **Scope change** – propose the `andthen:clarify` skill's PRD amendment, never a FIS edit.
  Examples include a PRD rule or `sharedDecisions` entry that no longer holds and a missing or surplus story.

Before the next story, for contradictions or scope changes:

- **Attended** – ask whether to revise or amend first, recommending yes.
  The answer determines Follow-up or whether scheduling continues.
- **Unattended** – continue on the current plan and report the proposal in Step 4.

When continuing past a contradiction, write the reading to execute in the appended bullet's Interpretation.
It overrides the conflicting FIS text, so revision is not a prerequisite.

Commit FIS appends with the direct story or, in a plan run, as one `chore` commit without story trailers before the next dispatch.
Each executor reads only its own FIS and treats uncommitted edits to it as foreign.
Report each FIS changed.
