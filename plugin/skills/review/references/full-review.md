# Full Review

**Contents**: Workflow (1. Resolve Scope · 2. Plan Coverage · 3. Run Find-Passes · 4. Filter, Classify, Route) · Output · Follow-up

## Workflow

### 1. Resolve Scope

Build one target map: review target, implementation scope, requirements baseline, and user intent; the resolved lens set and why; the Intent Context source or `none discoverable`; and any recorded Drift Notes from the governing FIS's `## Implementation Observations`.

Read the latest earlier report on this target, including `## Remediation Status`, beside the named follow-up report or otherwise at the Output destination.
When a repair plan replaced the named report's target, take that report as the earlier review and keep its implemented surfaces and uncovered callers in scope.
Read each governing FIS's open `## Implementation Observations`, including quick-review findings and `NOTICED BUT NOT TOUCHING`.

Narrow the scope only when all three hold, and otherwise name the failed one on the scope line:
- that report carries `**Remediated**:`;
- this run resolves no lens that report did not run;
- the commit in its Revision is in HEAD’s history and any `-dirty` patch can be identified for comparison.

Compare with the reviewed content and cover later changes (including untracked files), affected callers, open findings and outstanding independent checks.
Step 2's fan-out trigger and the `security` escalation read that delta.

For each earlier finding or open FIS observation:

- Cite the evidence for its current state against the original failure, even if marked resolved.
- Reopen a resolved finding only when its original failure recurs, even at a new site.
- Send open or regressed findings to Step 4, except MEDIUM or LOW ones marked `SURFACED` or `DEFERRED` in the earlier report's `## Remediation Status` or summary.
  Keep their Coverage Matrix rows and list them in the summary with their mark, without blocking readiness or triggering another fix round.

Resolve the lenses by the first rule that applies:

- **Explicit `--mode`**: run those lenses, a chain in declared order for reporting. `mixed` is a resolved lens set, never an explicit value: `code`, `gap`, `security` when its trigger fires, and `outcome` with a PRD baseline (`lens-outcome.md` § Baseline).
- **No `--mode`, but the request names review concerns**: map them to lenses in mention order.
  - `security` – security, vulnerability, authz, injection, secrets
  - `code` – correctness, bug, logic, edge case, docs, README, comments
  - `gap` – spec, requirements, acceptance, "matches the spec", conformance
  - `outcome` – solves the problem, user need, success metrics, product fit

  A concern names what to *check*. A topic noun naming what the target is *about* is not one ("review the docs for the auth feature" → `code`, not `security`).
- **No `--mode` and no named concern**: requirements-vs-implementation fit or a broad audit → `mixed`; a PR, code, or implementation audit with no baseline, a docs-only change set included → `code`. Neighboring requirements docs are context, not a baseline – only the fit question makes them one.

Only the `--mode` flag is explicit. A concern- or signal-derived lens set still gains `security` when a `lens-security.md` escalation trigger fires; under the flag, the code lens flags missed security coverage as a HIGH finding instead.

A requirements document is reviewed where it is written – the `andthen:clarify` and `andthen:plan` skills each close on a self-review – and here only as the baseline `gap` and `outcome` read. A bare PRD, plan, or FIS with nothing implemented against it is routed there.

Stop if no lens can resolve its target or baseline, an unsafe external action is required, or publication cannot proceed.

**Gate**: target map, lens set, rules/intent context, and recorded drift are explicit.


### 2. Plan Coverage

On a narrowed follow-up, limit Coverage Matrix rows to Step 1’s scope.
Give each its own row, grouping equivalent callers.
Put other code, including unchanged callees, in the relevant row's `Evidence read` cell.

For each active lens, check these surfaces within the scope set in Step 1:

- FIS/PRD/issue claims, Acceptance Scenarios, Structural Criteria, Work Areas, Expected Outcomes, Non-Goals, and explicit deferrals
- Changed implementation/config/test/doc artifacts and their obvious callers/consumers
- Trust boundaries and security-trigger surfaces

For each surface, capture:

- `surface`
- `evidence read`
- `positive proof`
- `falsifier attempted` – the negative/edge/path/state that would prove the artifact does not actually satisfy the claim
- `result` – `covered`, `finding`, or `not reviewed`

`not reviewed` on an in-scope primary surface becomes a finding unless a cited Intent/Non-Goal/deferral or a Review Policy exclusion removes it from scope.

**Test-contract falsification.** When any proof-bearing artifact above changed, ask for each important assertion: “What bad state would still pass?” A missing probe is a finding when it threatens the story intent.

Group falsifiers by threatened invariant and cover relevant equivalence classes together.
Distinct defects can break the same invariant, so a shared symptom alone does not reopen a finding.

Before bespoke harnesses or adjacent tracing, anchor a candidate to Intent, a Project Rule, a documented/public input contract, or a causal regression.
Otherwise give it one bounded inspection, then route it `Note`.

On a narrowed follow-up, credit independent checks documented in remediation evidence where their lens, proof and falsifier still cover the current patch and callers.
Attack the gaps, later changes, open findings and outstanding failures.

Slice the plan into partitions per `large-diff-fanout.md` only when the fan-out trigger fires, because each partition costs about one full review:

- **Large surface** – ≥20 changed files, ≥1000 changed LOC excluding generated/vendor/lockfile noise, or 3+ top-level packages/modules/app entry points.
- The caller asked for a partitioned review explicitly.

A caller who asks to keep it inline suppresses it, and the report line is contract: `Fan-out suppressed; inline review over <N>-file diff`.

**Gate**: coverage plan exists and high-risk surfaces have falsifiers assigned.


### 3. Run Find-Passes

The **lens pass** is the unit of work, and one pass carries every resolved lens. Inside the pass:

