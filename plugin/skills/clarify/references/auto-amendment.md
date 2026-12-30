# Auto Amendment

Under `--auto` the `andthen:clarify` skill follows its usual steps with these overrides.

**Input** – amend only named gaps or decisions in an existing feature PRD.
Return `BLOCKED:` for discovery, `--brief`, a target without an existing PRD or named amendment, or a failed tracker fetch.

**Rules** – the body's interview rule does not apply.

**Step 1** – take `prd.md`, its directory or a tracker item URL directly.
Skip mode resolution and amendment routing.
For review gaps, take the original report path and finding IDs.
Where the request or project names a person or team to decide a gap (e.g. via `For:`), use their answer or return `BLOCKED:` naming what they owe, unless the request explicitly delegates it to you.
`--auto` delegates each remaining gap to you.
Take the recommendation you would offer the user and justify it against the stated outcome and constraints, even if several choices fit.

**Step 2 does not run**.

**Step 3** – state the requirement where it applies.
For delegated choices, cite the `--auto` request and named gap as authority there.
Record `ASSUMPTION:` with the rationale and what would change it.
Distinguish that condition from facts the choice requires, which need evidence.

**Step 5** – in place of asking, disposition Notes that bear on the amendment and cite evidence that already settles them.

- `requirements` or `no` – apply Step 1's amendment rule.
- `architecture` – invoke the `andthen:decide` skill with the technical choice and evidence. Apply and cite the binding decision, or use the returned prerequisite to finish the investigation.
- `empirical` – run a bounded check or invoke the `andthen:spike` skill with the named question and deciding observation, then cite the result where it affects the PRD.

Validate the merged PRD again after integrating Notes.
Return `BLOCKED:` if a failed or unavailable check or decision leaves a named gap unsettled, with the evidence and what would clear it.

**Steps 6–7 do not run.**

**Follow-up** – for a review-backed amendment only, return the original report path, finding IDs and any change to story intent with the first match:

- Outstanding answers or a revision – return the body's handoff or blocker.
- Changed story intent without a matching plan – the `andthen:plan` skill on the amended PRD's directory.
- Otherwise, when the review skill invoked this run, return to it, reporting any unmet story prerequisites when the FIS already states the answer.
  When the run is standalone, the next action is the `andthen:implement-fix` skill on the original report with the decisions.
