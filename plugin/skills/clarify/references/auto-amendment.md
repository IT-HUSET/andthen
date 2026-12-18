# Auto Amendment

Deltas to the `andthen:clarify` skill's steps under `--auto`; everything the body states and this file does not override still holds.

**Input** – the run only amends an existing feature-scope PRD for the gaps or decisions the call names.
Return `BLOCKED:` for discovery, `--brief`, a target without an existing PRD or named amendment, or a failed tracker fetch.

**Rules** – the body's interview rule does not apply.

**Step 1** – the target is a named `prd.md`, its directory, or a tracker item URL, in place of the body's amendment routes. Scope is feature; the body's mode resolution does not run.
For a review-backed amendment, take the original report path and finding IDs with the gaps.
Once `OUTPUT_DIR` resolves, cite what the baseline, code, and standing decisions already settle.
For a named gap reserved for someone else, use their answer or return `BLOCKED:` naming what they still owe, unless the request explicitly delegates that decision to you.
For each remaining gap, take the supported recommendation within the existing feature's outcome and constraints.
State the resulting requirement where it applies and record `ASSUMPTION: <choice> – <what would change it>` with its rationale in the affected PRD decision or requirement.

**Step 2 does not run** – Step 1 settles each named gap from evidence.

**Step 5** – in place of asking, disposition Notes that bear on the amendment and cite evidence that already settles them.

- `requirements` or `no` – apply Step 1's amendment rule.
- `architecture` – invoke the `andthen:decide` skill with the technical choice and evidence. Apply and cite the binding decision, or use the returned prerequisite to finish the investigation.
- `empirical` – run a bounded check or invoke the `andthen:spike` skill with the named question and deciding observation, then cite the result where it affects the PRD.

Validate the merged PRD again after integrating Notes.
Return `BLOCKED:` if a failed or unavailable check or decision leaves a named gap unsettled, with the evidence and what would clear it.

**Steps 6–7 do not run** – use Steps 3–5 to save and review the local PRD, then go to Follow-up.

**Follow-up** – reconcile the plan as in the body.
No `Or:` line prints.
For a review-backed amendment only, return the original report path, finding IDs and any change to story intent with the first match:

- Outstanding answers or a revision – return the body's handoff or blocker.
- Changed story intent without a matching plan – the `andthen:plan` skill on the amended PRD's directory.
- Otherwise, when the review skill invoked this run, return to it, reporting any unmet story prerequisites when the FIS already states the answer.
  When the run is standalone, the next action is the `andthen:implement-fix` skill on the original report with the decisions.
