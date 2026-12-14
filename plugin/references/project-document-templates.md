# Project Document Templates

Canonical **Project Document Index** entries and starter templates for the project documents. Read the section you need (see Contents), not the whole file.

A template's `>` note sits above its fenced block, states who owns that document, and does not ship.
Everything inside a fenced block, except a row or bullet holding only `...`, is emitted verbatim into the created file, HTML comments included, because they guide whoever maintains the document later.

## Contents
- Index entries – one line per document, with its default location
- Regeneration contract – merge rules shared by the derived documents (ARCHITECTURE, DEVELOPMENT)
- ROADMAP.md – features not started, in build order
- TECH-DEBT-BACKLOG.md – tech debt by severity
- PRODUCT.md – vision, personas, principles, non-goals, Proportionality facts
- DECISIONS.md – ADR index plus non-ADR choices
- ARCHITECTURE.md – component boundaries and data flow
- LEARNINGS.md – defensive knowledge and error patterns
- DEVELOPMENT.md – dev/test/build/deploy commands
- TESTING-STRATEGY.md – levels, conventions, and the before-merge bar
- UBIQUITOUS_LANGUAGE.md – domain glossary
- ISSUE-TRACKER.md – agent issue-tracker backend + label role mapping
- DOMAIN-MAP.md – subdomains, bounded contexts, and integration patterns

---

## Index entries

> Use the Index entry's path if present.
> A first writer uses the path below unless the project keeps its document elsewhere, and adds the actual path to the Index.
> Resolve `Key Dev Commands` by its **Project Document Index** entry, else commands under the instruction file's § Key Development Commands, else existing `docs/KEY_DEVELOPMENT_COMMANDS.md`, else `DEVELOPMENT.md`.
> `Contributing` has no writer, so its entry is added only where the file exists.
> `Agent Temp` ships in the `init` template. An Index that already has a `Context Map` entry keeps it, read as the `Domain Map`, so the skill seeding the `Domain Map` adds no second line.

```markdown
- **Product** – `docs/PRODUCT.md`: vision, personas, principles, non-goals, Proportionality facts. Read before proposing a feature, a design, or new machinery, or triaging an issue or feature request: its stage and scale size what gets built.
- **Roadmap** – `docs/ROADMAP.md`: features not started, in build order, the top line next. Read when choosing the next feature; a feature's line leaves when its PRD is written.
- **Specs & Plans** – `docs/specs/<version-or-feature>/`: `prd.md`, `plan.json`, and one FIS per story. Read the governing FIS before implementing; update the FIS and its story's `plan.json` row as execution proceeds.
- **Issue Tracker** – `docs/ISSUE-TRACKER.md` (optional): tracker backend, its commands, label role mapping, where the requirements record lives. Read before any issue fetch, triage, or label write.
- **Decisions** – `docs/DECISIONS.md`: ADR index and Still Current notes. Read before proposing or changing a design or architecture choice; settled decisions are not relitigated without new evidence.
- **ADRs** – `docs/adrs/`. Read the ADR a decision cites before revisiting it; add one per new decision.
- **Research** – `docs/research/`: trade-off analyses. Read when re-opening a settled trade-off; add one per new analysis.
- **Architecture** – `docs/ARCHITECTURE.md`. Read before changing a component, a boundary, an integration, or data flow.
- **Models** – `docs/models/`: committed typed models, `architecture-model.json` regenerated from the code at deliberate points and `event-storms/<slug>.json` each a storming session's record. Read when a task needs component boundaries or a storming session's findings. Never hand-edit either.
- **Domain Map** – `docs/DOMAIN-MAP.md`. Read before placing a feature, boundary, or integration; update when a subdomain, bounded context, or relationship changes.
- **Ubiquitous Language** – `docs/UBIQUITOUS_LANGUAGE.md`: canonical terms and the synonyms to avoid. Read before naming, renaming, or describing domain concepts; add a row when a term settles.
- **Guidelines** – `docs/guidelines/`. Read a guideline when its condition under Project Guidelines and Standards matches the task.
- **Review Policy** – `docs/REVIEW-POLICY.md` (optional): paths excluded from review, extra passes, verdict thresholds. Read before a review.
- **Wireframes** – `docs/wireframes/`: one folder per feature (HTML or images), design input until the feature ships. Read before building or validating a screen; update when a flow changes.
- **Mockups** – `docs/mockups/`: one folder per feature of clickable pages, frozen once written; design input until the feature ships. Read before building or validating a screen; a Mockup outranks its wireframe.
- **Design System** – `docs/design-system/`: `DESIGN.md` is canonical (tokens and rationale), `showcase.html` renders it. Read before writing UI markup or styles; update when a token or component is added.
- **Visual Validation** – `docs/VISUAL-VALIDATION.md`: how the UI is served and captured. Read before capturing a screen.
- **Learnings** – `docs/LEARNINGS.md`. Read at task start; add a bullet when bitten by a non-obvious failure.
- **Tech Debt** – `docs/TECH-DEBT-BACKLOG.md`. Read when working in an area that has a listed item; add an entry when deferring a fix.
- **Key Dev Commands** – `DEVELOPMENT.md`. Read before running verification; update when a command changes.
- **Contributing** – `CONTRIBUTING.md`: how work starts, branches, and reaches the shared branch. Read before starting a branch, committing, or opening a pull request.
- **Testing Strategy** – `docs/TESTING-STRATEGY.md`. Read before authoring tests or calling work ready to merge; update when a convention changes.
- **Agent Temp** – `.agent_temp/`: scratch workspace for reviews, research, and QA; never ship from it.
```

