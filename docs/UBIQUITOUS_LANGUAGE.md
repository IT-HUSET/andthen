# Ubiquitous Language

> Canonical AndThen terms for code, docs, skill prompts, and review reports. Use these exact terms; avoid the listed synonyms.
>
> **Glossary and nothing else.** A term earns a row when getting its name wrong causes a defect – ambiguity, schema drift, misrouting. A row is one sentence under 200 characters: what the term is and where it lives. Mechanism, rationale, status, and open questions stay in the document that owns them – point, don't restate. A row that needs more is a spec in a cell.

## Core Terms
| Term | Definition | Avoid |
|------|------------|-------|
| AndThen | The lightweight agentic software engineering framework for AI coding agents, with spec-driven development as its main workflow – the product, plugin, and installed skill bundle as a whole. | workflow toolkit, agent framework |
| Project Document Index | The list in a project's root agent instruction file that maps document types to locations. | docs table, path map |
| Project root | The directory plan-bundle paths start from and `cmd:` proofs run in: the nearest directory above the bundle whose instruction file holds the Project Document Index, else the git root. | repo root |
| Shard | A topic file beside an indexed document, pointed at by one index line (`learnings/<topic>.md`, an ADR in `adrs/`); the index is read whole, a shard when the task names its topic. | topic file, sub-document, split doc |
| Key Dev Commands | The project's checks contract (Project Document Index; default `DEVELOPMENT.md`): the one source for build, format, lint/type, test, and run commands. | dev commands doc, command reference |
| Shared branch | The remote's default branch, or one the project's written convention says pull requests merge into; committing there first asks about a feature branch. | integration branch, main branch |
| Testing Strategy | The project's testing contract (Project Document Index; default `docs/TESTING-STRATEGY.md`): levels in use, framework and fixture conventions, the before-merge bar, and known gotchas. | test plan, testing guide |
| Visual Validation | The project's capture contract (Project Document Index; default `docs/VISUAL-VALIDATION.md`): serving, capture tooling, routes, states, breakpoints, references – never how a screen is judged. | Visual Validation Workflow, screenshot guide |
| Unattended run | A run invoked with `--auto`, never inferred from how it was launched (`unattended-runs.md`): it asks nothing and records each open decision as an `ASSUMPTION:`. | automation mode, headless orchestration |

