# Between Stories

## Discovery triage

Carry each discovery in the finished story's `## Discovered Requirements` and `## Implementation Observations`, Drift Notes included, to each unstarted story it affects, whose executor reads only its own FIS.

- A constraint is appended under that story's `## Discovered Requirements` per `fis-mutability.md`. One that contradicts a scenario or Expected Outcome there also needs a revision folding it in.
- A scope change, such as a PRD rule or `sharedDecisions` entry that no longer holds, or a story the plan lacks or no longer needs, never goes into a FIS: recommend the `andthen:clarify` skill's amendment.

For a contradiction or scope change, ask before the next story builds on the old spec whether to make the revision or amendment first, recommending it; the answer sets Follow-up's line or whether a plan run continues, and a decline to revise a contradiction goes into the appended bullet's Interpretation.
Unattended, write the resolution there, name the revision's route or the amendment in the report, and continue on the current plan per Follow-up.

Commit these writes before the next story starts, because its run treats an uncommitted edit to its own FIS as foreign. A direct story run commits them with its story, a plan run as one `chore` commit with no story trailers before the next dispatch. Report each FIS changed.