---

## Regeneration contract

> Binds every writer of a _derived_ document – ARCHITECTURE.md, DEVELOPMENT.md – whose content a fresh analysis of the codebase re-derives.
>
> - **An existing document at the target path** is **merged, never overwritten**. Regenerate the sections its template note marks _derived_ from the current analysis. Preserve the sections marked _judgment_, because rationale is the one thing code cannot re-derive, and append genuinely new items marked `(new)`.
> - **A row whose subject can no longer be located** is flagged in place, never deleted: it may have moved rather than gone.
> - **Template headings not locatable at all**, unless its template note says how to merge, mean the document was hand-written to a different structure, so no merge is attempted. Leave the file untouched, write the analysis beside it as `<NAME>.discovered.md` under a `> Status: Discovered – requires validation by team` header, and name the pair for reconciliation.
> - **An absent target** is written fresh from the template.

---

## ROADMAP.md

> Features not started, in build order.

```markdown
# Roadmap

<!-- Features not started, in build order (the top line is next), then one line per later theme not yet cut into features. One line per feature: `- **Feature** – what users get`.
     A line leaves when its feature's PRD is written, a theme line when it is cut into feature lines, so no line carries a status, phase, or path. -->

- ...
```

---

## TECH-DEBT-BACKLOG.md

> Known technical debt grouped by severity, append-only. An agent deferring a fix reads the document and appends one entry under the matching severity heading, which *is* the entry's severity. A section's first write replaces its placeholder line.

```markdown
# Technical Debt Backlog

<!-- One bullet per deferral: `- **{title}** – {symptom} at {location}. Deferred because {named
     blocker}. Source: {report, story, or run}.` Blocker and back-link keep it auditable here alone. -->

## High
<!-- Severity: blocks correctness, security, or critical workflow. Address with priority. -->

_No tech debt recorded yet._

## Medium
<!-- Severity: maintainability, clarity, or non-critical correctness. Schedule deliberately. -->

_No tech debt recorded yet._

## Low
<!-- Severity: cosmetic, minor consistency, or opportunistic cleanup. Address when convenient. -->

_No tech debt recorded yet._
```

---

## PRODUCT.md

