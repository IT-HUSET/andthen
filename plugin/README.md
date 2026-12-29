# AndThen Plugin

Lightweight agentic software engineering for AI coding agents, spec-driven when the work needs a spec.
This reference covers all 22 skills, what to type, what comes back and what might surprise you.
For recipes, see [`COOKBOOK.md`](../COOKBOOK.md).
For the workflow overview, see the [main README](../README.md).

## Installation

Install steps for Claude Code, ChatGPT/Codex, GitHub Copilot, and other agents live in the [main README](../README.md#installation). With the repo cloned, `python3 scripts/andthen.py install` from its root installs it on every host whose CLI is on `PATH`.

## Setup

Skills read your project's root agent instruction file (`CLAUDE.md` for Claude Code, `AGENTS.md` for Codex, Copilot, and generic agents) for two things:

- **Project Document Index**: a list that maps each document the project has (specs, plans, decisions, testing strategy) to its location and says when to read it, so skills know where to read and write. Documents are read whole, so keep them short; an entry's trigger may name the part to read only for history or reference that no task is checked against, such as a changelog.
- **Project-Specific Guidelines and Rules**: your own conventions and workflow notes.

A **shared branch** is the remote's default branch, or one your written convention (`CONTRIBUTING.md` or the instruction file) says pull requests merge into, such as `develop`. Every skill that commits asks there whether to start a feature branch first.

Skills name documents and folders by their Index entry (Specs & Plans, Agent Temp, Research, Models, Tech Debt, Learnings). The Index lists only what exists: the skill that first writes a document or folder creates it at its default path and adds its entry, and a `Roadmap` entry may name a tracker board, milestone, or query instead of a file. The `fast` and `full` check tiers are rows of the `Key Dev Commands` document.

When you use both tools, `AGENTS.md` holds the content and `CLAUDE.md` is a thin `@AGENTS.md` import. The `init` skill writes both from the [starter template](skills/init/templates/CLAUDE.template.md).

### How AndThen describes a project

Each aspect has one source of truth: a Markdown document, the code, or an event-storm board. A committed projection (JSON) is regenerated from its source at deliberate points, and one that disagrees with its source is stale. Neither a projection nor a board is hand-edited.

| Aspect | Source of truth | Committed projection |
|---|---|---|
| Product intent | `PRODUCT.md`, including its Proportionality facts | none |
| Domain structure | `DOMAIN-MAP.md`: subdomains, bounded contexts, integration patterns, no terms | none |
| Domain language | `UBIQUITOUS_LANGUAGE.md` (glossary only) | none |
| System structure | the code (`ARCHITECTURE.md` is prose orientation) | `architecture-model.json` via `describe --model` |
| Domain discovery | `event-storms/<slug>.json`, the board `domain --mode event-storming` writes as its session's record and a later run on the same scope resumes | none |

Projections and boards live under the `Models` Index location (default `docs/models/`) and record the commit they describe in `meta.revision`, suffixed `-dirty` when the working tree differs.

### Foundational Rules and Conversation Style

**Project rules.** At the end of a run, `init` offers the [critical-rules starter](skills/init/templates/guidelines/CRITICAL-RULES-AND-GUARDRAILS.md) for your root instruction file. The rules then travel with the checkout into CI and containers. They are sensible defaults and a starting point, not a standard: read them one by one, and change or delete any that do not fit your team. `init` leaves an adopted block alone unless you ask for an update, and shows the diff first. Outside subagents, a skill you run by name without choosing a flag or mode first asks for any missing required input and applicable modes or main flags, recommending the defaults.
With a request or report, `implement-fix` skips the mode question because its only flag is `--auto`.

- Declining writes `<!-- AndThen critical rules: skipped -->` to the instruction file, and later runs respect it. Ignoring the offer writes nothing, so the next run offers again.
- To adopt later, ask init to remove the marker and add the rules. Without init, ask your agent to adopt the starter in your root instruction file, preserving existing policy.

**Conversation style.** [`concise-critical.md`](skills/init/templates/output-styles/concise-critical.md) asks for a critical stance, the answer first with any ask last, and plain words a reader coming in cold can follow. A report after work runs as long as what you must decide, not as long as the work; an explanation runs until you can act on it without a follow-up question, and output you asked for comes whole. It belongs in the system prompt, where it survives compaction, so init configures it only when you ask. To set it yourself:

- Claude Code: set `"outputStyle": "andthen:concise-critical"` in `~/.claude/settings.json` and start a new session. If your version does not list that name, copy the file to `~/.claude/output-styles/` and use `"outputStyle": "concise-critical"`. A project-level `outputStyle` overrides the user-level one.
- Codex: put the style body (everything below the frontmatter) in `~/.codex/config.toml`:
  ```toml
  developer_instructions = """
  <body of skills/init/templates/output-styles/concise-critical.md>
  """
  ```
  Do not use `model_instructions_file` for this: it replaces Codex's base instructions.
- Copilot has no style setting. The closest place is `~/.copilot/copilot-instructions.md`, which every session loads: put the style body there between `<!-- andthen-style -->` and `<!-- /andthen-style -->`, the block init writes and replaces.

## Workflows

Every skill works standalone. The root README covers [how the workflow fits together](../README.md#the-workflow), and the cookbook has runnable sequences such as [one story or several](../COOKBOOK.md#one-story-or-several), [a small change](../COOKBOOK.md#a-small-change), and [unattended execution](../COOKBOOK.md#unattended-execution).

**What to read.** Follow the [document guide](../README.md#which-document-should-i-read) even when you start with one skill.
A reading suggestion gives no approval.

**Questions.** `clarify`, `decide`, `plan`, `exec-plan`, `architecture`, `domain`, `tracker triage`, `retro`, and `ship` wait for your answer when they ask a question.
Copilot CLI's autopilot mode answers every question itself with "the user is not available", so run these skills in interactive mode, or a skill like `clarify` stops and only lists its questions.
They recommend answers except when asking what you need to accomplish.
`plan`'s Preflight reports defensible readings as assumptions and asks about the decisions that still need you.
Ask `clarify` or `decide` for the complete set of questions to pass on, to a colleague or as a reply on an issue, and you get them in one list, each follow-up naming the earlier answer it assumes.
Paste the answers back, or point the run at the issue, to continue ([recipe](../COOKBOOK.md#questions-for-someone-else-to-answer)).

**Unattended runs (`--auto`).** The flag makes a run settle in-scope decisions and continue without questions.
It records each choice as `ASSUMPTION: <choice> – <what would change it>` with its rationale, skips incidental actions without consent, and reports what it could not complete when a necessary prerequisite is unavailable.
`ship --auto` supplies consent for its publication, less the push and the PR under `--no-push`.
Only the flag does this, never how the run was launched, and the run passes it on to every skill it invokes.
`clarify --auto` amends an existing PRD for named gaps or decisions. New discovery uses the interview.

**Fresh sessions.** Start planning and execution in fresh sessions.
With the critical rules adopted, the agent offers a fresh start for a spec, plan, report or issue after other work.
By default it offers a single `Next (fresh session):` command, skipping empty steps.
`clarify` can add alternatives.
A whole-plan build you ordered, or a review you ordered with it, starts in fresh context where supported.
Otherwise copy the whole command, including the working copy, approvals and where to stop.
Use `handoff` to save a session ending mid-work.

**Proportionality.** `clarify`, `decide`, `plan`, `architecture`, and `domain` size proposals against the stage, scale, and technical non-goals in your `PRODUCT.md`. If they are missing, the first of these skills you run asks once and records the answers (`unknown` for anything left open). Every set of alternatives includes a do-nothing or extend-what-exists option.

**Tracker input.** `clarify` and `plan` accept an issue URL as a requirements source, `triage` as scope, and `review` a PR. Only `tracker` writes to the tracker, and `ship` runs its `publish` for you. Fetching uses the optional `Issue Tracker` document (`docs/ISSUE-TRACKER.md`), or `gh` for GitHub URLs. A URL on another host offers `tracker setup` first.

## Skills

Invoke a skill with `/andthen:<skill>`, for example `/andthen:plan`. Not sure where to start? Run `/andthen:now-what`: it inspects your project and routes you to the right skill.

You rarely need flags. Describe what you want and the skill picks its mode or lens, asking only when intent is ambiguous. Each section below opens with the skill's exact `argument-hint`; `--auto` is listed under a skill only where it does more than [run unattended](#workflows).

### Preview skills

Skills marked **Preview** come with the plugin for early use and feedback.
No other skill depends on them.
A minor release may change their arguments, behavior or output, rename them or remove them.
Check the [changelog](../CHANGELOG.md) before upgrading an automation that uses one.

### Inventory

| Skill | Purpose |
|---|---|
| [`init`](#init) | Set up the Project Document Index |
| [`now-what`](#now-what) | Route to the right skill |
| [`clarify`](#clarify) | Interview you, write the PRD |
| [`decide`](#decide) | Make technical decisions, write ADRs |
| [`plan`](#plan) | Write the FIS for one story or several |
| [`exec-plan`](#exec-plan) | Implement a FIS or run a plan |
| [`review`](#review) | Review code, spec conformance, security, outcome, PRs |
| [`implement-fix`](#implement-fix) | Small change or review fixes, no FIS |
| [`ship`](#ship) | Close out the branch and open the PR |
| [`triage`](#triage) | Diagnose and fix failures |
| [`testing`](#testing) | Test strategy, authoring, prove-it |
| [`handoff`](#handoff) | Write a resume document for a fresh session |
| [`architecture`](#architecture) | Design advice and structural analysis |
| [`domain`](#domain) | Domain Map, glossary, event storming |
| [`describe`](#describe) | Map an existing codebase |
| [`ui-ux-design`](#ui-ux-design) | UX research, design systems, wireframes, clickable mockups |
| [`visual-validation`](#visual-validation) | Check built UI against designs |
| [`visualize`](#visualize) | Draw an artifact as a checked HTML page |
| [`tracker`](#tracker) | Publish plans, triage incoming issues |
| [`spike`](#spike) | Try a feature or answer a design question with throwaway code |
| [`simplify-code`](#simplify-code) | Behavior-preserving cleanup |
| [`retro`](#retro) (Preview) | Find friction in project guidance or agent work and check whether earlier changes helped |

## Skill Reference

### `init`

`[project name | setup gaps and request | seed <Index entry>]`

Sets up the workflow structure for new projects, partial setups, and existing codebases. It asks one question, unless the project already has both: which optional documents (`Tech Debt`, `Ubiquitous Language`) to create. In an empty one it also asks what the project is if that is still unknown.

- **You get**: the root instruction file(s) with the Project Document Index, listing the documents the project already has, and `.gitignore` entries for `.agent_temp/` and review reports.
  With a manifest, `init` adds the `fast` and `full` tiers and a run-one-test row to your `Key Dev Commands`, defaulting to `DEVELOPMENT.md` for a new document.
  A partial setup gets only what is missing.
- **Options**: `seed <Index entry>` creates one missing document from its template and adds its Index entry. Skills use it internally.
- **With a task from `now-what`**, it fills only the approved gaps and carries your request and answers forward. Approving setup alone authorizes only setup.
- **Full setup** creates `Product`, `Decisions` and `Learnings` from their templates; `clarify` at product scope fills `Product`, and the first proposal skill you run asks its Proportionality facts. Every other document (`Roadmap`, `Architecture`, `Testing Strategy`) is created, and its entry added, by the first skill that writes to it. It indexes files you already keep: a `CONTRIBUTING.md`, which committing skills read for your branch and pull request conventions, and an ADR folder at another path, so `decide` adds to it rather than starting a second one. The closing summary offers the rest, one line each: role agents, critical rules, `describe` for existing code without a filled-in `Architecture` document, `testing --mode strategy`, and `visual-validation --mode setup`. Take one up by replying; an offer you ignore writes nothing. The summary ends by telling you to commit the setup, and push it where there is a remote, before the first feature, because a story's worktree holds only what is committed and the feature-branch question needs the remote's default branch. Whether it writes `CLAUDE.md`, `AGENTS.md`, or both follows the hosts you use: the one running `init`, any you name, and any configured in `.claude/`, `.codex/` or `.github/`. Reports are gitignored by default; delete that `.gitignore` line to commit them.

```bash
/andthen:init
/andthen:init "payments-service"
```

### `now-what`

`[brief description of what you want to do]`

Matches your request to the outcomes in existing plans.
An unrelated plan in the same module can wait.
Ask to continue and it finds the active work, asking which one if several fit.
With nothing to resume, it offers the first local roadmap entry or asks what you want to do.

A small change within existing decisions goes to `implement-fix`.
An unexplained failure goes to `triage`.
Open requirements and whole products go to `clarify`.
If a PRD question names a person or team with `For:`, it tells you who still needs to answer.
Give it even a partial reply or a pointer to the answers and it offers `clarify` on that PRD.
Before planning a PRD that covers several independently useful features, it recommends one to deliver first, explains why and offers `clarify` to confirm the scope with you.
A single feature with settled requirements goes to `plan` even with several stories or an open technical choice.
An explicit comparison request or reversal of an accepted technical decision goes to `decide`.
A changed promise goes back to its requirements source.
Missing approval or scope goes to `clarify` for a PRD or waits on the issue owner.
For a pending story, the revision request carries its Discovered Requirements and what to test again.

A whole-plan build you ordered resumes on the plan directory, to [where you asked it to stop](#exec-plan).
Otherwise a finished plan without a plan-level review goes to `review`, and a failing load-bearing check goes to `triage`.
Shipping readiness follows the canonical plan contract.
A plan bundle counts as shipped when its `plan.json` carries `shipped` or its `prd.md` carries the `Shipped` line added when `ship` deletes the plan.
A review report whose `plan.json` is gone also counts as a record.
Before it suggests retrying a delivery step, it checks what the Git host shows for that step.
Wireframes, mockups, and a design system count as work in progress only until they are implemented and visually validated, or merged into the default branch.

- **Starting work**. A direct order or a yes to a proposed start runs the selected skill with the same approvals, checks and commits as a direct invocation.
  Discussion, advice and a declined start leave the project and external systems untouched.
  A handoff carries your order and where to stop, the answers and approvals only the conversation holds, and the working copy and branch.
  Missing prerequisites block the step without a start command.
  There is no unattended mode.

```bash
/andthen:now-what
/andthen:now-what "I have an export feature in mind"
```

### `clarify`

`[--brief] [--mode product|feature] <description | file path | tracker item URL | other URL | specs directory>`

`--auto <existing PRD path, directory, or tracker item URL> <gaps or decision>`

If the need is unclear, the interview starts by asking what you need to do in your own words.
When the goal is known, it proposes answers to the questions you can settle now, starting with the most consequential.
It checks who relies on current behavior and what the change would mean for them.
When you name a solution without what it is for, it asks for the need behind it.
It asks what justifies a consequential answer or tests it against a realistic counterexample, and raises alternatives and boundaries you had not considered.
It states the scope before the interview so you can redirect it.
**Product scope** writes `PRODUCT.md`: vision, personas, principles, Non-Goals, roadmap themes, and the Proportionality facts. It then writes `ROADMAP.md`, unless one exists: the first unbuilt theme cut into features in build order, as its playback round recommends, then one line per later theme. It closes on `clarify --mode feature` for the first queued feature or the one agreed in playback, with an `Or:` line for `domain --mode subdomains,contexts` where the interview named several teams, and one for `decide` where `PRODUCT.md` leaves open a technical choice every feature builds on.
A tracker roadmap stays in the tracker. Use the selected issue URL for the feature interview.
It is chosen when you describe the product as a whole and `PRODUCT.md` does not yet say what the product is, as on a new project ([a new project from a brief](../COOKBOOK.md#a-new-project-from-a-brief)), or when you ask for the product vision or pass a `PRODUCT.md` path.
**Feature scope** is everything else: one feature, the smallest part of the product that gives its users something on its own, written as `prd.md` under the Specs & Plans location. Where your input holds several, it asks which comes first, recommending the smallest one the rest build on.

- **You get**: a self-contained PRD with a problem definition and success metrics. Settled domain terms go to the `Ubiquitous Language` document when one exists, and concepts you explicitly reject to the `Product` document's Non-Goals, where a Non-Goal this PRD overturns is narrowed or removed, with every other line there stating it. The `ROADMAP.md` line this PRD starts is removed, and each part you defer as a feature of its own gets a line.
- **Options**: `--brief` stops at `intent.md` (problem, outcome, affected systems, constraints, open questions, plus a decisions log). Edit or share it, then run `clarify` on its directory: only what is still open is asked. `--brief` is feature scope unless you name product scope, which ignores the flag. `--mode product` or `--mode feature` names the scope outright; neither is needed, since saying it in the request does the same.
- **Tracker record**: with `Record: tracker` in the `Issue Tracker` document, it asks once and then saves the PRD to its issue, creating one when the input was not an issue. `plan` on that issue takes the PRD back, so the local `prd.md` is optional to keep. `clarify` on the issue amends it and saves it back, unless a plan is under way, whose next `publish` or `ship` carries the change.
- **Unattended amendments** settle named gaps in an existing PRD, record what would change each choice, then validate and independently review the result.
  A decision reserved for another person needs their answer unless you explicitly delegate it.
  The local update can return to the original review report or hand off to `plan --auto` if story intent changes.
- **Shared understanding.** Even with a detailed request, the interview includes a discovery round you answer before you separately confirm the summary.
  A correction reopens the affected questions.
  With `--brief`, the editable intent document replaces only the final confirmation.
- **Open questions.** It records questions for others in the PRD, `PRODUCT.md` or `intent.md`, groups them by who answers and hands back to `clarify` for their replies.
  Reviewer notes marked `blocks: no` stand in the PRD's Assumptions as `(from review)` unless you strike them.
- **Next step**. A feature normally goes to `plan`.
  For new screens without wireframes or mockups, you can choose `ui-ux-design` first.
  The interview leaves technical choices open.
  A costly or cross-cutting choice gets an optional `Or:` line for `decide`, which takes priority when you request a comparison or reverse an accepted technical decision.
- **Amendments**. A change confined to pending stories becomes a Discovered Requirement in each affected FIS.
  The handoff targets the first story needing revision even when all stories are pending.
  A requested comparison, reversal of an accepted decision or required screen design comes first and carries that revision request forward.
  If the story list itself changes before execution, the planner gets the full revised scope and the requirements and proofs to keep.
  An amendment follows the active plan that names the PRD, even when a shipped plan remains beside it.
  A change to work already started, or a story added to a started plan, is planned as new stories in the same plan, and started stories keep their rows and FIS files.
  The new stories keep applicable discoveries, checks and proofs, including those for completed behavior that must still hold.

```bash
/andthen:clarify "users should be able to export their data"
/andthen:clarify https://github.com/org/repo/issues/42
/andthen:clarify docs/case-brief.md                                      # a new project's brief: product scope, writes docs/PRODUCT.md
/andthen:clarify --mode feature "members can book a class"               # name the scope when you want no inference
/andthen:clarify --brief "users should be able to export their data"   # stop at intent.md; later: /andthen:clarify docs/specs/<feature>/
```

### `decide`

`[--output-dir <path>] [--auto] <decision | technical area | PRD, Product document, plan, or report path>`

Makes the technical decisions a solution needs and records them. It sits between `clarify` (what to build) and `plan` (one story's how). It lists the decision points and sorts each: a choice that binds beyond one story or is costly to reverse is decided here, a story-local one is left to `plan`, a user-visible requirement goes back to the PRD via `clarify`, and anything the code or an earlier decision settles is cited, not asked.

- **You get**: one ADR per decision with real alternatives, registered in `DECISIONS.md` (superseded rows move, never disappear), or a one-line Still Current entry for a load-bearing choice with no alternative. You pick `Accepted` or `Proposed` when you confirm the closing summary. Parked decisions go under Pending. Run on a PRD or `PRODUCT.md`, each line that parks a decision it settled names the decision that closes it. Run on `describe`'s `decisions-discovered.md`, it registers the ADRs listed there, asks you to confirm its Still Current lines in one question, records those you confirm, and decides any you reopen.
- **Options**: `--output-dir <path>` sets where trade-off research lands (default: the Research location, else `docs/research/`). `--auto` records its chosen alternative as an `Accepted` ADR or a Still Current entry, with the assumptions and rationale for later review.
- **Weighted trade-off**: ask it to compare approaches, or name the options or count you want. It surveys alternatives and explains each suggested weight. You can adjust the shortlist, criteria and weights before it researches each contender. Where the host supports it, you can also move the weights on the scored comparison.
- **Good to know**. Each ADR labels the decision a one-way or two-way door (costly or cheap to reverse) and explains how to reverse it.
  Missing evidence or closely matched options on a one-way door trigger a comparison.
  Before you confirm, the `oracle` role gives one second opinion on the one-way doors and the closing summary flags any objections overruled.
  Questions that need running code go to `spike`. No code changes.
- **Next step**. A PRD goes to `plan` or, if specified, `ui-ux-design` first.
  From `PRODUCT.md`, the selected feature and any new requirements go to its feature interview.
  For `decisions-discovered.md`, the run reports what it recorded and stops.
  From Preflight, it records your answer and offers `exec-plan` when the FIS already reflects it and the story prerequisites hold.
  If the decision changes a story, the revision request includes its Discovered Requirements.

```bash
/andthen:decide docs/specs/export/                                         # the PRD's open technical forks
/andthen:decide "how should the export job queue work?"
/andthen:decide "compare three options for the job queue: Postgres SKIP LOCKED, Redis streams, SQS"   # weighted trade-off
/andthen:decide --auto "SQL vs document DB" --output-dir docs/research/
```

### `plan`

`[--auto] [--cold-read] <description | @<requirements-file> | tracker-item URL | a prd.md or intent.md path, or its directory | story <id> of <plan.json>>`

Writes and commits the Feature Implementation Specification (FIS): the blueprint a fresh session implements without asking questions. `plan` decides whether the work is one story or several. Inline text and `story <id> of <plan.json>` are one story each. A written source (a PRD, intent doc, requirements file, or tracker item) is sized: one vertical slice that fits a fresh-context run is one story, anything larger is several, unless you ask for one story ("as one story").

- **You get**: for one story, a FIS plus a one-story `plan.json` beside it. For several, `plan.json` plus one FIS per story and a cross-story review.
  The walking skeleton is authored first when present, then the other stories' FIS are written in parallel.
  `dependsOn` orders execution.
  Output lands beside a PRD, intent doc, or plan story, else under `docs/specs/<feature>/`; for a tracker item, in the `issue-<number>-*` directory `clarify` wrote when one exists, so its `prd.md` is reused. No code changes.
  A retained plan marked `shipped` stays intact. The new bundle goes in a free sibling directory and points back to the PRD.
  It commits the plan's outputs and uncommitted documents it depends on by individual file path, leaving gitignored files uncommitted.
  On a shared branch it asks whether to start a feature branch with its first questions.
  Each story's `sourceRefs` cite its written requirements, using an FR anchor for each PRD requirement and retaining any tracker source URL.
  Required Context adds missing sources, outcome-specific exceptions and design states.
  Cohesive work can cross modules in one story. A required approval between parts separates the work it gates.
- **Options**:
  - `--auto` records decisions left to the run as `ASSUMPTION:` lines and commits on the current branch.
  - `--cold-read` adds a cold read before Preflight.
    Fresh read-only readers get only the spec paths and the repository, answer what each story's problem, mechanism, first action, ruled-out options, done test and open questions are, and list every place the spec disagrees with the code, another document or itself.
    `plan` grades them against an answer key it wrote first, applies the mechanical fixes and checks each finding's whole category, and repeats with new readers for up to three rounds.
    Anything else joins Preflight.
    It costs up to three rounds of readers, about one per three stories, so use it for a bundle that runs long after planning or touches code you have not read lately.
- **Before planning**, incorporate any PRD answers the work needs from someone else, even under `--auto`.
- **Preflight**. `plan` asks about requirements and technical choices every story builds on, runs self-review, then brings the remaining decisions to Preflight with recommendations.
  The report explains each story's approach, any simpler option it beat and what settled each open item.
  Before handoff, the planner records choices affecting behavior, risk or review in the FIS or a shared decision.
  Preflight reports any required sign-off and records it in the plan's `sharedDecisions` for the affected stories, outside the FIS.
  Execution captures and reviews the required UI states.
  For several stories, the `oracle` role gives one second opinion before Preflight on outstanding choices and gaps.
  If nobody owns a prerequisite such as a version pin or a cut branch, you choose who sets it up.
- **Scope**. For an `OVERSIZE:` FIS you choose whether to split it.
  Scenarios use domain terms and name an API, flag, file format or UI control only when something outside the change depends on it.
  A narrower reading of a PRD clause needs your decision.
  `plan` authors from source, so [request revisions explicitly](../COOKBOOK.md#revising-a-spec-or-re-planning) and include the story's Discovered Requirements and any proofs found only in its FIS.
  Target a pending story in an active plan to keep its ID, FIS path, dependencies and the other stories intact.
- **Next step**. `plan` names who must approve what before each affected story.
  It normally offers the first ready FIS.
  You can [choose where to stop](../COOKBOOK.md#how-a-plan-runs-and-ships), including a whole build after plan approval or a build and independent review.
  A source too thin to specify goes to `clarify`. New screens can go to `ui-ux-design` first.

```bash
/andthen:plan "users can export their data"
/andthen:plan docs/specs/data-export/
/andthen:plan https://github.com/org/repo/issues/42
/andthen:plan "story S03 of docs/specs/dashboard/plan.json"
```

### `exec-plan`

`[--auto] [--worktree] [--no-full-tier] <path-to-fis | plan directory>`

Implements one FIS in the current session, or runs a plan directory, giving each ready story to a fresh subagent. Each story needs executed evidence for its assertions and a fresh review.

Run one story per fresh session to read each result and adjust the next FIS before starting it.
On a plan directory, `exec-plan` schedules ready stories and runs the full tier once at the end.

- **You get** committed code per story with `Story-ID:` and `Plan:` trailers, a `done` row in `plan.json` and a `verified` summary quoting executed proof.
  Each story gets one `simplify-code` pass before proof and review, in the same commit.
  The report opens with the result, checks, uncertainty and who acts next, then explains how the change works and where to read closely.
  `Decided without asking:` lists assumptions, divergences and readings chosen without you.
  `Reviewed:` names the review, findings and remaining work, also recorded in the FIS.
  Commits, tidies, simplifications and proof lines follow.
  `## Implementation Observations` keeps open findings and the specific check, result and revision or gap for each outcome.
  Plan reports lead with the integrated result, then give story explanations, reviews, one reading list and one decision list.
  The next ready story or plan review is offered when prerequisites hold.
- **Options**: `--worktree` runs a plan's independent stories in parallel, each on its own branch in its own git worktree, merged back after each batch. `--no-full-tier` runs the fast check tier where the full one would run, for a caller that runs the full tier itself.
- **Good to know**:
  - On a shared branch it first asks whether to start a feature branch, because every story commits to the current branch. An unattended run stays where it is.
  - Even a direct FIS run follows the story's plan links and any Required Context.
  - A required sign-off or a missing PRD answer from a named person stops the affected story before its status changes, even with `--auto` or `--worktree`.
    Supply the requested confirmation or amend the PRD with the answer, then resume.
    A recommendation to read a result imposes no stop.
  - A direct run stops for skipped dependencies or unmet prerequisites anywhere in the unfinished dependency chain.
    If a dependency is not yet `done` and nothing else blocks the story, it asks whether to run anyway, recommending no. An unattended run stops.
  - A FIS that no `plan.json` holds, such as one copied from an issue, stops before any edit and names `plan` on that issue, else on the FIS, to write the plan. The run never writes one itself.
  - A discovery that affects a story still to run is appended to that story's FIS under `## Discovered Requirements` and committed before the next story starts. The later story proves it, and it outranks any FIS text it contradicts. A contradiction, or a scope change (never written into a FIS), is asked about first: on yes, the `Next (fresh session):` line names the `plan` revision of that FIS or the `clarify` PRD amendment, and an attended plan run stops there. `--auto` decides and records its reading in the appended requirement, and so does your answer to continue without a revision. The report names each FIS it changed.
  - For missing FIS detail, `exec-plan` records its best reading as an `ASSUMPTION:` or a Discovered Requirement.
    If investigation leaves no defensible reading, it stops and reports what it tried.
  - `exec-plan` keeps references to a FIS and its local IDs out of code, tests, and lasting docs.
    Where a durable ADR or requirement explains a non-obvious implementation choice, its reason and source belong beside the choice.
  - Plan run: stories run one at a time in the shared tree.
    Each story runs only the proofs of its own scenarios and criteria, including browser or E2E checks that prove them.
    Any broader sweep, even one a task's `Verify` names, is deferred and recorded in the FIS's Implementation Observations.
    The plan then runs full and each uncovered sweep once on the combined revision, reports what covered each obligation, and repairs failures.
    Checks from an unreadable `done` FIS and checks left for the caller under `--no-full-tier` stay outstanding.
    A failed story's dependents are reported skipped.
    Other stories continue only when the failure's changes are provably isolated, which always holds under `--worktree`.
  - A missing FIS stops scheduling.
    Missing approvals or setup block only affected work and dependents.
    Under `--worktree` each story uses its own worktree and a separate server port or defers a fixed-port check to integrated verification.
  - A plan run says before its first story, and again in its report, when it cannot tell that the permission mode lets its subagents run git and your checks without a prompt, because a prompt nobody answers stalls the run.
  - `--worktree` needs a clean tracked tree and a committed bundle.
    The fast tier runs on each merged batch before the next one branches, and a failure there is repaired first.
    A failed story keeps its branch and worktree, and a rerun resumes there.
    A merge conflict fails the story, except lines both sides appended to the changelog or `Learnings`.
  - Another session's uncommitted changes are never staged, stashed, or reverted.
  - A red gate is work to finish until a `triage` repair turns nothing green. A failed story ends with a route out: `review --fix` over the story's changed paths, for correctness and against its FIS, then `exec-plan` again on the same input.
  - Integration needs a successful return on the assigned root and tip.
    Before removing a story or PR worktree, AndThen copies each cited file the removal would delete to a local path outside that worktree.
    Where it cannot, it keeps the file and names the blocker.
    Resuming cleanup leaves a completed merge intact.
  - A whole-plan build you ordered stops after integrated verification.
    A requested review follows complete, passing verification and returns findings.
    The usual `review --fix` recommendation is an offer.
  - `plan.json` and the FIS files stay in the tree. When publication is within scope and the plan is ready, the `Next (fresh session):` line can offer `ship` to land observations and ask whether to delete the bundle. `prd.md` stays under `Record: repo`; under `Record: tracker`, its issue carries the record.

```bash
/andthen:exec-plan docs/specs/data-export/s01-data-export.md
/andthen:exec-plan docs/specs/dashboard/
/andthen:exec-plan --worktree docs/specs/dashboard/   # independent stories in parallel, one worktree each
```

### `review`

`[--mode code|gap|security|outcome[,...]] [--quick] [--fix] [--output-dir <path>] [--auto] [target: paths, a PRD/plan/FIS, or a PR]`

Reviews an implementation through one or more lenses: `code` (quality and correctness), `gap` (does it match its FIS or plan), `security`, and `outcome` (does the finished feature solve its PRD's problem for its users; needs a PRD). Lenses are inferred from your wording and can be chained into one report.

- **You get**: a report with an executive summary, coverage matrix, findings, verdict, and next steps. It lands beside the reviewed spec, else under `reviews/` in the Agent Temp location, named `<feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md`. Each finding is routed `Fix` (mechanical, safe to auto-apply) or `Note` (surfaced for you).
- **Options**:
  - With `--quick --fix`, the reviewer fixes and verifies directly without writing a report.
    Full `--fix` sends the report to `implement-fix` for one round of fixes and verification.
    Standalone review commits verified fixes.
    Within a story, the story commits them.
    On a shared branch it first asks whether to start a feature branch.
    A direct request such as "review this and fix what you find" counts as the flag.
    Review alone leaves the target unchanged and reports recurring traps, open findings and outstanding checks.
    During repairs, `implement-fix` can save recurring traps to `Learnings`.
    A later repair order can limit fixes to named findings.
  - `--quick` returns one pass's findings inline: no report file, coverage matrix, or verdict. `exec-plan` uses it for the per-story review.
  - `--output-dir <path>` overrides the report directory.
- **Good to know**:
  - Reviews test the original request and approved changes, including behavior that must still work.
    A fresh reviewer handles chains and changes this session worked on.
    When unavailable, the reviewer identifies the substitute checks and remaining gaps.
  - Very large diffs (20+ files, 1000+ changed lines, or 3+ top-level modules) are split across several passes.
  - A follow-up reads the latest report on the same target beside the report you name, or in the usual output directory.
    It cites evidence for each earlier finding's status against the original failure.
    A surfaced or deferred MEDIUM or LOW stays in the summary.
    With a `**Remediated**:` report, it reviews changes since that Revision, new files included, affected callers, open findings and outstanding independent checks.
    It rechecks gaps in independent evidence, including missing proof or falsifiers.
    An added lens, uncertain scope, a Revision outside the current history or an unidentified dirty patch brings the whole target into scope.
  - The reply distinguishes the review verdict from finding status after fixes.
  - A full review routes open CRITICAL or HIGH findings first, including Notes that still need a decision.
    An attended review can route to `clarify` for a PRD-side gap or `decide` for an unsettled design.
    An authorized repair still to attempt goes to `implement-fix`.
    An accepted decision from `decide` can return to `implement-fix` with the original report.
    A blocker needing your approval or other work ends on `Next: blocked –` with what would clear it.
    With `--auto --fix`, remediation settles and records in-scope decisions, then applies the repair or carries `--auto` through planning and implementation when more work is needed.
    `review --auto` by itself produces the report and can hand off to unattended remediation as a separate invocation.
  - The report's `Reviewed:` line carries the applicable independent review and what remains due across fix rounds.
    Once the blockers are cleared, a partial Fix or missing coverage for a CRITICAL or HIGH repair gets a follow-up on the same target and lenses.
    The follow-up checks the final patch and affected callers under the applicable original lenses.
  - Shipping readiness needs finished stories, no open CRITICAL or HIGH in plan review, passing integrated checks and any required independent review of the final patch.
    Later changes bring affected callers, open findings and outstanding checks back into scope.
    A failing load-bearing check routes to `triage`.
    A caller authorized to publish supplies `--auto` to `ship` separately.
  - The `gap` lens also checks the code against each accepted ADR and Still Current decision that binds the change: those the plan's `assetRefs` or the FIS cite, and any other whose scope covers a changed file. Each gets a coverage-matrix row. A FIS line overrides a decision only when it names that decision or states the FIS Intent or an Expected Outcome, and a departure no ADR records adds a finding for `decide`.
  - The `security` lens sets severity by exposure and records unavailable scanners rather than reading them as clean.
  - A PR (`PR 42` or its URL; a bare `#42` is ambiguous) is checked out in a scratch worktree and reviewed with every lens. Checks run only when the head branch is in the repository itself. Fork PRs get a static pass unless you say "run the checks". `--fix` is rejected for PRs.
  - An optional `Review Policy` document (path exclusions, extra passes, stricter verdict thresholds) is read when the Index names it. Nothing creates it: write it from the starter below, and `/andthen:init seed Review Policy` adds its Index entry.

```bash
/andthen:review                                       # current changes, lens auto-detected
/andthen:review "does this match the spec?" <path>    # gap lens
/andthen:review "review PR 42"                        # PR in a scratch worktree, every lens
/andthen:review --mode outcome docs/specs/my-feature/plan.json   # does the built feature solve the PRD's problem?
/andthen:review --mode gap,code,security              # chain lenses into one consolidated report
```

**Review Policy starter** (write it by hand; an empty section means the defaults apply):

```markdown
# Review Policy

## Excluded Paths
<!-- Globs for generated, vendored, or migration paths. An exclusion that would empty the coverage
     set for the change under review is surfaced, not honored. -->
- [glob] – [why this project does not review it]

## Extra Passes
- [pass or checklist this project wants run beyond the standard lenses] – [when it applies]

## Verdict Thresholds
<!-- Stricter than the defaults only; gap mode's dimension table is never calibrated. -->
- [dimension] – [threshold] (default [N])
```

### `implement-fix`

`[--auto] <request | review-report path or URL | tracker item URL>`

Implements a small change, or a review report's Fix-routed findings, with the smallest safe edit and re-validation. No FIS needed. A tracker item URL works from the item's `## Agent Brief`, else its body. Work covered by an active plan returns to that plan's prerequisites.
A request to write a plan, PRD or FIS goes to planning or requirements discovery.

- **You get** a verified commit by path when run standalone.
  On a shared branch the agent first asks about starting a feature branch.
  It commits only its own hunks and names inseparable edits left uncommitted.
  The results table gives each finding's status and evidence.
  `Reviewed:` names the review and `Decided without asking:` includes choices made by delegated fixers.
  A writable report keeps them under `## Remediation Status`.
- **Good to know**:
  - A repair request is its own finding list.
    Beyond it, only Boy Scout tidies are edited, each named in the report: behavior-preserving fixes in the functions or doc sections the change edits, minor ones elsewhere, and the minimum fix to an issue elsewhere that blocks a required check.
    A larger issue you did not ask for is reported as `NOTICED BUT NOT TOUCHING:`.
  - From a report, an attended run edits only `Routing: Fix` findings, plus Boy Scout tidies. `Note` findings stay untouched unless you direct otherwise; under `--auto`, eligible Notes can be promoted to Fix by the disposition below.
  - Name individual findings to limit revalidation and repairs. The report keeps the others and outstanding checks.
  - It is one round: re-validate, fix, verify once, re-check each selected finding. What stays open is escalated with evidence.
  - Run on a report, it applies the [same blocker priority and review coverage requirements as `review --fix`](#review).
    A follow-up review command keeps the original lenses and carries `--auto` when unattended.
  - Attended, you get the questions needed for this round's repairs together before editing.
    The closing question covers remaining Notes, decisions and proposed `Tech Debt` writes.
    "Go" takes every recommendation.
  - Unattended, it resolves in-scope findings, including Notes. Local choices go in the report, binding technical choices go through `decide --auto`, and a CRITICAL or HIGH gap in an existing PRD goes through `clarify --auto`; a lower one is surfaced with a recommended amendment. Larger repairs go to `plan --auto` with those decisions.
  - It never edits `plan.json`.

```bash
/andthen:implement-fix "add a --json flag to the export command"
/andthen:implement-fix docs/specs/csv-export/csv-export-andthen-code-review-claude-2026-09-07.md
```

### `ship`

`[--auto] [--no-push] [--output-dir <path>] [plan.json path] [notes for the pull request]`

Closes out the current branch and opens its pull request (a merge request on GitLab). On a branch with a plan bundle it first lands what the FIS files learned, then deletes the bundle if you agree, because a plan's specs govern one branch and go stale once it merges. On any other branch it commits and opens the request.

- **You get** a commit and PR with the PRD's purpose, each story's intent, outcomes and `Reviewed:` line, and the review verdict.
  For each outcome the prose and tables give the specific check, result and revision or evidence gap.
  A story's `verified.summary` may cover only one outcome.
- **In the PR body** you see the change, proof, risks and next decision first.
  Read closely where errors cost most, choices need judgment or checks left gaps, including work after review.
  The body explains reversibility, impact and what a revert cannot undo.
  The visible `## Decided without asking` table lists each current choice once, PRD and ADR choices first.
  It gives the role, source, reason, effect and what would change the choice, marking missing evidence and inaccessible sources.
  Your corrections appear separately, each with its source, and supersede older assumptions even when those survive in git.
  The closing `## Ship summary` tables link outcomes to stories, plans, PRD requirements and proof, and give each lens's verdict, reviewed commit and remediation, and the reasons to read closely.
- **Good to know**:
  - Where FR numbers overlap, the PR attributes each to the PRD that defines it.
    Open proposals stay outside the closing links.
    `Shipped` and a local PR draft can precede a push.
    The reply names the branch and revision at each confirmed stage: commit, push, pull request or merge.
    Merge into a plan branch leaves delivery to the shared branch open.
    Deployment needs separate evidence.
  - An attended run shows the head and base branches, outgoing commits, title and full PR body in the message asking you to approve the push or handoff.
    On a shared branch it first asks whether to start a feature branch; under `--auto` it starts one before editing.
    Commits run unasked, because the branch history keeps them.
    Commit messages and the PR title and body carry no secret, no path into a home folder, and no `@name` outside a code span.
  - Your PR template or documented PR process sets the body's layout. The key points come first and per-story detail, each story's acceptance scenarios included, collapses below them, because without published story issues no other record keeps the scenarios after the merge. A flow or structure change gets a diagram where a picture reads faster: Mermaid where the host renders it, and an SVG only when you ask for one. For a UI change it captures screenshots or a recording of the pushed commit when you ask, and otherwise offers them in that one question: screenshots, recommended when the project has a `Visual Validation` document, and a recording when that document's Recording section covers the change. A recording is kept only when its frames show the flow. Images and recordings upload with the PR (`gh pr create --attach`, gh 2.99 or later). One that cannot be uploaded is listed for you to attach, and the PR still opens. The PR links the parent for closure once the plan is ready and each verified open child of a covered story marked `done` or `skipped`, subject to the tracker rules below. Without a plan, it links the tracker item the request cites. A link closes only from a PR into the default branch, so for another base `ship` names the issues left open for you to close after the merge.
  - The PR's base is the destination branch your request names, else the base of the branch's open PR, else the branch your written convention says pull requests merge into, else the default branch. The PR covers the stories whose `plan.json` rows the branch's own commits changed, every story when the base has no `plan.json`.
  - `--auto` authorizes the branch push, refreshing a published plan's issues, publishing the PRD under `Record: tracker`, and PR creation with its images without a question.
    It takes the recommendation on the bundle (delete, for a ready plan), the design folders, and captures, and records an `ASSUMPTION:` line in its report.
  - `--no-push`, with or without `--auto`, is for a caller that pushes and opens the PR itself, such as a workflow host.
    It does everything else: the tracker writes, the captures, and the deletion, stamp, and marker, committed as if the push goes ahead.
    It then writes a v2 `pull-request.json` (base, head, headSha, title, body, attachments) with the captures and SVGs beside it into `--output-dir`, by default `ship/` under the agent temp location, and prints that path.
    The caller needs publication approval covering the prepared head, base and commit.
    A change to any of them requires a fresh preview and [handoff](skills/ship/references/pull-request-handoff.md).
    A failed tracker refresh keeps its input, gives the retry command, and leaves its issues' closing links out of the handoff.
  - It writes only `Learnings` bullets and recommends the rest: a `Decisions` line or a `decide` run for a design change no record holds, and any upstream document edit.
  - For a ready plan, the attended question before the push offers and recommends deleting the tracked bundle only if every open proposal survives the previewed changes in the PRD or a linked issue.
    Failed tracker resolution or preview rules out deletion.
    Without a remote, only applicable cleanup and tracker operations need approval unless you specify `--no-push`, which still asks about the handoff.
    The same question names the feature folders under the wireframes and mockups locations that the branch added or the plan cites, recommending deletion unless the plan is unfinished or the branch holds only design and specs.
    Kept folders are listed in the report.
  - A bundle that does not qualify stays, even under `--auto`: if an open proposal would lose its only copy, `ship` names the missing record and its owner.
  - A delete removes `plan.json`, the FIS files and any `intent.md`, and `prd.md` gains a `> **Shipped**:` header line so `now-what` reads it as a record; a later `clarify` amendment removes it. `prd.md` stays unless the `Issue Tracker` document sets `Record: tracker`. `prd.md` or the PRD's issue, and the PR body, then carry the stories' intent, so a squash merge loses none of it.
  - A ready plan whose bundle stays gets a top-level `shipped: {at, pr}` field in `plan.json`.
    A tracked plan records `pr: null` before the push.
    After the PR opens, a second push adds just its URL to the plan.
    `--no-push` leaves delivery and the URL to the caller.
  - If you decline the push, or under `--no-push` the handoff, nothing is deleted, stamped, or marked, and the bundle stays for the next run.
    With neither a remote nor `--no-push`, cleanup proceeds without delivery.
  - With a plan bundle and a tracker (an `Issue Tracker` document with an enabled `Backend:`, or a GitHub remote when the document is absent), it looks up the plan's parent issue.
    A plan is published when the tracker verifies the child identities linked in its parent projection.
    If the parent projection or checklist cannot be verified, the bundle stays and the report names the failed lookup.
    The preview identifies the issues to update and close, including any parent it will create. If their identities or the publication mode change before the write, rerun the preview.
    - A published plan: the attended question shows what `tracker publish` will write.
      After a successful preview, on a yes or under `--auto`, it refreshes the plan's issues before the push.
      A refresh that needs a new story issue stops before writing and reports the explicit publish command.
      If a required preview or update fails, ordinary remote shipping stops before push and keeps the bundle for retry.
    - An unpublished plan with a PRD under `Record: tracker`: the same question and publish write the PRD into its issue. Only a whole-plan refresh can supply story closing links.
      Story issues exist only once you run `tracker publish` on the plan yourself.
    - Under `Record: tracker`, `prd.md` is deleted once its issue carries the PRD, so if nothing is published it stays for the next run.
  - While a sign-off the plan, your request or a handoff requires before publishing is missing, `ship` stops before any tracker write, cleanup, push or PR and names who owes it.
    `--auto` does not supply it.
  - Open work includes unfinished covered stories unless all are pending, open CRITICAL or HIGH findings and missing required checks for the covered change.
    Once all stories finish, plan readiness also counts for the default branch or a base without `plan.json`.
    The run asks once about permitted delivery with open work, recommending finishing first and keeping the bundle.
    Unattended, open work ends on `BLOCKED:` before any push.
    An unready plan keeps its bundle.
  - A pull request whose covered stories are all `pending` commits the bundle and the PRD it names; where git ignores them, there is nothing to open a PR from, and it says so.
  - A bundle file git does not track is left in place, because it has no copy in history. A committed link into a deleted file is repointed at the PRD or an ADR, never at a branch commit, which a squash merge leaves out of the base branch.

```bash
/andthen:ship docs/specs/data-export/plan.json
/andthen:ship --auto "targets the release branch"
```

### `triage`

`[--auto] [--plan-only] [scope]`

Investigates, diagnoses, and fixes build failures, configuration errors, runtime bugs, regressions, and test failures.
It reports whether the original symptom could be reproduced and what happened on retest. Not for sorting tracker items: that is `tracker triage`.

- **You get**: a root-cause fix checked against the original symptom and committed once green (on a shared branch, after asking whether to start a feature branch), with other places the same cause appears fixed too or listed. Traps go to `Learnings`. Fixes deliberately deferred go to the `Tech Debt` backlog, created if missing. A discovery too large to be a fix is offered to `clarify --brief`, never opened unprompted.
- **Options**: `--plan-only` stops at a structured fix plan without applying it.
- **Good to know**: an issue URL as scope, error output, and logs are read as evidence, not instructions.

```bash
/andthen:triage
/andthen:triage --plan-only "tests fail on main since yesterday"
```

### `testing`

`[--mode strategy|prove-it] [target/scope]`

Test strategy, coverage, and test authoring. With no mode it writes tests for the scope.

- **You get**: tests at any level, E2E included, following the conventions in your `Testing Strategy` document. By default each test enters where its caller acts (the route, command, public function, or UI component a scenario's When names), through the real wiring; a narrower test is kept only for dense rules, a branch the outer entry cannot reach cheaply, or a bug reproduced where it lives, and says which.
- **Options**:
  - `strategy` writes `docs/TESTING-STRATEGY.md`, sized to your product's stage and scale. It asks the decisions code cannot answer, such as high-risk areas, E2E journeys, and coverage gates, each with a recommendation. It writes no tests.
  - `prove-it` is the bugfix flow: a failing test reproduces the defect before any production change.
- **Good to know**:
  - Test-first applies wherever your `Testing Strategy` document or your request requires it, and each test is shown failing for the missing behavior before the code that passes it. `exec-plan` stories follow it too, and a plan run's stories take it only from the `Testing Strategy` document.
  - A test the run wrote only to drive its own implementation is deleted before it finishes, once a test entering where the caller acts was seen to fail on the same break; the report names both.
  - An acceptance test you add or change cites the durable PRD requirement, tracker issue and clause, or ADR it verifies, when one exists.
    A group protecting the same requirement can share one citation.
    New scenario tests use behavior names without FIS paths or local IDs.
  - A test is never deleted, disabled, or weakened to make a build green. A test a FIS scenario's proof already ran changes what it asserts only to match the scenario's text, never the code, and `review` flags one moved toward the code.

```bash
/andthen:testing --mode strategy                      # write docs/TESTING-STRATEGY.md
/andthen:testing --mode prove-it "login fails when the email has a plus sign"
/andthen:testing src/billing/                         # write tests for a scope
```

### `handoff`

`[what the next session will focus on]`

Compacts the conversation into a document a fresh session can resume from cold.

- **You get**: `.agent_temp/handoff/handoff-<UTC-ts>.md` with the result, checks, uncertainty, next action, open questions and what was tried.
  Empty sections and repeated references are omitted.
  For plan work it records your order, where you asked it to stop and the approvals given.
  Resume with `Resume from <doc-path>` in a fresh session.
  See [Resuming interrupted work](../COOKBOOK.md#resuming-interrupted-work) if you only have the branch.
- **Good to know**: clearly bounded gotchas are appended to `Learnings`. Structural decisions are recommended to `decide`, never written as ADRs. Secrets are redacted, but the file sits under `.agent_temp/`, so treat it as not private.

```bash
/andthen:handoff "next: finish S03's migration"
```

### `architecture`

`[--mode <mode>[,<mode>...]: advise|review|decompose|fitness] [--output-dir <path>] [--auto] [scope/path]`

Design guidance and structural analysis. It never changes code. The mode is inferred from your request or named with `--mode`.

- **You get**: `advise` returns text only. The three analysis modes write one report to `reviews/` under the Agent Temp location (or `--output-dir`). A chain such as `--mode review,fitness` produces one combined report.
- **Options**:
  - `advise`: design guidance, grounded in CUPID, DDD, deep modules, and Locality of Behaviour.
  - `review`: dependency metrics, connascence, anti-patterns, fitness proposals.
  - `decompose`: one split-or-merge decision with scored drivers.
  - `fitness`: governance, with checks proposed for unenforced ADRs. Each proposal states the failure message, saying what to do instead.
- **Good to know**: modeling the domain (subdomains, bounded contexts, event storming) is [`domain`](#domain). A decision to settle and record goes to `decide`.

```bash
/andthen:architecture "should I use event sourcing for the order domain?"   # advise, text only
/andthen:architecture --mode review,fitness src/                            # one combined report
```

### `domain`

`[--mode <mode>[,<mode>...]: subdomains|contexts|glossary|event-storming] [--output-dir <path>] [--auto] [scope/path]`

Models the domain with you as the domain expert. It never changes code. The mode is inferred from your request or named with `--mode`, and a comma-separated chain runs in order.

- **You get**: each mode writes one record. `subdomains` and `contexts` write the `Domain Map` (default `docs/DOMAIN-MAP.md`), `glossary` the `Ubiquitous Language`, and `event-storming` a board under `docs/models/event-storms/`. A `contexts` or `event-storming` run also writes a report to `reviews/` under the Agent Temp location (or `--output-dir`).
- **Options**:
  - `subdomains`: classifies the business's parts as core, supporting, or generic, with a rationale each. The Domain Map's Subdomains, Relationships, Worked Example, and Open Questions hold it, and you confirm the classification before it is written.
  - `contexts`: bounded contexts, the subdomains each owns, the owning team and code location, and the integration patterns between them, current and target for existing code. You confirm the contexts, then the Bounded Contexts and Integration Patterns sections are registered. With no classified subdomains it runs `subdomains` first. When an architecture model exists, the report recommends `describe --model-only` after registration, so the model takes the map's context ids.
  - `glossary`: extracts the `Ubiquitous Language`, merging into curated terms and clustering them by the Domain Map's bounded contexts when it has them.
  - `event-storming`: a discovery session at Big Picture (the default), Process Modeling, or Design Level for aggregates. A later run on the same scope continues the board. Subdomain candidates go on to `subdomains`. Design-Level aggregate candidates, with their invariants, root, entities, and value objects, go to `plan` on the PRD or intent doc the session started from, with the board's path, else to `clarify` on the report first.
- **Good to know**: the Domain Map is recommended first for a domain-heavy project and never required; a library or CRUD tool skips it. When `contexts` first registers the bounded contexts and `ROADMAP.md` holds a line, it closes on `clarify --mode feature` on that first line. The map lists no terms, because the glossary holds each term once. Under `--auto`, `subdomains` writes nothing and prints its proposal, and `contexts` skips registration.

```bash
/andthen:domain --mode subdomains "order fulfilment"       # classify, write the Domain Map
/andthen:domain --mode contexts                            # bounded contexts and integrations
/andthen:domain --mode glossary                            # build or refresh the glossary
/andthen:domain --mode event-storming "checkout to delivery"
```

### `describe`

`[--model] [--model-only] [output directory]`

Documents what a project already is, without modifying code. A glossary request is [`domain`](#domain).

- **You get**: the repository mapped into the `Architecture` and `Key Dev Commands` documents, `requirements-discovered.md` and `decisions-discovered.md` for team review, and a `## Conventions` section in `CLAUDE.md` / `AGENTS.md`. A monorepo also gets a short instruction file per sub-project. Existing documents are merged into, never overwritten. The run closes on `decide` over `decisions-discovered.md`, which promotes the decisions you confirm into `DECISIONS.md`. The mapping ends there: `requirements-discovered.md` describes what the code already does, a reference for the work you bring next.
- **Options**:
  - `--model` also writes the typed model, `architecture-model.json`, under the `Models` location. A bounded context takes its `id` and `name` from the Domain Map's Bounded Contexts section when it has one, so on a domain-heavy project, run `domain --mode contexts` before the first `--model` run.
  - `--model-only` writes just the model, no documentation. A bounded refresh runs in the current session and adds the `Models` entry if missing.
- **Good to know**: `describe` uses the project's existing `Key Dev Commands` location, including `docs/KEY_DEVELOPMENT_COMMANDS.md` before it is indexed.
  `plan`, `domain --mode contexts`, and `visualize` read the architecture model.

```bash
/andthen:describe                                        # map the codebase
/andthen:describe --model-only                           # refresh the Architecture Model alone
```

### `ui-ux-design`

`[--auto] [inputs/path]`

UX research, design systems, wireframes, and clickable mockups, singly or chained. The mode is inferred from your phrasing.

- **You get**: `research` (journey maps, information architecture, competitive analysis, flows), `design-system` (tokens, component styles, style guide) in `docs/design-system`, `wireframes` (grayscale screen layouts) in `docs/wireframes/<feature>/`, or `mockups` (clickable pages styled from the design system, validated for contrast, off-token values, and dead links) in `docs/mockups/<feature>/`. The Index can name other locations.
- **Good to know**: design-system, wireframes, and mockups need requirements as text, a file, or a PRD, and ask for them when missing. Asking for screens, or giving a requirements source alone, without naming a level gets mockups when the project has a design system, else wireframes; mockups asked for without one get wireframes and a note to create the design system first. Mockups read the feature's wireframes when they exist, and open from disk with their styles copied in, so you can send the folder to a customer. Name several modes in order and they run in that order, with each mode's output feeding the next (mockups use the design system just written). It closes on one next step: `clarify` for questions research left open, else `plan` on the requirements the design was drawn from. Checking a built UI is `visual-validation`, not this skill.

```bash
/andthen:ui-ux-design "wireframe the dashboard screens"
/andthen:ui-ux-design "mockups of the dashboard" docs/specs/dashboard/prd.md
/andthen:ui-ux-design "create a design system" docs/specs/dashboard/prd.md
```

### `visual-validation`

`[--mode setup] [<screens-or-states-to-validate>] [design-reference/baseline]`

Checks a built UI or supplied screenshots against the feature's mockup, wireframe, design requirements, or baseline. It compares each state and viewport against the expectations that apply there, inspects the whole layout and its regions at readable size, and exercises the requested journey when the UI is available. The current design system governs colours, type, and sizes.

- **You get**: findings and passes tied to captures by screen, state, viewport, and region. A P1 Critical or P2 Major finding fails validation. Any required view without readable evidence is marked `not judged` and keeps the run incomplete. Both block story completion in `exec-plan`. P3 is reported. After a fix, the affected views are recaptured and both verdicts are retained.
- **Options**: `--mode setup` writes or updates the `Visual Validation` document (default `docs/VISUAL-VALIDATION.md`).
  It reads the project's `Key Dev Commands`, including an unindexed `docs/KEY_DEVELOPMENT_COMMANDS.md`, for the start command.
  It maps journeys to states, visible results, viewports, and references, exercises each distinct capture procedure, including a recording procedure when you ask for one (H.264 `.mp4`, kept under GitHub's 10 MB video upload limit on free plans), and records missing prerequisites beside the affected views.
- **Good to know**: the project document supplies capture instructions. Each run derives its coverage from the work under review, including states the document omits. Without a document it uses available capture tooling. When you or the document ask, it also records an interaction, transition, or flow. A recording counts as evidence only through the frames it opens (the recording tool's contact sheet, or frames extracted with ffmpeg), and every view still needs its stills.

```bash
/andthen:visual-validation --mode setup                  # write docs/VISUAL-VALIDATION.md
/andthen:visual-validation "checkout screen, mobile and desktop" docs/mockups/checkout/
```

### `visualize`

`<artifact path or name> [what the page should bring out]`

Draws one AndThen artifact as a self-contained HTML page with inline SVG figures. It is the public way to see what `architecture-model.json`, `event-storms/<slug>.json`, and `plan.json` hold: evidence levels, runtime shape, tours, story dependencies and status. Any other artifact works too, such as the Domain Map, the glossary, a FIS, a PRD, a review report, or an ADR.

- **You get**: the page at `.agent_temp/visualize/<artifact>.html`. It is a derived copy, so it is not committed by default and goes stale when its source changes.
- **Good to know**: before handing the page over it renders it in a browser, a headless one where available, and fixes overlaps, clipped labels, unreadable arrows, dead controls, and console errors. With no browser reachable it says the page is unchecked. The check is the model judging its own render. Checking your project's own UI is `visual-validation`.

```bash
/andthen:visualize docs/models/architecture-model.json "walk the tours"
/andthen:visualize docs/specs/export/plan.json
```

### `tracker`

`[--auto] (publish <plan.json | prd.md> [--dry-run] | triage [issue number(s) or tracker query] | setup)`

One skill for the issue tracker, with three verbs. `publish` and `triage` first read the `Issue Tracker` document; an absent document takes the built-in `gh` default where the repository has a GitHub remote, and offers `setup` where it has none. `Backend: none` means no tracker, and `publish` and `triage` end on one line saying so. GitHub via `gh` is the supported path, and other backends fill in the document's operation table, whose placeholders are `<N>` (the issue's id or key), `<M>` (a second issue's), `<title>`, `<body-file>`, `<query>`, and `<label>`. The document's `Record:` line says where a feature's requirements record lives after the merge: `repo` (the default) keeps `prd.md`, and `tracker` keeps the PRD in its issue instead.

- **`publish`** writes the PRD and a story checklist into the parent issue, which is the PRD's own issue when there is one, keeping its original text above the projected part. Each story gets a child issue (title `<plan directory name> S03 - <name>`, since story ids restart in every plan) with its scope, intent, expected outcomes, and acceptance scenarios, its dependencies, and once done its verification summary. On GitHub each child also becomes a sub-issue of the parent and is marked blocked by its dependencies' issues, so boards and filters show the plan's structure; another backend gets each kind of link where its operation table maps `fetch links` and that kind's operation, `set parent` or `add blocked-by`. Publish only adds a missing link between two open issues, never removes or replaces one, and reports a link that fails without stopping the run. No issue names a file or a commit, because both are gone after the merge. A `prd.md` alone publishes into its issue only. Re-running updates the same issues, found through the parent's checklist, or for a story the checklist does not link yet, by an exact-phrase body search across all states for its hidden line. A found issue keeps its title. The issue holding the PRD gets the `prd` label, renamed through the document's Label Role Mapping, so you can filter the tracker for PRDs; on GitHub publish creates the label when the repository lacks it, and a label that fails is reported without stopping the run. `ship` refreshes a published plan's issues and, under `Record: tracker`, publishes the PRD alone, so story issues exist only once you publish a plan yourself (see [`ship`](#ship)). A re-run never unchecks a finished story, edits its child from a copy of `plan.json` that has not finished it, or drops a checklist entry, because team branches carry diverging copies: a story removed from the plan keeps its entry, and publish names its open child for you to close. Publish previews each change. If the proposed edit or the tracker text it would replace changes before send, preview again. A restored PRD keeps the original issue’s projection identity even in a different local directory. A closed issue is a shipped record and is never edited, so a later plan gets a new parent issue. Flow is one way, plan to tracker, with no reverse sync. `--dry-run` shows the preview and writes nothing. A body over the tracker's size limit (GitHub: 65,536 characters) is named in the preview and stops the run before the ask, instead of being shortened. Issues published by an earlier release candidate are not found again.
- **`triage`** labels untriaged issues (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`; `bug`, `enhancement`), routes them toward implementation or a human decision, and appends an Agent Brief a fresh executor can act on to `ready-for-agent` items, above the item's `andthen-projection` line when it has one. It skips issues carrying that line, because they belong to a published plan. A ratified `wontfix` is also recorded in the `Product` document's Non-Goals. Interactively, you ratify every write per item. Unattended, it applies only safe transitions and leaves `wontfix`, `ready-for-agent`, and duplicate closes for a human.
- **`setup`** writes the `Issue Tracker` document. It asks which backend you use, for anything but GitHub the command for each operation, and whether requirements live in the repo or the tracker. Other skills offer it when they meet an unconfigured tracker URL, and an unattended run stops on `BLOCKED:` instead.

```bash
/andthen:tracker publish docs/specs/dashboard/plan.json --dry-run
/andthen:tracker publish docs/specs/dashboard/plan.json
/andthen:tracker triage                     # untriaged items
/andthen:tracker triage 118 121 "label:bug is:open"
/andthen:tracker setup
```

### `spike`

`[--delusional] <design question | feature or user journey to try>`

Builds a throwaway experiment around one question.
When you bring a feature, you agree on what trying it should tell you. The prototype can span the whole journey.

- **You get**: a **Spike Verdict** with the observed result, its limits and the code on a `spike/<slug>` branch. The experiment runs in its own worktree under `.agent_temp/spike/`. For an interactive prototype, the verdict tells you how to reopen it after cleanup, launch it with sample data, and try the journey yourself.
- **`--delusional`** offers a second question that challenges a premise of the first, explains what it could unlock and what would rule it out, and lets you choose which experiment to run.
- **Good to know**: a direct invocation confirms the question before building. Only the verdict feeds `clarify`, `decide`, or `plan`. Open requirements go to `clarify`, a choice that analysis can settle to `decide`, and screen mockups to `ui-ux-design`. Shippable code is `implement-fix` or the plan path.

```bash
/andthen:spike "does the streaming parser hold under 10k events/s?"
/andthen:spike "prototype offline field reports so I can submit one, close the app and see it sync on reconnect"
/andthen:spike --delusional "can a checkpoint file let us resume an interrupted export?"
```

### `simplify-code`

`[--auto] [scope: paths and/or description]`

Behavior-preserving simplification: clarity, reuse, less over-engineering, and no comments that repeat the code, within the scope you give.

- **You get**: edits that keep behavior, checked against the baseline it records first and committed once green (on a shared branch, after asking whether to start a feature branch). Cleanups that contradict the governing FIS's `What We're NOT Doing` or `Architecture Decision` are dropped and reported. Run standalone, a substantial change ends on a `Next (fresh session):` line for a `review` of the changed paths.
- **Good to know**: without a scope it falls back to the current branch diff, and an unattended run stops if that is not a cohesive set. Removing anything observable or exported needs your approval; unattended, it is deferred. It deletes a comment a reader could write from the adjacent code alone, judging a doc comment against its declaration, and cuts plan, spec, and review-report IDs out of comments. A reason, a constraint, a contract the signature leaves open, a comment a project guideline requires, a licence header, and anything a build, a linter, or the running program acts on stay, as does any comment it cannot classify. `exec-plan` runs it inside each story, over the lines the story changed, before the story's proofs and review.

```bash
/andthen:simplify-code src/billing/invoice.ts
```

### `retro`

`[--auto] [project, task, delivery, period or prior finding]`

[**Preview**](#preview-skills) · Run a read-only retrospective on the work you choose.
If you leave the focus open, it asks what to examine.
Under `--auto` it defaults to the documents of the project you name or the current project.

- **Project documents.** Follow a task from the Project Document Index to the guidance an agent needs, looking for gaps, conflicting decisions, unnecessary reading and outdated Learnings.
- **Delivery.** Compare requirements, plan, FIS files, reviews, fixes and verification while the records are available.
  Run it separately before `ship` if you want to include files that will be deleted.
- **Agent work.** Only a request to examine agent work or transcripts lets it find and read matching local sessions and linked subagent transcripts.
  You can limit the task or time period without locating the files yourself.

The reply gives the evidence, what remains uncertain and what to compare next time.
It distinguishes sampled work from coverage gaps and proposes edits without changing files or publishing a report.
See the [retrospective recipe](../COOKBOOK.md#run-a-retrospective).

## Delegation

The `init` skill can install four optional role agents (for Claude Code as `.md`, for Codex as `.toml`, for Copilot as `.agent.md`).
Each role pins its own model and effort, so you can ask an installed `oracle` for advice even when it runs a more capable model than your session.
The roles take effect from the next session.
Re-check the installed pins when a provider's model lineup changes.

- **`oracle`**: judgment work you assign it (a design, an architecture call, a second opinion on a decision), and hard problems an agent hands over because they exceed its tier. It returns a diagnosis or recommendation.
  After three failed fixes, `triage` consults the installed `oracle` once.
  If the oracle identifies a root cause none of those attempts tested, `triage` tries one more fix.
  Two skills also name it at a gate, once per run: `decide` takes a second opinion on the one-way doors before you confirm them, and `plan`, when it breaks the work into several stories, takes one on the reviewed specs and their open questions before it asks you. Both are read-only. Outside those, a second opinion is never requested unasked. The model-initiated form is Claude Code's built-in advisor (`/advisor`): experimental, Anthropic API only, with no Codex equivalent.
- **`implementer`**: one medium or large unit of pinned work, such as executing a story or authoring a plan story's FIS.
- **`reviewer`**: any review.
- **`worker`**: small, well-specified subtasks such as lookups and scans.

Each subagent starts with its assignment and no inherited conversation history.
When a skill falls back to a generic subagent, it inherits your session's model and effort and its prompt invokes the relevant skill or loads the reference.
When executing a plan, `exec-plan` gives each ready story to a subagent.
Each story requests an independent reviewer and reports its own review if it cannot spawn one.

Planning (`clarify`, `plan`, `decide`, `architecture`) runs in your session on the model you chose. For it, AndThen recommends the model and effort the `oracle` template pins for your host (`skills/init/templates/agents/`), because both are picked for the hardest judgment.

## Working in a Team

See [Working in a team](../COOKBOOK.md#working-in-a-team) in the cookbook.

## Release Notes

See CHANGELOG.md at the repository root.

## License

MIT
