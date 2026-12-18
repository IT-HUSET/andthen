---
description: Set up the AndThen workflow structure – new projects, partial setups, brownfield codebases. Trigger on 'set up AndThen', 'initialize the workflow'.
argument-hint: "[project name | setup gaps and request | seed <Index entry>]"
---

# Initialize Project

Write the root agent instruction file(s) and the defaults the AndThen skills rely on, then offer the optional rest.

## Input

`$ARGUMENTS` names the project, a scoped setup with the request to resume, or a seed.
Infer a missing project name from the directory or package config.

Read [`project-document-templates.md`](../../references/project-document-templates.md) § Index entries for document locations.
For a seed, read only these parts of `project-document-templates.md`: the lines above its Contents, the § Index entries note and the entry's line, the entry's template with its note, and the Regeneration contract when that note applies it.
Read the whole file if you cannot read parts of it.

- `seed <Index entry>` is a first write, run by a subagent.
  When the document is missing and has a template there, create it from that template with any content the prompt carries.
  When it exists and its template note says how to merge, merge into it as that note says.
  A document without a template gets only its entry.
  Add that line to the Index when the entry is absent, then return the path.
  Nothing below runs.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- Until the closing summary, ask only the applicable Step 1 questions, so runs on one repository reach the same files, questions and offers.

- **Non-destructive** – preserve existing content; beyond the defaults Step 2b applies, replace only what the user asks to replace.

## Workflow

### 1. Detect

Scan the project for:

- **The existing setup** – root agent instruction files (`CLAUDE.md`, `AGENTS.md`), `docs/` and its documents, each non-empty folder at its default path in `project-document-templates.md` § Index entries, guidelines in `docs/guidelines/`, and the package manifest for the project name and tech stack.
  The `*discovered.md` drafts the `andthen:describe` skill writes are unvalidated, never an AndThen document, so they get no Index entry.
  ADRs kept elsewhere count as the `ADRs` folder: the folder `.adr-dir` names, else one whose files are decision records, judged by their content, because a `decisions/` folder may hold other notes.
  `CONTRIBUTING.md` at the root, in `.github/` or in `docs/` counts as `Contributing`.
  Resolve `Key Dev Commands` per § Index entries.
- **A monorepo or workspace** – note the workspace tool and list the sub-projects.
- **A test suite and a served UI** – a test directory or a manifest test script; a UI framework dependency, HTML templates, or a dev or serve script.
- **The hosts in play** – the host running this skill, each host the request names, and each host the project already configures: `.claude/` for Claude Code, `.codex/` for Codex, `.github/agents/` or `.github/copilot-instructions.md` for Copilot.

**Scoped setup.** When the request asks to resume other work after setup, fill only the setup gaps the user approved, using the parts of Step 2 that fill them, whether or not an instruction file exists.
This replaces the full setup gates, optional questions, offers and default follow-up.
Before writing, confirm any missing consent and ask only for facts still needed.
Report what changed, then resume the selected skill as a standalone run, limited to the stopping point and approvals of the original request.
When the work resumes in a fresh session, print the original invocation with its handoff context: source, constraints, answers, approvals, stopping point, absolute working copy and branch.
Tell that session to check the working copy, branch and target before it writes, and to stop on a mismatch.
When the user declines mapping the codebase, keep the original request unchanged.
End here.

For full setup, ask in one turn before writing:

- in an empty repository, with no manifest, README or source file, what the project is if still unknown;
- unless both exist, one multi-select question: which of `Tech Debt` and `Ubiquitous Language` to create.

**Gate**: The questions answered, and one path taken – no `CLAUDE.md` or `AGENTS.md` → Step 2a; one exists → Step 2b.

### 2a. No instruction file

Fill the Project Overview from the README, the manifest and the code, or, in an empty repository, from the user's answer.

Generate the root agent instruction file(s) from [`CLAUDE.template.md`](templates/CLAUDE.template.md), by the hosts in play:

- **Claude Code alone** – one full `CLAUDE.md`.
- **Without Claude Code** – one full `AGENTS.md`.
- **Claude Code plus another host** – `AGENTS.md` carries the full template content and `CLAUDE.md` is a thin import: `@AGENTS.md` as the first line, Claude-specific additions (if any) below it under a `## Claude Code` heading. Codex never reads `CLAUDE.md` and Copilot reads the import as one inert line, so the `@` sigil is safe on both.

Keep the Project Document Index and the Project-Specific Guidelines and Rules sections intact. Append the line from `project-document-templates.md` § Index entries for each AndThen document or folder Step 1 found, at the path where it was found.

Leave no `TODO` placeholder behind: resolve each from the project context or delete its section, since an instruction file is read on every turn of every session.

Append `.agent_temp/` and `*-andthen-*-review-*.md` to `.gitignore` when absent, creating the file if missing.

When Step 1 found a manifest, derive per-story `fast` checks (with package or component selectors in a workspace), integrated `full` sweeps and the run-one-test command from it and the project's task runner or CI.

Last, after this run's own edits to the instruction file(s), seed each document below through one subagent you await, so the template set stays out of this run's context.
The subagent is the installed `worker` role agent when available, else a generic inherited one, and invokes this skill with `seed <Index entry>` for each in turn:

- `Product`, as the bare template, so the first proposal skill asks for its facts;
- `Decisions`, with a Current ADRs row per ADR found;
- `Learnings`;
- `Key Dev Commands`, with the commands above, when Step 1 found a manifest, merged into an existing one that declares no tiers;
- each optional document the user chose.

**Gate**: The instruction file(s) carry the preamble's first-write sentences, the `Agent Temp` entry, an Index entry for each other AndThen document or folder Step 1 found or this run seeded and none for one that does not exist, and no `TODO`; `.gitignore` carries both entries; each document above that applies exists, and with a manifest `Key Dev Commands` declares the tiers; nothing else was created – then Step 3.

### 2b. An instruction file exists

Follow [`partial-setup.md`](references/partial-setup.md), with `CLAUDE.template.md` as the shape the existing file(s) are checked against.

### 3. Offer the rest

List each offer that applies as one line of the closing summary, which the user takes up by replying:

- the role agents `oracle`, `implementer`, `reviewer` and `worker`, which pin model and effort for each subagent tier;
- the critical rules in the root instruction file, unless a policy – inline, referenced or custom – or the skip marker is already there;
- the `andthen:describe` skill, for an existing codebase with no filled-in `Architecture` document;
- per-sub-project instruction files, when Step 1 found a monorepo or workspace;
- the `andthen:testing` skill in `--mode strategy`, when Step 1 found a test suite;
- the `andthen:visual-validation` skill in `--mode setup`, when Step 1 found a served UI;
- the offers Step 2b passed on.

**Gate**: Each applicable offer is one summary line, and nothing was written for an offer.

### 4. An offer taken up

When a later reply takes up a role-agent, rules or sub-project offer, declines the critical-rules offer, or asks for personal rules or a conversation style, read [`offers.md`](references/offers.md) and follow its section for it, with:

- the role agents: the [role templates](templates/agents/);
- the critical rules or personal rules: [`CRITICAL-RULES-AND-GUARDRAILS.md`](templates/guidelines/CRITICAL-RULES-AND-GUARDRAILS.md);
- a conversation style: [`concise-critical.md`](templates/output-styles/concise-critical.md).

A host-file offer from Step 2b taken up follows `partial-setup.md`.

**Gate**: Each offer taken up is done, and a declined critical-rules offer is marked.

## Output

The closing summary lists only what this run created or changed, one line per file with its purpose, then the offers. Write project paths relative to the project root and host paths with `~`.

Run `git remote` separately. Before the first feature, recommend committing those files for story worktrees and, if a remote is listed, pushing them for branch discovery.

Say how to commit review reports instead: delete the `*-andthen-*-review-*.md` line from `.gitignore`.

## Follow-up

Recommend the `andthen:clarify` skill as the first step.