> Product vision – the "what and why" agents read before product-shaping work. Requirements belong in a PRD (produced by the `andthen:clarify` skill); this document is the durable orientation layer above any single PRD.

```markdown
# Product

## Vision
<!-- One paragraph: what this product is, who it's for, why it exists. -->

## Target Users
<!-- User segments and what each is trying to accomplish. -->

- **[Segment]**: [Job-to-be-done / core need]

## Value Propositions
<!-- Concrete value per segment. -->

- ...

## Product Principles
<!-- Tiebreakers this product applies when design options conflict, one bullet each, e.g. "favor depth over breadth". -->

- ...

## Non-Goals
<!-- What this product is deliberately NOT, firmly rejected concepts included: one bullet each – the concept,
     why, the date, where it was requested – matched on the concept, not the wording. Built is not rejected:
     a request closed as already-implemented gets no bullet. -->

- ...

## Proportionality
<!-- The facts proposals are sized against, not values. `unknown` is a valid answer; an empty line, or one still showing its options or brackets, is not. -->

- **Stage**: prototype | internal | production
- **Scale**: [users] · [data volume] · [deploy topology] · [maintainers]
- **Standing technical non-goals**: [what this project will not grow – e.g. no new services, no plugin system, no config surface]

## Success Metrics
<!-- How we'll know the product is working; qualitative is fine. -->

- ...
```

---

## DECISIONS.md

> Decisions registry – index of ADRs plus load-bearing non-ADR choices. Individual ADRs live in `docs/adrs/` (or as configured in the **Project Document Index**).

```markdown
# Decisions

<!-- One Current ADRs row per ADR, keyed on its ID; the `andthen:decide` skill writes them.
     Status: Proposed | Accepted | Deprecated. A superseded row moves to Superseded; a rejected
     ADR leaves the index, and its file keeps the record. -->

## Current ADRs

| ID | Title | Status | Scope |
|----|-------|--------|-------|
| ... | ... | ... | ... |

## Superseded

<!-- Never delete a superseded row: its lineage tells agents why the code is shaped as it is. -->

| Prior Decision | Superseded By | Notes |
|----------------|---------------|-------|
| ... | ... | ... |

## Still Current

<!-- Load-bearing choices that don't warrant an ADR, one bullet each:
     `- **<Topic>**: <decision + brief rationale>`. State each as it holds now, rewriting or
     deleting it when a later choice changes it; promote a contested one to an ADR. -->

- ...

## Pending

<!-- Decisions under discussion, not yet accepted. -->

- ...
```

---

## ARCHITECTURE.md

> System architecture overview – enough for an agent to understand component boundaries and data flow.
>
> **Regeneration contract** applies. _Derived_: `Key Components`, `Integration Points`. _Judgment_: `System Overview`, `Data Flow`, `Key Constraints`.

```markdown
# Architecture

## System Overview
<!-- One paragraph: what the system is and what it is built on – language, runtime, main framework.
     Versions stay in the manifest and lockfile. -->

## Key Components
<!-- List major components/modules and their responsibilities. With more than one process,
     deployable units first, then the modules inside each. -->

| Component | Responsibility | Key Files/Dirs |
|-----------|---------------|----------------|
| ...       | ...           | ...            |

## Data Flow
<!-- Describe how data moves through the system. A simple numbered list or diagram reference. -->

1. ...

## Integration Points
<!-- External services, APIs, databases the system depends on. -->

| Service | Purpose | Config Location |
|---------|---------|-----------------|
| ...     | ...     | ...             |

## Key Constraints
<!-- Architectural decisions or constraints that shape the system. Reference ADRs if available. -->

- ...
```

---

## LEARNINGS.md

> Defensive knowledge for future contributors – traps, domain insights, procedural knowledge, and error patterns, organised by topic, not chronologically. Skills read it whole at task start, so its size is paid on nearly every run.
>
> **Boundary**: LEARNINGS = _"watch out for X"_. `DECISIONS.md` = _"we chose X over Y because…"_. Route overlapping entries to their owner.
>
> **Graduation ladder** – record each insight at the strongest tier it supports: DECISIONS/ADR > an entry here > a harness-memory note (personal context only – project-durable knowledge belongs in committed docs, visible to every agent and developer).

