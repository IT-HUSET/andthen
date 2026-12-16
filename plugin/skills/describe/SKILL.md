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
- `--model-only` (`MODEL_ONLY`) refreshes just that model against both files.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.
- Read `Learnings` when present.
- Start fresh subagents without inherited conversation where supported.
  Supply the task, named outputs, boundaries, decisions, constraints and evidence.
  Limit writes to named outputs and keep source read-only.
  Use `worker` when named and available, else a generic inherited subagent.
  Leave model and effort to the role.

## Workflow

Read only the applicable parts of [`project-document-templates.md`](../../references/project-document-templates.md) below.
Read the whole file if a required excerpt is unavailable.

- With either model flag and no `Models` Index entry, use the Index rules and row to add it yourself.
- For documentation, take the opening rules, applicable Index rules and rows, Regeneration contract and templates for Architecture, DEVELOPMENT and DECISIONS.

Identify the workspace tool and all sub-projects in a monorepo (`IS_MONOREPO`).

- `MODEL_ONLY` – produce and check the whole model yourself.
  Delegate only analyses too broad for this context to fresh read-only generic subagents, collecting dependencies and evidence by sub-project.
  Print only the model’s project-relative path on success.
- Otherwise follow [`mode-codebase.md`](references/mode-codebase.md) through Output.

## Follow-up

After documentation, print `Next (fresh session):` with the `andthen:decide` skill on `OUTPUT_DIR/decisions-discovered.md`.