## Requirements and Planning
| Term | Definition | Avoid |
|------|------------|-------|
| Intent Document | The five-section `intent.md` – hand-written, or from the `andthen:clarify` skill under `--brief` on any subject; on a feature it is folded into the next PRD. In prose: intent doc. | intake, requirements clarification, clarification doc |
| Feature | The smallest part of the product that gives its users something on its own; one PRD each, and a `Roadmap` line until that PRD is written. | epic, capability cluster, release |
| Roadmap | The Project Document Index document (default `docs/ROADMAP.md`): features not started in build order, the top line next, then a line per later theme not yet cut into features. | backlog, phase plan, milestone table |
| PRD | The feature-scope requirements document `prd.md` written by the `andthen:clarify` skill; the record that survives the merge, in the repo or, under `Record: tracker`, in its issue. | requirements doc, spec, product spec |
| Feature Implementation Specification (FIS) | Execution-sized specification for one story or standalone feature, authored by the `andthen:plan` skill and stored in the plan bundle. | spec, feature spec, implementation spec |
| Intent (FIS) | One-sentence statement under `## Feature Overview and Goal` naming why the feature exists – the problem solved or value unlocked. | feature description, summary, feature title |
| Expected Outcome | FIS-internal, behavioral, user-/business-observable success condition under `## Feature Overview and Goal`, tagged `[OC<NN>]`. | PRD outcome, success criterion, structural criterion |
| End state | What is true once the work is finished, the old way included: user-visible in the PRD's `Desired Outcome`, internal in the FIS's tasks and Structural Criteria. | definition of done, target state |
| Outcome tag | `[OC<NN>]` token on an Acceptance Scenario, anchoring it to the Expected Outcome(s) it exemplifies. | scenario tag, OC reference |
| Required Context | Optional FIS section for load-bearing upstream sources. | background, references |
| Plan Bundle | Co-located planning directory containing `plan.json`, generated FIS files, `prd.md` when the source was one, and optional supporting assets. | implementation plan, plan folder |
| Shipped record | A plan bundle `ship` kept with a `shipped` marker in `plan.json`, or a `prd.md` stamped `> **Shipped**:` after `ship` deleted the bundle; `now-what` reads it as history, not work. | shipped plan, finished bundle |
| plan.json | Local typed runtime plan written by the `andthen:plan` skill and read by execution, review, and routing skills; runtime state is written by the session executing each story. | plan.md, markdown plan, plan table, ledger |
| Story | Vertical, bounded, verifiable unit in `plan.json`, specified by one FIS. | task, ticket, work item |
| Cut | A several-story plan's stories in `plan.json` before any FIS exists. | skeleton plan, story list |
| Wave | The stories dependency-ready at one point of a plan run (`plan-schema.md` § Execution semantics), derived from `dependsOn` and never stored. | dependency-ready batch, phase, batch field |
| Plan run | An `andthen:exec-plan` run on a plan directory or its `plan.json`, dispatching each ready story as a story run and owning the final gate (`plan-run.md`). | plan execution, orchestrated run |
| Story run | An `andthen:exec-plan` run on one FIS (`story.md`): dispatched when a plan run launched it as a story subagent, as its request says, else direct. | FIS run, direct FIS execution, a story run no plan run dispatched |
| sourceRefs | `plan.json` story field for PRD feature IDs, anchors, and upstream requirement references that seed FIS context; Markdown label `Source refs`. | Source Refs, citations |
| assetRefs | `plan.json` story field for wireframes, ADRs, design-system references, or other upstream assets the FIS author reads and the gap lens checks code against; Markdown label `Asset refs`. | Asset Refs |
| bindingConstraints | `plan.json` top-level array of pointers (`featureId` + PRD `anchor`) to the spans that bind the plan; Markdown/prose section `Binding Constraints`. | hard requirements |
| sharedDecisions | `plan.json` top-level array of inter-story interface or design contracts referenced by producing and consuming stories; Markdown/prose section `Shared Decisions`. | cross-story notes |
| FIS Provenance | The FIS header pair `**Plan**:` / `**Story-ID**:` tying a FIS to its plan and story; not the story field `provenance`, which says why no source covers it. | provenance header |
| Wireframe | Lo-fi, static grayscale HTML layout of one page or state from the `andthen:ui-ux-design` skill's wireframes mode: structure and hierarchy, never visual design. | lo-fi mockup, sketch |
| Mockup | Hi-fi, clickable HTML pages from the `andthen:ui-ux-design` skill's mockups mode, built on the project's design system; the visual reference for what gets built. | hi-fi wireframe, UI prototype, prototype |
| Spike | Throwaway runnable code the `andthen:spike` skill builds on a `spike/<slug>` branch to answer one design question. It can span a whole feature when the answer depends on running the journey. | prototype, PoC branch |
| Spike Verdict | The block the `andthen:spike` skill prints answering its one question. | spike result |
| Agent Brief | The `ready-for-agent` handoff block `tracker triage` appends to an issue body. | handoff comment |
| Tracker resolution | Resolving the `Issue Tracker` document before any issue operation, stated once in the `andthen:tracker` skill. | backend switch |
| Published plan | A plan whose parent projection links verified child issues in its `## Stories` checklist. | synced plan, tracked plan |
| Proportionality | The `PRODUCT.md` section stating the facts a proposal is sized against: stage, scale, and standing technical non-goals. | lean mode, complexity score, simplicity principles |
| Floor option | The smallest option that still satisfies the stated criteria – do nothing, or extend what exists – carried by every alternative set. | do-nothing baseline, minimal alternative, null option |
| Preflight | Closing step of the `andthen:plan` skill. Asks outstanding decisions in one sitting and reports assumptions. Exec-side pre-run checks are admission. | decision closure, convergence gate, closure verdict |
| Non-Goals | The `PRODUCT.md` section of product-level scope boundaries, firmly rejected concepts included as dated bullets – checked at the concept level before one is re-proposed. | Out of Scope Registry, rejection log |
| Domain Map | The `docs/DOMAIN-MAP.md` document of subdomains, bounded contexts, and integration patterns, written by the `andthen:domain` skill's `subdomains` and `contexts` modes; it lists no terms. | context map file |
| Subdomain | A part of the business classified core, supporting, or generic, recorded in the Domain Map's Subdomains section. | domain area, business module |
| Architecture Model | The `andthen:describe` skill's typed `architecture-model.json`: a committed projection of the code – contexts, `ref`-anchored nodes, evidence-tagged edges – under the `Models` location. | atlas model, dependency dump, code map |
| Single-session rule | The `andthen:plan` skill's story-sizing rule: a story plus its FIS must fit one fresh-context exec run. | story budget |
| One-way / two-way door | A decision or change that is costly / cheap to reverse; the `andthen:decide` skill labels each decision, ADRs record it, and the `andthen:ship` skill states it in the PR body. | Type 1 / Type 2 decision, irreversible / reversible decision |
| Canonical triage roles | `tracker triage`'s fixed label set – states `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`; categories `bug`, `enhancement`. | triage statuses |