```markdown
# Project Learnings

<!-- Traps only, one bullet each: `- **<title>** – <trap + fix>`. Admit a trap only if the code
     and git history don't carry it, it outlives the current initiative, and a frontier model
     doesn't know it or it was made here more than once anyway; an initiative-only trap goes in
     that initiative's PRD, plan, or FIS. Where a lint rule, type, or test could catch the trap,
     the fix names that check, because a red check is enforced and a bullet is not. Before
     appending, check for a reworded duplicate. Delete an entry once a check encodes it. -->

## [Topic Area 1]
<!-- e.g. "Language Traps", "Framework Patterns", "API Quirks", "Deployment", etc. -->

- **[Trap]** – [what goes wrong, and the fix]

## Error Patterns
<!-- Log recurring errors. Deterministic errors (bad schema, wrong type) → conclude immediately.
     Infrastructure errors (timeout, rate limit) → log, no conclusion until pattern emerges.
     Conclusions are promoted into the relevant topic section. -->

| Error | Type | Conclusion |
|-------|------|------------|
| ...   | ...  | ...        |

## Process & Tooling
<!-- Non-code knowledge: deploy steps, test prerequisites, CI quirks, agent workflow patterns. -->

- ...
```

---

## DEVELOPMENT.md

> The project's checks contract – skills read it instead of guessing, and execute its rows verbatim. Fill every row from what the project already declares: package manifest scripts, `Makefile` / `justfile` targets, `pyproject.toml` / `Cargo.toml` aliases, the CI workflow, README, `CONTRIBUTING.md`.
>
> **Regeneration contract** applies. _Derived_: every command table. Hand-added commands with no discoverable source (undocumented scripts, team habits) are judgment – flag them, never drop them.
>
> A hand-written `Key Dev Commands` document or section gets no `.discovered.md`, because it owns the commands.
> Put the tiers in the target's Testing section, else append `## Testing` to a standalone file or a Testing subsection inside an inline target.
> Add another section only where the target says nothing on that role.
> Never convert or delete its prose: a tier row assigns a command its role, so it is no duplicate.

```markdown
# Key Development Commands

<!-- Keep commands up to date as the project evolves.
     For monorepos: add a section per sub-project with its own commands.

     Two ways a command silently lies about a green check, both worth care
     because these rows run unattended inside a story's execution:
     - Config discovery is relative to the working directory. A row that only
       works from one directory says so; otherwise write it to run from the
       project root.
     - These rows execute in the host's shell, including PowerShell and CMD on
       Windows. Keep POSIX-only idioms (`$(...)`, backticks, `2>/dev/null`,
       shell globs) out of them, or the row fails for reasons unrelated to the
       code. -->

## Running the Application
<!-- List commands to start the application in development mode. -->
| Command | Description |
|---------|-------------|
| `TODO`  | Start development server |

Application URL: `TODO` <!-- e.g. http://localhost:3000 -->

## Code Quality (Formatting, Linting, Type Checking)
<!-- Commands to run after each task to ensure code quality. -->
| Command | Description |
|---------|-------------|
| `TODO`  | Format code |
| `TODO`  | Lint and type-check |

## Testing
<!-- Two tiers, because a per-story run and an end-of-run gate are not the same
     run. Both rows are required: a reader that finds no tiers has to guess what
     is heavy, which is what the tiering exists to stop.
     Keep `{file}` and `{test}` literal in the run-one-test row – the executor
     substitutes them to execute a single proof target; the separator between
     them is whatever this project's runner takes. -->
| Tier | Command | Description |
|------|---------|-------------|
| fast | `TODO`  | Per-story checks that finish in seconds |
| full | `TODO`  | End of run on the integrated tree, including browser-matrix and cross-application sweeps |
| run one test | `TODO {file}::{test}` | One test, by file and name |

## Build & Deployment
<!-- Commands for building and deploying the application. -->
| Command | Description |
|---------|-------------|
| `TODO`  | Production build |
| `TODO`  | Deploy |

<!-- For monorepos, add per-sub-project sections below:

## [sub-project-name] (e.g. apps/frontend)
| Command | Description |
|---------|-------------|
| `TODO`  | Start dev server |
| `TODO`  | Run tests |
| `TODO`  | Lint |
-->
```

