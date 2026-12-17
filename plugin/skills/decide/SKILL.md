---
description: Technical decisions, made and recorded – interviews the user over the choices a technical solution needs, recommends each, deepens a contested one into a weighted trade-off, writes ADRs. Trigger on 'decide', 'write an ADR', 'trade-off', 'compare options', 'which approach'. Design advice and analysis of existing structure are the andthen:architecture skill.
argument-hint: "[--output-dir <path>] [--auto] <decision | technical area | PRD, Product document, plan, or report path>"
---

# Decide

Interview the user over the technical decisions a solution needs until each is made, then record it: an ADR, or a Still Current line in the `Decisions` document. A contested decision gets a weighted trade-off analysis before it is made.

## Input

`INPUT` is `$ARGUMENTS` minus flags: a decision, technical area, PRD, `Product` document, plan, or architecture or review report.

- `--output-dir` sets `OUTPUT_DIR` for trade-off artifacts. Absent, it is the **Project Document Index** `Research` location, else `docs/research/`.
- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.

`Decisions`, `ADRs`, `Product`, `Roadmap`, `Learnings`, `Architecture`, and `Domain Map` are Project Document Index entries. An Index entry still named `Context Map` is read as the `Domain Map`.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Cite settled decisions.** Use the code, an `Accepted` ADR, a Still Current line, or a Preflight answer from the `andthen:plan` skill quoted from the FIS. Reopening one needs new evidence. A `Proposed` ADR, a **Pending** entry, and a `decisions-discovered.md` Still Current line still need a decision.
- **Attended, recommend and ask.** Give one decision per question, the recommendation and rationale first, consequential alternatives, and room for free-form input. The asking turn ends on the question, never on a report of what was produced: use the host's structured user-input tool wherever it holds the turn for the answer, otherwise the reply. Questions past the tool's per-call limit go in consecutive calls, with nothing done between them. A suggested or preselected answer or detailed `INPUT` is not confirmation.
- **Unattended, settle the choices in scope.**
- **Fit over fashion.** Recommend from fit for this project, never popularity or novelty.
  Use the floor option in [`design-tree.md`](../../references/design-tree.md) as the baseline for every comparison.
- **Anchor on the `Product` document's Proportionality facts.** Drop or flag an option they do not carry or a standing technical non-goal forbids, citing the anchor (`flagged: exceeds stage prototype in docs/PRODUCT.md`). When the facts are absent, ask for all three in one question before you recommend, and write the answers into its Proportionality section, `unknown` for one left unanswered. An unattended run skips the question, writes nothing to `Product`, and says the anchor was unavailable.
- A project document the run creates – `Decisions` on the first registration, `Product` on the first Proportionality answer – is seeded through a `worker` subagent that invokes the `andthen:init` skill with `seed <Index entry>` and the content to seed.
- A first write to `ADRs` or `Research` at its default adds its Index entry through a `worker` subagent that invokes the `andthen:init` skill with `seed <Index entry>`.
- Every dispatch is a fresh subagent: the installed role agent it names (`oracle`, `implementer`, `reviewer`, `worker`) when available, else a generic inherited subagent. Never pin model or effort in a prompt.
- No code changes.

## Workflow

### 1. Frame the decisions

Read `Decisions`, `Learnings`, `Architecture` and `Domain Map` where present, and the code `INPUT` touches. List the decision points, decomposed per `design-tree.md` where a flat list would hide the real trade-offs, and sort each:

- **settled** by a source you can cite – cite it;
- **a requirement** – user-visible behaviour, scope, or a threshold users would notice – goes to the `andthen:clarify` skill;
- **binds beyond one story or is costly to reverse** – decided in this run, labelled a one-way or two-way door;
- **local to one story** – left to the `andthen:plan` skill's Preflight.

Attended, open the first round with the list and its sorting so the user can adjust it.
For a review handoff, settle only the choices it names.

For a `decisions-discovered.md` input, attended, ask one confirm-or-reopen question over its Still Current lines. Unattended, corroborate them against the project before recording.

**Gate**: every decision point sorted, settled ones cited.

### 2. Settle the choices

Resolve choices in dependency order. Attended, ask in rounds, one round for all choices whose prerequisites are settled. When the user wants questions to hand to someone else, list them and name each follow-up's prerequisite answer. For a load-bearing choice, check what it costs, what breaks at 10x, and what reversing takes.