## Execution and Review
| Term | Definition | Avoid |
|------|------------|-------|
| Stop-the-Line | Execution discipline that treats objective red gates as work to finish before advancing or claiming completion. | fail-fast, stop work |
| Objective Red Gate | Binary failing check such as build, test, lint, type-check, wiring check, or task Verify line. | blocker |
| Subjective Finding | Review or visual-validation finding that requires judgment rather than a binary check. | review issue |
| Boy Scout tidy | A behavior-preserving fix in edited code or a minor one elsewhere, a small bug in an edited function fixed under a failing test, or the minimum fix to a required check's blocker; named in the report. | drive-by refactor, cleanup pass |
| NOTICED BUT NOT TOUCHING | Report label for an issue no tidy can fix and the task did not ask for, that someone should act on. | out-of-scope notes, FYI |
| Verification tier | `Key Dev Commands` tier: `fast` for each plan story; `full` for a direct story run or a plan run at convergence. | quick tests, full suite |
| Traceability Gate | Requirement that tests and motivated code changes trace to FIS requirements or explicitly appended discovered requirements. | trace check |
| Discovered Requirement | Requirement found during execution and appended through the FIS channel, by its story's run, another's, or a `clarify` amendment, before dependent code is written; its Interpretation is the reading. | inferred requirement |
| Finding | Concrete review issue with severity, evidence, and remediation guidance. | comment, issue |
| Findings Filter | Calibration pass that challenges candidate findings before final severity and report inclusion. | triage pass |
| Self-review | The fresh-context reviewer pass an authoring skill runs over the document it just wrote (`clarify`, `plan`), loading a rubric rather than a review lens. | doc review, document review |
| Cold read | The `andthen:plan` skill's opt-in check under `--cold-read`: fresh readers do the executor's job on the reviewed spec and are graded against an answer key written first. | goldfish read, spec quiz |
| Gap Review | Review lens comparing implementation against a requirements baseline and emitting the PASS/FAIL contract. | requirement review |
| Outcome Review | Review lens validating a finished feature against its PRD's problem, users, and success metrics by walking it as those users; readiness on the code-mode scale. | product review, acceptance review, retrospective |
| Per-story review | The one review inside a story: a fresh reviewer subagent invoking the `andthen:review` skill with `--quick` over the changed paths, on every run. | gate verdict, coordinator diff pass |
| Task progress | Stable task IDs in `stories[].completedTaskIds`, appended as each task's `Verify` passes. | checked tasks, FIS state |
| Proof lines | The story's evidence, produced by `exec-plan` where it runs: one line per `Proof` or `Verify` id – what ran and its exit code, or what was seen. | verifier, verifier report, proof report |
| Completion transition | The executing story's write of `status: "done"` together with `verified: {at, summary}`, whose summary quotes executed proof output. | mark done, status write |
| Covered stories | The stories a pull request ships: those whose `plan.json` rows the branch's own commits changed, or every story when the base has no `plan.json`. | PR stories, branch stories |
| Close-out | `ship` landing the FIS Implementation Observations, then deleting `plan.json` and the FIS files, before the branch merges; `prd.md` stays unless `Record: tracker`. | plan cleanup, archive the plan, teardown |
| plan.schema.json | The machine form of `plan-schema.md` (JSON Schema draft 2020-12), a shared canonical in `plugin/references/`. | plan schema file, the JSON schema |
| `Reviewed:` line | The completion report's one review signal: what reviewed the change, which findings were fixed, and what stays open. Also appended to the story's FIS, where `ship` quotes it. Never parsed. | gate result, story verdict |
| Decided without asking | A choice a run recorded making with nobody to ask: the list a story or plan report carries under that label, and the table `ship` writes into the pull request. | decided alone, agent decisions, decision log |
| Scope Discipline | The `review-calibration.md` counterweight to the Anti-Leniency Protocol – Analysis Paralysis, Finding Distillation, Verdict first. | proportionality, going easy |
| Follow-up review | A `review` run after a `**Remediated**:` report: the work since its Revision, its callers, and its open findings, unless a condition fails; says which findings are now resolved. | closure pass, review campaign, re-review round |
| Anchor move | A routing decision `intent-and-rules-context.md` defines against the Intent bundle, named in one cited clause. | intent check, guardrail rule |
| Implement Fix | Workflow run by the `andthen:implement-fix` skill to turn a request or a review report's findings into re-validated minimal fixes, verify them, and update workflow state. | quick implement, address comments, remediate findings |
| Tech Debt Backlog | Durable backlog for deferred validated findings that cannot be fixed in the current remediation pass. | parking lot |
| Admission test | The agent's judgment before a durable-store write, never a script check: does code or git history carry it, does it outlive the initiative, and is it unknown to a frontier model or repeated here? | quality bar, entry filter |
| Drift Note | One line under `#### DRIFT` in a FIS `## Implementation Observations`, recording deliberate code↔FIS divergence and any upstream doc it leaves stale. | reconciliation ledger, drift log |