---

## TESTING-STRATEGY.md

> How this project tests. Authored and maintained by the `andthen:testing` skill in `--mode strategy`, read by every skill that writes a test. Fill it from what the test tree already does, not from general testing theory.

```markdown
# Testing Strategy

<!-- What is true of THIS project's tests, short enough to read on every
     test-writing run. Commands live in the Key Dev Commands document – link
     them, never copy them: two copies drift, and the stale one is the one
     someone runs. -->

Commands: see the `Key Dev Commands` document § Testing (`fast`, `full`, run one test).

## Levels In Use
<!-- Place a behavior by the trust boundary it crosses, not by file count. Say
     whether each boundary runs real (a container, a temp dir) or a fake. Say
     where a scenario test enters (default: where its caller acts) and how a
     test reaches that entry in-process. Drop a row this project does not run
     rather than leaving it TODO. -->
| Level | Applies to | Lives in |
|-------------|------------|----------|
| Unit        | `TODO`     | `TODO`   |
| Integration | `TODO`     | `TODO`   |
| E2E         | `TODO`     | `TODO`   |

## Framework and Fixture Conventions
<!-- Runner, assertion style, fixture/factory pattern, naming, where helpers
     live, what a new test file is expected to look like. -->
- `TODO`

## What Must Have a Test Before Merge
<!-- The bar, stated so an agent applies it without asking: the named high-risk
     areas and E2E journeys, whether test-first is required, the changed-lines
     coverage gate (or none), and who may quarantine a flaky test, for how long. -->
- `TODO`

## Known Gotchas
<!-- Flaky areas, ordering dependencies, passes-locally-fails-in-CI traps,
     fixtures that lie. One line each. -->
- `TODO`
```

---

## UBIQUITOUS_LANGUAGE.md

> Domain glossary – scaffolded by the `andthen:init` skill on confirm; extracted and maintained by the `andthen:domain` skill in `--mode glossary`, clustering terms by the Domain Map's bounded contexts when it has them, else by its subdomains, else by domain theme.

```markdown
# Ubiquitous Language

> Domain glossary for [Project Name]. Use these exact terms in code, documentation, and discussion; avoid the listed synonyms.
>
> **Glossary and nothing else.** A term earns a row when getting its name wrong causes a defect – ambiguity, schema drift, misrouting. A row is one sentence under 200 characters: what the term is and where it lives. Mechanism, rationale, status, and open questions stay in the document that owns them – point, don't restate. A row that needs more is a spec in a cell.

## [Domain Cluster Name]

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| | | | |

## Overloaded Terms

| Term | Context A | Meaning A | Context B | Meaning B |
|------|-----------|-----------|-----------|-----------|
| | | | | |

```

---

## ISSUE-TRACKER.md

> Maps the issue-tracker backend agent workflows read from and publish to. Resolved before any issue operation via **Tracker resolution**. Any backend other than GitHub fills the Operation Table so skills substitute each transport call. Body shapes, label names, and footer tokens stay identical: the document maps transport, not contract. The first skill that needs it offers to create it from here.

