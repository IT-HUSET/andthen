---
description: First-stop router – inspects project state and routes to the right AndThen skill. Trigger on 'where do I start', "I'm stuck", 'is this a PRD or a spec'.
argument-hint: "[brief description of what you want to do]"
---

# Now What

Inspect project state and route the user to the one AndThen skill that fits next.

## Input

`$ARGUMENTS` is what the user wants to do (`REQUEST`), possibly empty.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Detect first, ask second.** Ask only what state cannot reveal: the user's actual idea or framing.
- **Two questions at most, never a menu.** One to hear the idea, one to disambiguate, then commit.
- **One handoff per invocation.** For a sequenced route, recommend the first hop and have the user invoke the `andthen:now-what` skill again; never auto-chain.
- **Planning route.** For an unplanned PRD covering several independently useful features, recommend one to deliver first and explain why.
  Route to the `andthen:clarify` skill with the PRD path or issue URL and the scope question.
  Otherwise route to the `andthen:plan` skill, even for a feature with several stories.
- **Use the user's words, not workflow vocabulary.** A first-time user does not know "FIS" or "PRD": introduce the term at handoff.

## Workflow

**1. Detect state.** Compute setup, codebase, and workflow **independently**: none decides another, so a stub never hides an active plan. Ends on the state vector, such as `setup: done | codebase: greenfield | workflow: nothing-in-progress`.

- **Setup** – the host loads the root instruction file into your context; never read it from disk. None reached you → `setup: not-started`. It lacks the `## Project Document Index` or `## Project-Specific Guidelines and Rules` heading → `setup: partial`.
- **Codebase** – `git ls-files` count and extension distribution; the rough cut is >50 tracked files with substantive code extensions. Substantial code and no map → `codebase: brownfield-unmapped`. A map at its **Project Document Index** location – a filled-in `Architecture` document, or `requirements-discovered.md` / `decisions-discovered.md` – → `codebase: brownfield-mapped`.
- **Workflow** – read the **Project Document Index** and check its paths for any of these; any → `workflow: mid-flow`, the position inferred from the artifact type:
  - `intent.md`, `prd.md`, `plan.json`, FIS files (`s[0-9][0-9]-*.md`), except in a `superseded/` folder
  - review reports with unaddressed findings (`*-review-*.md`; a clean or remediated report alone, or one whose `**Target**` names a `plan.json` that no longer exists, is retained evidence, not active state)
  - the most recent architecture or domain report (`*-architecture-*.md`, `*-domain-*.md`)
  - ui-ux-design output (wireframes, Mockups, design system) that differs from the default branch's, until it is implemented and any wireframes or Mockups among it are visually validated on this branch, because merged or finished output is a standing document

  A plan bundle is a **shipped record** when either holds:
  - its `plan.json` carries `shipped`
  - it has no `plan.json`, and its `prd.md` header carries a `**Shipped**` line

  A shipped record counts nowhere, here or in any Branch D row, nor does any other file in its directory or the requirements file its `prd` names, because `ship` deletes the rest of a bundle and keeps the requirements file.

**2. Pick the branch.** First matching row wins; ends on one branch:

| State vector | Branch |
|---|---|
| `workflow: mid-flow` | **D – Mid-flow** – active work first; a `setup: partial` gap is one advisory line, not a detour |
| `setup: not-started` or `setup: partial` | **A – Setup** |
| `codebase: brownfield-unmapped` | **B – Brownfield mapping** |
| `workflow: nothing-in-progress` | **C – Starting a feature** |

**3. Route.** Ends on one route, printed in the Output format.

### A – Setup not done

Name the chain once – clarify (optional) → plan → exec-plan → review --fix → ship – then offer the `andthen:init` skill.

### B – Brownfield codebase, no map yet

Offer the `andthen:describe` skill; on decline, fall through to Branch C.

### C – Starting a feature

**Hear the idea.** When `REQUEST` names no work, offer the `Roadmap` document's top line, and with none ask one open question: _"What do you want to build, change, or figure out?"_

**Classify the request silently, and commit.** Match the framing against the skills' frontmatter `description` fields. They leave three things unsettled:

- **Scope and completeness.** Open requirements go to the `andthen:clarify` skill.
  Settled requirements take the planning route.
- **The domain.** A request that turns on the business's parts or their boundaries, where no `Domain Map` describes the domain's parts and boundaries → the `andthen:domain` skill first. An Index entry still named `Context Map` is read as the `Domain Map`. On decline, route the request by the other bullets.
  - A library or a CRUD tool, as the `Product` document or the code shows, skips it.
  - A request describing the product as a whole goes to the `andthen:clarify` skill.
- **Genuine ambiguities** – one phrasing, two skills:
  - "X vs Y", "which pattern", "which is better/faster", "decide between", "write an ADR" – settleable by analysis → the `andthen:decide` skill; only measurement settles it → the `andthen:spike` skill.

**Disambiguate only when needed.** When the framing is genuinely ambiguous between two shapes, ask **one** question: requirements or technical decisions (`clarify` vs `decide`), whole initiative or one slice. Then commit to the likeliest route; the downstream skill redirects if it is wrong.

### D – Mid-flow

Mid-flow, do not onboard: no recap.

**Freshness gate.** When the framing suggests new work ("let's start something new") and the mid-flow signal is a stale artifact (a paused FIS, a plan whose stories have not moved), take Branch C. When in doubt, ask: "Continuing, or starting something new?"

First match wins, top-down. *The plan review* is the latest review report beside `plan.json` whose `**Target**:` is `plan <plan.json>`.
For a plan, read [`plan-schema.md`](../../references/plan-schema.md) § Story prerequisites while stories remain, else § Shipping.

- **`intent.md` present, no sibling `prd.md` or `plan.json`** – the `andthen:clarify` skill, which folds it into the PRD.
- **A PRD Open Question still awaits a person or team named by `For:`** – for an unplanned PRD or a requirement the next story needs, recommend the `andthen:clarify` skill on the PRD path **and** any answers or pointer supplied, even for a partial reply.
  With a partial reply, name who still owes what after that amendment and leave planning out of the handoff.
  Without answers or a pointer, end on `Next: blocked –` with each question and who must answer it before resuming with the `andthen:clarify` skill.
  A recommendation is no answer, and a label like `For: technical decision` names no person.
- **`prd.md` exists, no `plan.json`** – first match:
  - A `superseded/plan.json` beside the PRD → the `andthen:plan` skill on the PRD directory, naming what changed and which completed work to exclude.
  - The user explicitly asks in `REQUEST` or the PRD to compare **still-open** options, or a `Decisions Log` row supersedes a recorded constraint or ADR → the `andthen:decide` skill with the full request, including any delegated choice.
    Cite the request or reversal.
    Leaving a technical choice for later, even in the log, requests no comparison.
  - Its `Decisions Log` puts design before planning and no wireframes or Mockups cover it yet → the `andthen:ui-ux-design` skill.
  - Otherwise take the planning route, which settles open technical choices.
- **`plan.json` with a story neither `done` nor `skipped`** – check `plan-schema.md` § Story prerequisites for the first dependency-ready story in source order before offering the `andthen:exec-plan` skill on its FIS.
  With none dependency-ready, offer it on the plan directory.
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
- **User says "stuck" with mid-flow state** – ask: "What did you last do, and what's not behaving as expected?"

## Output

Name the workflow position, print each step of the route on its own line, then ask `Run it? (Y/n)`, or end the run there when the request asks for a recommendation only.

Two routes print in place of that format and end the run:

- **`Next: blocked –`** and what is missing, with the answer, evidence or work that clears each blocker.
  Omit commands, even examples for later, because a pasted command starts a fresh session without the warning.
- **`Next (fresh session):`** and the `andthen:ship` skill on `<plan.json>`.

## Follow-up

- **Run the route**: on acceptance, invoke the skill with the arguments you recommended, including `REQUEST` where its input takes it.
  The `andthen:init` skill takes a project name.
  On decline, stop.
- **Answer "what does X do?" from the target skill's frontmatter `description`**, or its SKILL.md when the question needs flag or mode depth, then offer to invoke. Never from memory.