## Protocols
| Term | Definition | Avoid |
|------|------------|-------|
| Recommend, don't decide | Clarification posture: offer a defensible recommended answer while requiring the user to ratify or redirect it. | assume the recommendation |
| ASSUMPTION: | Record of the safest defensible reading where no answer was coming; never a substitute for a question the run declined to ask (`unattended-runs.md`). | silent default |
| Next-step decision | The one `Next (fresh session):` command a pipeline skill closes on, once every open item is closed: the first case of its Follow-up that applies. | follow-up menu, next steps list |
| Proof-of-Work | `fis-contract.md` rule: a scenario's title plus any Given/When/Then is its whole contract, and its `Proof` is executable evidence that never owns acceptance semantics. | proof note |
| Prove-It Pattern | Test-first bugfix flow where a failing test proves the defect before the fix makes it pass. | regression test after fix |
| Anti-Cheat Invariant | Testing rule, every mode, that a proof test cannot be deleted, disabled, or weakened to make the build green. | weaken the test |
| Scaffolding test | A test a run wrote to drive or observe its own implementation; the `testing` skill deletes it while green once a test entering where the caller acts is seen to catch the same break. | throwaway test, temporary test |
| Falsifiability | Testing rule that each test goes red with its behavior removed; the `testing` skill names what breaks it, and the review skill's code lens checks it. | Wrong-Reason Green, Non-Vacuous Sentinel |

