---
description: Document what a project already is – map an existing codebase into architecture docs and discovered requirements; `--model` adds the typed architecture model. Trigger on 'map this codebase', 'document this repo', 'architecture model'. Glossary requests are the andthen:domain skill.
argument-hint: "[--model] [--model-only] [output directory]"
---

# Describe

Map the whole project without modifying its code.

## Input

`$ARGUMENTS` minus flags is the output directory `OUTPUT_DIR` (default `docs/`).

- `--model` (`MODEL`), also implied by a model request in words, adds the Architecture Model.
  Use [`architecture-model.md`](references/architecture-model.md) and [`architecture-model.schema.json`](references/architecture-model.schema.json).
- `--model-only` (`MODEL_ONLY`) writes the model against the same two files and no documentation.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.
- Read the `Learnings` document (**Project Document Index**) when it exists, before starting.

### Subagents

- Start each subagent with no inherited conversation history.
- Use the named role if installed, else a generic subagent on the session's model and effort.
- Never pin the model or effort in the prompt.
- Supply the task, named outputs, boundaries, decisions, constraints and evidence.
- Limit writes to named outputs and keep source read-only.

## Workflow

Read only the applicable parts of [`project-document-templates.md`](../../references/project-document-templates.md) below.
If you cannot read only the parts you need, read the whole file.

- With either model flag and no `Models` Index entry, use `project-document-templates.md`'s Index rules and its `Models` row to add the entry yourself.
- For documentation, take the opening rules, applicable Index rules and rows, Regeneration contract and templates for Architecture, DEVELOPMENT and DECISIONS.

Detect a monorepo or workspace.
When you find one, set `IS_MONOREPO` and list its workspace tool and sub-projects.

- `MODEL_ONLY` – produce and check the whole model yourself.
  Delegate only analyses too broad for this context to generic subagents.
  Have each subagent return dependencies and evidence grouped by sub-project.
  Print only the model's project-relative path on success.
- Otherwise follow [`mode-codebase.md`](references/mode-codebase.md) through Output.

## Follow-up

After documentation, print `Next (fresh session):` with the `andthen:decide` skill on `OUTPUT_DIR/decisions-discovered.md`.
