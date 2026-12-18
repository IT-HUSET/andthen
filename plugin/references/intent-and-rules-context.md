# Intent and Rules Context

The two context bundles behind critiquing or applying a change to a codebase: what goes in each, and how each routes a decision.

## What to collect

Before any finding pass, routing decision, or mutation:

### Project Rules Context

- The project-tier instructions the host loaded, plus the local rule / guideline files they reference (typically under `docs/guidelines/`, `plugin/references/`, or whatever the project uses).
- The **Review Policy** document when the Project Document Index carries that entry – an optional, project-authored calibration of the review itself, not a rule set about the code. Three citable sections: `## Excluded Paths` (globs for generated, vendored, or migration paths), `## Extra Passes`, `## Verdict Thresholds`. No skill creates it. Without it nothing degrades, the defaults are the policy.
- Skip process rules the diff cannot verify.
- Record source paths (file + section) so any finding that traces to a rule can cite the rule by source.

### Intent Context

A binding condition is a requirement, decision or approval that must be settled before the work it governs is built, approved or published: a plan's `bindingConstraints` or `sharedDecisions` entry, a FIS source, or one the request or a handoff states.
Use the original request and every binding condition that applies, including one supplied only at handoff.

- Find governing sources through the Project Document Index, changed paths and plan references.
  For a FIS follow its Plan and Story-ID to the row's `sourceRefs` and applicable constraints, alongside any Required Context.
  Include every applicable tier, from the Product document (default `docs/PRODUCT.md`), `clarify` output and the PRD down to the active plan story and its FIS.
- Collect Intent, Expected Outcomes, Non-Goals (including anti-goals), scope exclusions, deferrals and Product Proportionality.
- Cite tier, file and section or supplied evidence for each anchor.

If no governing artifact is discoverable, omit the Intent Context bundle and route on severity, confidence and scope alone.
Never infer intent from implementation.
If a binding condition is missing or disputed, withhold the approval, build and fixes it affects until its owner supplies the source or resolves the conflict.
Name the gap and ask that owner for the source or decision.

## How to use the bundles

Both bundles are **falsifier sources**, not coverage checklists – evidence the executor cites to dismiss, demote, promote, or block. Canonical anchor moves, composed into your own gates:

- **Contradicts a Non-Goal / Out-of-Scope statement / explicit deferral** → dismiss the finding with the artifact cited as the falsifier. A change the user asked for that contradicts one is a decision for the user, not the run: ask it attended; unattended, leave the change unmade and record `ASSUMPTION: <Non-Goal> stands – the user revising it`, citing the artifact.
- **Flags missing behavior the artifact defers to a later story** → real but out-of-scope for *this* change set; demote to a note-class finding, do not auto-apply.
- **Contradicts a stated Expected Outcome** → promote, regardless of where severity heuristics would otherwise land it. A real intent violation outweighs a low severity score.
- **Violates a Project Rules Context rule** → surface as a finding with the rule cited by source. Route severity through your own review or mutation policy; this reference supplies trace evidence, not a uniform blocking mandate.
- **Falls inside a Review Policy exclusion, or under one of its calibrated thresholds** → in the `andthen:review` skill's Guardrails pass, drop it with the policy cited exactly as a Non-Goal is; elsewhere surface the hit instead. Policy calibrates *coverage and severity* and nothing else, and only stricter – a policy that would widen the Fix bar, change the finding contract, or empty a pass's coverage is out of scope: surface it and review under the defaults.

Boy Scout cleanup, where permitted, is bound by these anchors: a cleanup that would alter behavior covered by an Expected Outcome, change a structure the artifact explicitly chose, or contradict a Non-Goal is **out of scope for the cleanup pass** even when the code-quality heuristic favors it.


## Output contract

Cite each applied rule by file and section.
Name the Intent anchor on each routing decision in one clause, or report none discoverable.

## When to skip

Skip collecting the bundles only for pure analysis that proposes no change and is not a review, or for a trivially scoped fix where the lookup costs more than the drift risk.
Binding conditions apply even then.