## Distribution
| Term | Definition | Avoid |
|------|------------|-------|
| Preview skill | A standalone skill included in the plugin whose interface can change or disappear in a minor release under the [Preview policy](../plugin/README.md#preview-skills). | beta skill, experimental skill |
| Plugin host | An agent app the plugin installs on (`HOSTS` in `scripts/andthen.py`): Claude Code, ChatGPT/Codex, GitHub Copilot where hosts are listed or labelled; Codex and Copilot after that and for the CLIs. | Codex CLI, GitHub Copilot CLI; Copilot CLI unless the fact holds for that program alone |
| Shared Plugin Asset | Canonical file under `plugin/references/` consumed by multiple skills and inlined during loose installs. | shared reference, shared doc |
| Generic Subagent | A host-provided subagent that inherits the calling session’s model and effort when a task requests a generic subagent or permits one as a fallback. | custom agent, persona agent, docs agent, sub-agent |
| Role Agent | One of four opt-in subagent definitions – `oracle`, `implementer`, `reviewer`, `worker` – shipped as templates by the `andthen:init` skill and installed at user or project level. | tier agent, model agent, oracle skill, reviewer agent |
| Model Tier | A Role Agent's task shape in the Subagent Model Policy, whose template pins a model and effort per host by the Model & Effort Selection Guide's rule. | S-tier, A-tier, B-tier, top model, cheap model, strongest model |
| Live Eval Run | One eval case dispatched to a real model through DartClaw – a cell per case and host under the `smoke` or `full` tier; the user is asked before it starts. | paid run, paid cell, paid eval, benchmark |

## Overloaded Terms
| Term | Context A | Meaning A | Context B | Meaning B |
|------|-----------|-----------|-----------|-----------|
| spec | General discussion | Any specification-like document | AndThen planning | Prefer FIS for the execution artifact generated by the `andthen:plan` skill |
| plan | Prose | The planning act, or the breakdown `andthen:plan` runs for several stories | Artifact | `plan.json`, the typed local runtime plan |
| story | Product requirements | User story in a PRD or Intent Document | Plan bundle | A `stories[]` entry, specified by one FIS once it is written |
| review | Skill | The unified workflow run by the `andthen:review` skill | Report content | Findings, verdict, and evidence produced by a lens or chain |
| agent | User environment | An AI coding agent such as Claude Code, Codex, Aider, or Cursor | AndThen delegation | A named role or generic subagent spawned by a skill |
| contract | Skill text | Parsed contract – a token, shape, path, or line another skill, script, hook, or test reads | Skill design | Skill contract – what a change to one skill must keep, in `docs/SKILL-CONTRACTS.md` |
| Intent | FIS field | The one-sentence `Intent` under `## Feature Overview and Goal` – why this feature exists | Artifact | `intent.md`, the Intent Document that precedes the PRD |
| Intent | Review loader | `Intent Context` – the governing-artifact bundle collected as falsifiers per `intent-and-rules-context.md` | Artifact | `intent.md` is at most one member of that bundle, never the bundle itself |
| context | Prompt/runtime | Model context or fresh-session context | FIS | The Required Context section carrying upstream intent |
| context | Domain design | Bounded Context in DDD | Project discovery | Project context loaded from root agent instructions |
| state | Workflow artifact | Runtime fields in the schema v2 `plan.json` governing the story – a standalone feature has a one-story plan of its own | Plan status | `stories[].status` values inside `plan.json` |
| issue | GitHub integration | A GitHub issue read as a requirements or scope source | Review | A finding; prefer Finding |
| prototype | A request to judge screen or flow design | A Mockup, from the `andthen:ui-ux-design` skill | A request to learn by running a feature or experiment | A Spike, from the `andthen:spike` skill; when unclear, ask |
| asset | Install system | Shared Plugin Asset under `plugin/references/` | Plan schema | `assetRefs` pointing to upstream assets |