1. **The Guardrails check** runs first, once, against diff-verifiable Project Rules Context. Each violation counts toward `Guardrails Coverage: N checked, M findings`; a missing or zeroed line means the check did not run, not that nothing was checked. A **Review Policy** document in that bundle supplies the project's own calibration, per `intent-and-rules-context.md`.
2. **Each lens** runs against the coverage plan, in the Critic posture.
3. **`refactor-invariants.md`** runs its triggered checks when a deletion, rename, relocation, cache, codegen, schema, or parameter-threading trigger fires.

Below Step 2's fan-out trigger the whole run is one pass, and a chain's pass is always a reviewer subagent carrying every lens: those rubrics and calibrations are the read-set that would crowd out the filtering, judgment, and report this session still owes. Above it, run one subagent per partition per `large-diff-fanout.md`, then its boundary pass, inline or as one final subagent on a very large diff.

**Gate**: the Guardrails check, every resolved lens with its Critic posture, the triggered refactor-invariant checks, and any partition and boundary pass completed, or explicitly marked unavailable with impact.


### 4. Filter, Classify, Route

When lenses report the same gap, or distinct gaps sharing one pattern, link them: one defect is one finding naming each lens, and a shared pattern is stated once, with its consequence and the findings that show it. Every accepted finding carries the full field set plus `Class:` and `Routing:` per `review-calibration.md` § Structured Finding Contract, which owns the field names, the class meanings, and the Fix bar. Routing keys on **fix character, not defect severity**, because without that split every accepted finding flows into `--fix` and marginal observations become edits. Intent anchors route as `intent-and-rules-context.md` says, each decision citing its anchor.

**Gate**: every finding has passed § Findings Filter, and every accepted one is structured, classed, routed, and scored.


## Output

Write one report to the first destination that applies, never into a source tree:

1. `--output-dir`, when given.
2. The spec directory the run is already anchored in – the reviewed document's own, or the one holding the governing FIS or plan Step 1 resolved as Intent Context.
3. `reviews/` under the **Project Document Index** `Agent Temp` location.

Name the file `<feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md`:

- `<feature>` is the name of the spec directory the run resolved, whether or not the report lands there, plus `-<story-id>` lowercased for a story target. With no spec directory, it is your own slug for the target.
- `<agent>` is the executing agent's short name: `claude`, `codex`, else `agent`.
- A colliding name takes `-2`, `-3`, ….
- `<suffix>` comes from this table:

| Resolved lens set | Report suffix | Mode token |
|---|---|---|
| `code` | `code-review` | `code` |
| `gap` | `gap-review` | `gap` |
| `security` | `security-review` | `security` |
| `outcome` | `outcome-review` | `outcome` |
| any chain | `mixed-review` | `mixed` |

Write it from `report-template.md` – header, sections, finding blocks, and verdict line in the template's literal shapes and order – because downstream tooling parses the file by them. Verdict and readiness values come from `review-verdict.md`.

**Gate**: one consolidated parseable result delivered.


## Follow-up

Before remediation or any handoff, exclude work blocked by missing or disputed binding terms.
Name the evidence and owner needed to resume.
Route only independent authorized work below, or end on `Next: blocked –` if none remains.

**`--fix`** invokes the `andthen:implement-fix` skill once on `<report-path>` with repair limits and applicable binding conditions, adding `--auto` when unattended.
Skip and say why if there are no findings or, attended, only Notes.
Commit verified changes per `verification-evidence.md` § The commit rule.
Attended, ask the returned questions after `Next` unless the handoff covers them.

Record recurring traps (two or more sites) per the `Learnings` admission rule, in the report alone for read-only work.

Print the report path relative to the project root, absolute when unattended, and after `--fix` the returned `Decided without asking:` lines.
Stop at findings for a PR or a requested report-only endpoint.
A publication hold excludes the whole shipping step, including tracker writes and cleanup, even with a prepared PR.
Take the first matching `Next` route.
Print commands as `Next (fresh session):` or return the handoff to the calling skill.
Carry the authorized findings, working copy, revision and any publication hold inside every handoff.

- **Unattended remediation returned a plan handoff** – relay it with `<report-path>` and the original review target and lenses.
- **Unattended, report-only review leaves an open CRITICAL or HIGH finding** – the `andthen:implement-fix` skill on `<report-path>` with `--auto` as its own remediation invocation.
- **An open CRITICAL or HIGH finding matches a finding route below** – take that route using the current disposition.
- **Attended, any other open CRITICAL or HIGH Note, `DEFERRED` or `UNRESOLVED` finding** – `Next: blocked –` with what clears it. Ask any outstanding decision, recommendation first.
- **A load-bearing check still fails** – the `andthen:triage` skill with the failure and report path.
  Supply the same review command for triage to print after a verified repair.
- **Remediation returned a route other than `andthen:ship`** – relay it. After a technical failure, keep any review debt in the report.
- **Another open finding matches a finding route below** – take that route.
- **A required check remains outstanding** – `Next: blocked –` with the missing evidence, owner and scope.
- **Publication on hold** – no shipping step.
- **A `plan.json` target ready under `plan-schema.md` § Shipping** – the `andthen:ship` skill on `<plan.json>`.
- **Otherwise** – no line.

**Finding routes**, first match:

- **Attended, a PRD-side outcome finding, unless a `plan.json` target is ready under § Shipping** – the `andthen:clarify` skill on the PRD with the listed gaps.
- **Attended, an unsettled reconciliation finding** – the `andthen:decide` skill on `<report-path>` with the finding and decision needed.
- **An authorized repair in `implement-fix` scope is still to attempt** – the `andthen:implement-fix` skill on `<report-path>` with the findings and any decision authorizing their repair.
