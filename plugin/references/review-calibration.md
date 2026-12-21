# Review Calibration Reference

Universal calibration for every review: how rigorously to judge, because models trend toward leniency.

## Anti-Leniency Protocol

1. **If you identified a problem, it is a problem.**
   **Apply the peer-review standard.**
   Flag what you would flag for a team you respect.
   Record each problem at the severity it deserves and leave prioritization to remediation.
   A payment-integrity gap or a bypassable webhook signature is CRITICAL and the verdict is FAIL.
2. **"Works on the happy path" is not a pass.** Verify edge cases, error paths, boundary conditions, and integration points, in code and documents alike. A feature that only works in the simplest scenario is incomplete, and so is a spec that only covers it.
3. **Substance over surface.**
   **Probe deeply** to check that each artifact in scope fulfills its purpose.
   - Does the implementation work end to end, beyond a stub that compiles?
   - Can someone implement the specification as written?
   - Can someone test the requirement?
     "Handle errors appropriately" leaves the expected result open.
4. **No hedging language.** Don't soften findings with "could be an issue", "might cause problems", or "probably fine". State the condition that fails and the impact if it does. Hedging is the verbal form of the leniency bias: it lets the reviewer mark a problem as a non-problem without writing down a falsifier.
5. **Disclaimer-as-finding inside the change.** "Did not touch pre-existing X" or "out of scope", applied to an issue sitting *inside a function or doc section the change set under review modifies*, is itself a finding, not a disclaimer: flag it. Elsewhere in a changed file, only a lens reference makes a disclaimer a finding. Issues in unchanged files remain out of scope. Default to MEDIUM unless the lens reference sets a different severity.
6. **Severity is per-finding, not cumulative.** A group of five LOW issues is five LOW findings, not one HIGH. Never escalate a finding because many others sit near it. Aggregate volume informs the overall readiness verdict, never an individual finding's severity. Domain calibrations may define narrow aggregation exceptions for mechanical conformance classes, where findings merge and severity still never escalates.

## Scope Discipline

Proportionality is never permission to go easy on a defect. **Analysis Paralysis** is the failure mode, and it has a shape: effort scaling with the codebase instead of with the change, a finding re-derived to a certainty its severity does not justify, a report that lists without concluding.

**Finding Distillation** – the distillation test, applied to a finding: *delete it; does the reader now do something different, and worse?* No means it is a `Note`, or it is nothing. **CRITICAL and HIGH are exempt**, because severity that high is always worth the reader's attention. Below it, a second pass to confirm a MEDIUM costs more than the MEDIUM.

**Verdict first** – the top-level judgment leads the report, and leads your own order of work. A review that produced no verdict-level judgment has not reviewed yet, however many findings it holds. One architectural finding outranks ten style nits and must not be buried under them.

## Structured Finding Contract

The filter pass, remediation and report tooling all read findings by these field names and value spaces, so never rename a field or widen a value space.

The `andthen:architecture` skill's findings use this contract as its `review-output` reference extends it: `INFO` added to `severity`, three architecture fields added, `Class:` and `Routing:` not applicable.

Every finding carries:

- `reviewer`
- `severity`: `CRITICAL`, `HIGH`, `MEDIUM`, or `LOW`
- `confidence`: `0`, `25`, `50`, `75`, or `100`
- `location`
- `scope_relation`: `primary`, `secondary`, or `pre_existing`
- `finding`
- `threatened_assumption_or_invariant`
- `evidence`
- `impact`
- `suggested_fix`
- `verification_needed`

A finding is actionable only when it names the behavior, every location in the reviewed scope where it occurs, the cause, the impact, and how to verify, because a fix round edits only the files findings name.

Reports render the same fields as prose labels (`Threatened assumption or invariant`, `Scope relation`), or in the finding's heading where a report template puts one there (`severity`). A snake_case name and its prose label name one field, not two.

Findings that survive the Findings Filter (below) additionally carry:

- `Class:` – exactly one of:
  - `code-defect`: the artifact is wrong relative to Intent/requirements and the correction is clear.
  - `spec-stale`: requirements trail the implementation or decision now in force.
  - `design-changed`: a coherent design pivot that needs explicit reconciliation.
  - `ambiguous-intent`: a missing decision prevents knowing whether code or spec is wrong. Reserve it: an unattended fix round may settle it on its own recommendation, so it must mark a decision the artifact genuinely lacks, not one the Intent or Expected Outcomes resolve.
- `Routing:` – `Fix` or `Note`, with a one-line rationale. `Fix` only when every condition of the **Fix bar** holds:
  - confidence ≥75;
  - scope relation is `primary`;
  - class is `code-defect`;
  - the fix is mechanical, bounded, and uniquely determined, and does not expand past Intent;
  - a security fix is mechanically secure, not merely plausible;
  - the remedy reverts or deletes no change it cannot attribute to the reviewed work, because the change may be another session's;
  - the remedy edits no `plan.json`: only the `andthen:plan` skill and the session executing a story write it.

  Everything else is `Note`: surfaced, never applied on this tag's authority, even under `--fix`. Ties default to `Note`.

## Findings Filter

A second pass over findings already collected. It validates, downgrades, or withdraws them and never adds one: new issues belong to the caller's Critic pass. The caller supplies the role, the review scope, the calibrations to load, and the per-finding questions. The verdicts are `VALIDATED`, `DOWNGRADED`, and `WITHDRAWN`.

**Withdrawal floor.** `WITHDRAWN` requires a concrete falsifier of one of three shapes:

- an **observed mitigation in the artifact under review** – a guard, escape, or check that demonstrably handles the path the finding names, or for docs, text that already covers what it flagged as missing;
- an **explicit upstream citation** – the requirements baseline (for a gap review the mandatory source, never the implementation under review), an authoritative external source, or an established project convention, cited rather than inferred from silence;
- a **calibration example the finding clearly matches** and that classifies it the same way.

"Low impact" or "probably fine" is `DOWNGRADED`. The floor binds every variant, and every inline self-check that withdraws a finding in place of the full pass. Without it the filter becomes where real findings get talked away.

Return one record per finding – `original_reviewer`, `original_location`, `verdict`, `final_severity`, `confidence`, `reason`, `required_change` – and close with `Filter summary: N validated, N downgraded, N withdrawn`.