A decision is **contested** when the user asks for a comparison, evidence needed to recommend is missing, or the options on a one-way door are closely matched.
For a contested decision, run [`trade-off.md`](references/trade-off.md) before recommending. Attended, run it in that decision's interview round.
Its Findings Filter reviewer reads [`review-calibration.md`](../../references/review-calibration.md).
A question only running code settles goes to the `andthen:spike` skill, whose Spike Verdict folds back in as evidence.

Before recording, take one second opinion on the one-way doors the run decided, once per run:

- Spawn one fresh read-only oracle subagent with each one-way door, its rationale, the rejected alternatives, and the answers and Proportionality facts it rests on, asking where each is wrong.
- It returns each objection with its evidence, or what it checked before agreeing.
- An objection you accept reopens the frontier with that evidence.

Attended, play back each decision with its rationale and cost, any objection it was kept over and why, and what stays open, in the user's words. Ask whether that is it and offer `Accepted` or `Proposed` ADRs, recommending `Accepted`. A correction reopens the frontier. Unattended, record the same rationale and any retained objections for later review.

**Gate**: each choice has an answer or a named missing prerequisite, and the one-way-door second opinion has returned when applicable. Attended, confirm the settled set and ADR status.

### 3. Record

Record each decision at its weight:

- **An ADR** for a decision with real alternatives and consequences, from [`adr-template.md`](references/adr-template.md), in the `ADRs` location, else the project's ADR directory or `docs/adrs/`, numbered in that directory's scheme or from `ADR-001`. Use the user's status when attended and `Accepted` when unattended. Update an accepted proposal in its file and row. Record any retained second-opinion objection and your reason under *Consequences*.
- **A Still Current line** for a load-bearing choice with no real alternative: `**<Topic>**: <decision + brief rationale>` under the `Decisions` document's **Still Current**.
- **A Pending bullet** for an attended decision parked as open or a choice still missing a technical prerequisite after investigation.

Register each ADR, and each one a `decisions-discovered.md` lists, in `Decisions` with a **Current ADRs** row – `ID` linked to the file, `Title`, `Status`, `Scope` (one phrase) – idempotent on ID, updating an existing row in place. When it supersedes a prior decision, move the prior row to **Superseded** with `Prior Decision` (linked), `Superseded By` (linked to the new ADR), and `Notes` (one-line reason).

A PRD or the `Product` document among the inputs: each line that parks a decision this run settled keeps its text and names the ADR or Still Current line that settles it.
Nothing else in it changes.

**Gate**: each decision registered and linked from the input where applicable.
Link the accepted ADR sections and Still Current entries separately from proposals, using project-relative paths.
For proposals, name who decides what and which work waits.

## Follow-up

Close on one `Next (fresh session):` line for the first case that applies.
When invoked by another skill, return each settled decision's binding artifact and rationale, or the unresolved prerequisite with evidence, and the next action to that caller.
For a plan or FIS read [`plan-schema.md`](../../references/plan-schema.md) § Story revision and § Story prerequisites.
On a PRD with a revision request for later, keep the PRD as input.
Carry the request and settled decisions into design, or use them instead of planning the whole directory.
If the decisions invalidate the revision target, return to the user for updated scope.

- **An unattended requirement has no PRD** – the `andthen:plan` skill on its known source with the requirement to settle.
- **A requirement needs clarification** – the `andthen:clarify` skill with the requirements and the affected PRD or issue URL. Before a PRD exists, use `--mode feature` with the requirements and any known feature they affect. For a tracker item yet to be picked, name the queue and the requirements to pass with its URL.
- **An accepted review decision leaves a re-check or a repair within `implement-fix` scope** – the `andthen:implement-fix` skill on the report with the finding and decision.
- **Every decision recorded is one the FIS already states** – apply § Story prerequisites before offering the `andthen:exec-plan` skill on that FIS.
- **The run served a plan or FIS** – follow § Story revision with the recorded decisions.
  Return changes to started work to the user, because replacement waits until the plan and FIS files are preserved under `superseded/`.
  For a FIS without a plan, use the `andthen:plan` skill on that file with the decisions.
- **The run served a PRD whose `Decisions Log` puts design before planning, and no wireframes or Mockups cover it yet** – the `andthen:ui-ux-design` skill on `<prd-dir>`, requesting the design-system mode first where the project has none.
- **The run served a PRD** – the `andthen:plan` skill on `<prd-dir>`.
- **`INPUT` names the `Product` document** – the `andthen:clarify` skill in `--mode feature` on the named feature, first local `Roadmap` entry or selected issue URL, if known. For an unselected tracker item, tell the user where to pick one.
- **Otherwise** – the recorded paths, and no line.
