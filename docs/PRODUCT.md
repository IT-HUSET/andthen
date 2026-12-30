# Product: AndThen

## Vision

AndThen is a lightweight agentic software engineering framework for AI coding agents, with spec-driven development as its main workflow. It helps developers and teams turn intent into verified changes.

## Target Users

- **Developers and teams using an AI coding agent** (Claude Code, ChatGPT/Codex, GitHub Copilot, or another agent through loose skills): have the agent build against a spec they agreed to.

## Value Propositions

- Aims for fewer omissions, less rework, and less routine supervision on the way from intent to a verified change a person can answer for. Not yet measured (see Success Metrics).
- Integration through files: other tools work with its artifacts' documented shapes (PRD, `plan.json`, FIS, review report), not through an API or service.

## User Needs

What a user must be able to do.
A need outlives the skills that meet it today, so a change that merges, splits, or rewrites a skill is checked against these.
`docs/TESTING-STRATEGY.md` § Promises and Their Proof groups the skills' promises under these needs, with the eval criterion that proves each.

- **Start in your own words** – describe an outcome without knowing the method, and get no more process than the work needs.
- **Change a requirement** – a changed promise reaches its requirements source and the work still pending.
- **Delegate with the right mandate** – the agent builds as far as it was authorized and stops where an approval is due.
- **Resume** – a fresh session finds the work in progress from the project files.
- **Judge the result** – see what changed, what was checked, and what the agent chose alone, without reading the whole change.
- **Trust the evidence** – each claimed outcome names the proof that was run and its result, and shows what no independent check covered.
- **Improve the next run** – find where project guidance or working practices caused rework and tell whether a change helped without losing a check.

## Product Principles

- **Decision Rule:** Choose the smallest approach that meets the requirement and its verification bar; extending what exists, or changing nothing, is always a candidate.
  Every addition – a step, artifact, dependency, configuration, agent call, concept, instruction, rule, or check – names the outcome it enables or the failure it prevents.
  Skill text serves the **main path**: the cases most real runs of a skill meet, and the inputs its users type often.
  A flag's or mode's own text is measured on the runs that give it.
  A session staged to test AndThen, an eval cell, or a reviewer's hypothesis puts no case on the main path.
  Off it the user's prompt carries the case, and only a destructive failure, as the **Skill-authoring guidelines** define one, gets text.
  A new check outside skill text covers the main path or a destructive failure.
  A **concept** – a coined term, a named state, a flag, a mode, or anything one skill writes for another to read – is judged whole: whether the skill meets its purpose without it.

  The rule covers existing design in scope, not only proposals: simplify or remove machinery whose benefit no longer covers its cost. That is judgment, not another approval step or document.
- **Lean:** one source of truth per fact; rework it rather than layering duplicates, exceptions, and bookkeeping on top.
- **Lightweight:** each skill is useful without adopting the whole pipeline. Dependencies stay few, and context loads only when a path needs it.
- **Efficient:** optimize total cost to a verified completion, not local savings that raise failures or rework.
- **Pragmatic:** size planning, specification, and review to scope, uncertainty, and consequence – a one-line fix needs no PRD.
- **Flexible:** adapt to the project and the run at hand. Respect the project's existing locations, tools, and conventions, and keep artifacts readable on every supported host. Word each instruction as generally as the skill's purpose allows, so it fits runs its author did not picture. Strictness – a fixed procedure, format, order, or input check – stands only where a contract, a gate, or a recorded failure needs it.
- **Robust:** follow Postel's law – write artifacts to their templates, read input leniently. A missing field, a partial header, or an off-template file gets its best reading, recorded where it matters, and the run continues. Stop only when the run cannot proceed, never on form alone.
- **Verified:** prove intended behavior with evidence its author did not produce – an executed test, a fresh-context reader. A pass that re-reads its own output is not verification. Remove such a pass by an explicit workflow change; a run never skips an active gate.
- **Human-owned:** a person answers for every change, so its intent and accepting it into the shared branch stay theirs, and in attended work so does a decision that binds beyond the work or is costly to reverse. `--auto` delegates such decisions within the work's authorized scope, with the choice and rationale recorded for later review. Without reading the whole change, they must be able to find what the agent chose without them, what the change does, and where it could be wrong. Saving human time never justifies giving up what stays theirs or what they must be able to find. More questions, approval steps, or pages are not ownership: ask nothing the request or a document already answers, make an aid to understanding replace reading, and add no generated text nobody will read.
- **Intent-driven:** say what, leave the how. A skill states its purpose, the outcome and how it is recognised, the constraints, what stays with a person, who does which part, and the reason behind each rule that runs against a model's default. Method is the model's: a prescribed technique ages with each model release, and then it holds the better model back (Sutton's "bitter lesson"). Approvals, guardrails and the contracts between steps are what, not how, and no model release retires them.
- **Readable:** agents execute skill and reference files, people maintain them. Plain, concise language; a scannable structure with the flow visible at a glance, one concern per paragraph, and file links gathered where a file loads, not threaded through the prose.

## Non-Goals

- A mandatory methodology, a fixed project layout, or a rigid input format.
- Replacing coding agents, execution platforms, or project-management systems.
- Keeping specs in sync with code after merge. `plan.json` and each FIS govern one branch, and `ship` deletes them before its merge unless the user keeps them as an unmaintained record; the Product document, PRDs, Learnings, and Decisions stay. A spec maintained past merge is a second record of what the code already states.

## Proportionality

- **Stage**: experimental framework, distributed as 1.x. Each adopting project sets its own criticality and verification bar.
- **Scale**: users, active maintainers, and artifact volume are unknown; size nothing against assumed scale.
- **Distribution**: one `plugin/` directory under Claude Code and Codex manifests, the Claude Code pair also serving Copilot, plus `scripts/andthen.py`, which installs the plugin on each host or loose skills for other agents; no build step and no AndThen-operated service.
- **Runtime**: prompts and assets only; no shipped script.
- **Standing technical non-goals**: no required hosted control plane, no central workflow database, no duplicated downstream adapters. Workflow state lives in the local artifact that owns it.

## Success Metrics

Compare equivalent tasks at the same verification bar on requirements met, escaped defects, rework, tokens, elapsed time, and human intervention, counting setup and failed attempts. Count corrections and rescues apart from the questions a skill asks by design. Skill counts, document volume, and completed workflow steps are not evidence of value.

No baseline exists. The eval harness (`evals/`) checks that skills behave as specified on Claude Code and Codex; it does not compare against working without AndThen. Never report an expectation, or an eval pass rate, as a measured gain.