```markdown
# Issue Tracker

Backend: GitHub
<!-- One of: GitHub | none | <named backend, e.g. Jira, Linear>. GitHub (or no file) uses the built-in gh
     default; none declares no tracker. Either way, omit the Operation Table below. -->

Record: repo
<!-- Where a feature's requirements record lives after the merge: repo (prd.md stays; the default when
     this line is absent) or tracker (the PRD lives in its issue, and ship deletes prd.md once it is published
     there, unless the user keeps the bundle). -->

## Operation Table
<!-- Non-GitHub backends only. Map every abstract operation to the backend's concrete command/API call.
     A required operation left unmapped stops triage/publish before the first external call.
     fetch links, set parent and add blocked-by are optional: publish writes a link only where its operation and fetch links are both mapped.
     Otherwise the parent's checklist and the child's body carry that link.
     add label is optional for publish, which labels the PRD's issue only where it is mapped.
     Each value is a single direct command invocation (executable + fixed args + <placeholders>) – no pipes,
     shell operators, command substitution, or piping to an interpreter.
     This file is security-critical executable config: review changes as code.
     Placeholders, each passed as one argv element: <N> the issue's id or key, <M> a second issue's, <title>, <body-file> (a UTF-8 file), <query>, <label>. -->

| Operation      | Backend call |
|----------------|--------------|
| fetch issue    | ...          |
| list issues    | ...          |
| create issue   | ...          |
| comment        | ...          |
| edit body      | ...          |
| add label      | ...          |
| remove label   | ...          |
| close issue    | ...          |
| fetch links    | ...          |
| set parent     | ...          |
| add blocked-by | ...          |

## Label Role Mapping
<!-- Canonical role → the label this repo actually uses. Defaults equal the canonical names;
     change the right column only when your tracker uses different label text. -->

| Canonical role  | Repo label      |
|-----------------|-----------------|
| needs-triage    | needs-triage    |
| needs-info      | needs-info      |
| ready-for-agent | ready-for-agent |
| ready-for-human | ready-for-human |
| wontfix         | wontfix         |
| bug             | bug             |
| enhancement     | enhancement     |
| prd             | prd             |

## Notes
<!-- Backend-specific quirks: auth, project/board scoping, required fields, rate limits. -->

- ...
```

---

## DOMAIN-MAP.md

> The parts of the business, how much each matters, and which software boundary owns each. Written by the `andthen:domain` skill: `--mode subdomains` owns Subdomains, Relationships, Worked Example, and Open Questions, and `--mode contexts` owns Bounded Contexts and Integration Patterns. Neither mode rewrites the other's sections, except that `--mode contexts` records a reclassification, an accepted one into Subdomains and a declined one under Open Questions, and rows are idempotent and never deleted. It lists no terms: the glossary holds each once.

```markdown
# Domain Map

## Subdomains
<!-- One entry per subdomain: core, supporting, or generic, why, and what it owns. -->

| Subdomain | Type | Rationale | Owns |
|-----------|------|-----------|------|
| ...       | ...  | ...       | ...  |

## Relationships
<!-- Optional. How subdomains relate, in domain language ("a visit happens at a facility"). -->

- ...

## Worked Example
<!-- Optional. Named instances, a scenario across subdomains, and the rules it shows. -->

- ...

## Open Questions
<!-- A contested classification, both sides recorded, never forced into a verdict. -->

- ...

## Bounded Contexts

| Context | Purpose | Subdomains owned | Team | Code location |
|---------|---------|------------------|------|---------------|
| ...     | ...     | ...              | ...  | ...           |

## Integration Patterns
<!-- One row per ordered context pair that exchanges data. Pattern names come from the 9-pattern catalog
     (Partnership, Shared Kernel, Customer/Supplier, Conformist, Anticorruption Layer, Open Host Service,
     Published Language, Separate Ways, Big Ball of Mud). Split a multi-channel pair into one row per channel;
     Channel stays empty for a single-channel pair. A symmetric pattern (Partnership, Shared Kernel,
     Separate Ways) names its peers in the two context columns, not an upstream and a downstream. -->

| Upstream / peer | Downstream / peer | Channel | Pattern | Notes |
|----------|------------|---------|---------|-------|
| ...      | ...        | ...     | ...     | ...   |

```
