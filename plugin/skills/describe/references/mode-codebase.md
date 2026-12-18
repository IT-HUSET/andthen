# Mode: codebase

## Rules

`Architecture`, `Key Dev Commands` and `ADRs` are Project Document Index entries.
Name any `<NAME>.discovered.md` pair from regeneration in the completion summary.

## Workflow

### 1. Parallel analysis

Dispatch the following analyses in parallel, one generic subagent per analysis except a tightly scoped command inventory (`worker`).
Assign one writer per file, combining conventions and commands when they share an instruction file.
`Architecture` and `Key Dev Commands` are derived documents: merge an existing one, never overwrite it.
Give each one's writer its template and the Regeneration contract from `project-document-templates.md` before it writes.

For `IS_MONOREPO`, pass every analyst the sub-project list.
Under `IS_MONOREPO`, every subagent organizes findings by sub-project boundary, documents shared aspects once, and calls out per-sub-project specifics only where they differ.

#### Architecture

Document what the system is built on (language, runtime, main framework – versions stay in the manifest), system design and component boundaries, key modules and their responsibilities, data flow, entry points (routes, CLI, event handlers), and integration points with external systems and infrastructure.
In a monorepo, add sub-project boundaries and inter-project relationships.

Add a "Testing" section covering test frameworks, test directory structure, coverage patterns, test helpers and fixtures, and integration or E2E setup.

Output: the `Architecture` document (default `OUTPUT_DIR/ARCHITECTURE.md`).

With `MODEL`, give the architecture writer both model files from Input to emit the Architecture Model.

#### Conventions

Document naming conventions, file organization patterns, error handling, logging, testing patterns, and code style (formatting, imports, exports).

Append `## Conventions` to the root `CLAUDE.md` and `AGENTS.md` that exist, keeping both aligned.
With neither, report the section for the `andthen:init` skill to insert.

#### Key development commands

Discover commands from the `DEVELOPMENT.md` template's sources and fill its Testing tiers and run-one-test row.
For a monorepo, group sub-project commands and identify the root orchestration commands.

Output: `Key Dev Commands`, resolved per `project-document-templates.md` § Index entries before dispatch.

**Gate**: every analysis subagent has returned, and each output file exists with one writer.

### 2. Requirements and decisions discovery

Spawn a generic subagent with the DECISIONS template and both output contracts below to reverse-engineer a discovered requirements document from:

- **What the system does** – user-facing features and workflows (routes, UI, API), admin and operator features, background processes.
- **Implicit requirements** – validation rules, business logic, access control, data integrity rules.
- **External dependencies** – third-party API contracts, infrastructure and environment requirements.
- **Non-functional characteristics** – caching, rate limiting, error handling, logging, performance optimizations.

The same subagent identifies the **load-bearing implicit decisions** visible in the code – framework choice, persistence shape, boundary lines between modules, build and test tooling, deployment topology – and any ADRs already under `ADRs`. They constrain future work even when no ADR was ever written.

Output `OUTPUT_DIR/requirements-discovered.md`, compatible with the `andthen:plan` skill's input, with these sections and entry shapes:

```markdown
# Discovered Requirements: [Project Name]
> Status: Discovered – requires validation by team

## System Overview
## Discovered Features
### [Feature Area]
- **REQ-D01**: [description] – Evidence: [file paths] – Confidence: High/Medium/Low
## Implicit Business Rules
- **RULE-D01**: [rule] – Evidence: [where enforced]
## External Integration Contracts
- **INT-D01**: [system] – Contract: [what the code expects]
## Non-Functional Characteristics
## Gaps & Uncertainties
```

Output `OUTPUT_DIR/decisions-discovered.md` in the `DECISIONS.md` template shape from `project-document-templates.md`, headed `> Status: Discovered – requires validation by team`. Existing in-tree ADRs go in **Current ADRs**; implicit load-bearing decisions go in **Still Current** with brief evidence (a file path or pattern). **Superseded** and **Pending** stay empty unless evidence supports an entry.

**Gate**: both discovered documents are written in their shapes.

### 3. Sub-project instruction files

In a monorepo, write a lightweight agent instruction file, matching the root choice (`CLAUDE.md`, `AGENTS.md`, or both), for each sub-project that lacks one: name and description, an inline table of key development commands, and sub-project-specific notes.

**Gate**: every sub-project has an instruction file.

## Output

Print each output file's path relative to the project root, the Architecture Model JSON included when emitted.
