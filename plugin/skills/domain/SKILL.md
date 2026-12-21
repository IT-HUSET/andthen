---
description: Model the domain – classify subdomains, map bounded contexts and their integrations into the Domain Map, maintain the Ubiquitous Language glossary, run event storming. Trigger on 'model the domain', 'context map', 'build a glossary', 'event storming'. Design advice is the andthen:architecture skill; mapping the code is the andthen:describe skill.
argument-hint: "[--mode <mode>[,<mode>...]: subdomains|contexts|glossary|event-storming] [--output-dir <path>] [--auto] [scope/path]"
---

# Domain

Models the domain with the user as domain expert, in one mode or a chain of modes. No mode modifies code.

## Input

`INPUT` is `$ARGUMENTS` minus flags – the selected mode's **Required input**.

- `--mode` takes one mode or a comma-separated chain (`--mode subdomains,contexts`).
- `--output-dir` sets `OUTPUT_DIR`. Absent, a mode's report is written under `reviews/` in the **Project Document Index** `Agent Temp` location, never a source tree.
- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.

| Mode | Triggers | Required input | Reference |
|------|----------|----------------|-----------|
| **subdomains** | "subdomains", "core domain", "what matters most" | the domain or workflow scope | [`mode-subdomains.md`](references/mode-subdomains.md) |
| **contexts** | "bounded contexts", "context map", "domain map", "who owns what" | the domain or workflow scope | [`mode-contexts.md`](references/mode-contexts.md) |
| **glossary** | "glossary", "ubiquitous language", "domain terms", "terminology cleanup" | the focus area, blank for the whole project | [`mode-glossary.md`](references/mode-glossary.md) |
| **event-storming** | "event storming", "discover the domain", "process discovery", "pivotal events", "aggregates", "tactical design", Brandolini | the domain or workflow scope + the level, Big Picture the default, Design Level on "aggregates" or "tactical design" | [`mode-event-storming.md`](references/mode-event-storming.md) |

Loads beyond the mode's reference:

- `contexts`, `event-storming`: [`domain-calibration.md`](references/domain-calibration.md).
- `event-storming`: [`board-models.md`](references/board-models.md) and [`event-storm.schema.json`](references/event-storm.schema.json).

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.
- `Domain Map` (default `docs/DOMAIN-MAP.md`), `Ubiquitous Language` (default `docs/UBIQUITOUS_LANGUAGE.md`) and `Roadmap` are Project Document Index entries.
- **Gates.** At each gate the mode reference names, present the proposal back: recommendation first, a one-line rationale, the real alternatives, and room for free-form input.
  - The asking turn ends on the question, never on a report of what was produced: use the host's structured user-input tool wherever it holds the turn for the answer, otherwise the reply.
  - Never proceed on an unanswered gate.
    A suggested or preselected answer or detailed `INPUT` is not confirmation.

### Subagents

- Start each subagent with no inherited conversation history.
- Use the named role if installed, else a generic subagent on the session's model and effort.
- Never pin the model or effort in the prompt.
- To keep templates out of this context, have a `worker` subagent invoke the `andthen:init` skill with `seed <Index entry>` and the content for each document the run must create.
  - `Domain Map` or `Ubiquitous Language` on its first write.
  - `Models` on the first board.
  - `Product` on the first Proportionality answer.

## Workflow

### 1. Select the mode

Name the mode from the table in one line so the user can redirect.

- Ask only about missing **Required input** or ambiguous intent (no match or no dominant match).
- For an unspecific request, ask and preselect `contexts` if the `Domain Map` has classified subdomains, otherwise `subdomains`.
- Without classified subdomains, run `contexts` as `subdomains,contexts`.

**Gate** – modes and inputs settled, with answers to any questions asked.

### 2. Read the context

Use the **Project Document Index**.

- Read `Learnings` except in `glossary`.
- Read `Decisions` and its linked ADRs.
  Treat the ADR index and Still Current notes as settled, naming the decision and new evidence for any recommendation to reopen it.
  In `glossary` use ADRs only as term sources.
- Read `Architecture`, `Domain Map` and `Ubiquitous Language` when present.

For `subdomains` and `contexts`, **Anchor on the `Product` document's Proportionality facts**.

- In an attended run with missing facts, ask for all three in one question before recommending.
  Record answers under Proportionality, using `unknown` for unanswered items.
- Under `--auto` with missing facts, report the missing anchor without asking or writing to `Product`.
- Drop or flag classifications and context sizes the facts cannot support or a standing technical non-goal forbids.
  Cite the anchor (`flagged: exceeds stage prototype in docs/PRODUCT.md`).

Ground both modes in the `Product` value propositions and seed them from any matching board under `Models` in `event-storms/`.

- **Greenfield** – use a PRD, hand-written `intent.md` or the user's narrative.
- **Brownfield** – use `Architecture`, module boundaries, persisted entities and cross-module API calls.

Read each selected mode's reference and its additional files from **Input**.

### 3. Run the modes

Follow each reference in declared order, reusing earlier results.

**Gate** – each selected mode has completed its workflow and has the material its Output requires.

### 4. Filter the findings

Skip this step unless `contexts` or `event-storming` ran.

Dispatch a fresh reviewer subagent as `Findings Filter reviewing domain findings and recommendations`.
Pass the reviewer

- paths to read – [`review-calibration.md`](../../references/review-calibration.md) § Findings Filter and `domain-calibration.md`,
- domain, project description and primary language,
- scale and stage from `Product` Proportionality where available,
- mode and scope, tagging each finding in a chain by mode,
- only findings and recommendations, excluding everything the user confirmed at a gate.

Ask the reviewer to apply the filter to each item.

1. What collected evidence or named framework supports it?
2. Are severity and confidence proportional given the project's constraints and plausible alternative boundaries or classifications?
3. Does it fit the project's scale, maturity and team capability?
4. Would acting on it improve the model in practice?

**Gate** – receive the reviewer's `Filter summary` line and apply its verdicts before writing the report.

### 5. Report

Present each mode's Output.
For `contexts` and `event-storming`, save the report per **Output** below.

### 6. Record learnings

After `contexts` or `event-storming`, append emerging traps or anti-patterns to `Learnings` if its header admits them.

## Output

Each mode writes one record subject to its own gates.

- `subdomains` – `Domain Map` sections Subdomains, Relationships, Worked Example and Open Questions
- `contexts` – `Domain Map` sections Bounded Contexts and Integration Patterns
- `glossary` – `Ubiquitous Language`
- `event-storming` – board under `Models`

If `contexts` or `event-storming` ran, write one report in `OUTPUT_DIR`.
When both run, combine them under one Executive Summary and one merged `How to Read This Report` legend.
Keep each mode's remaining sections intact, labeled by mode in declared order.

- Name the file `<scope-or-topic>-domain-<agent>-<YYYY-MM-DD>.md` for the domain, workflow or topic analysed.
- Use the executing agent's short name (`claude`, `codex`, else `agent`) for `<agent>`.
- On collision, use the next suffix (`-2`, `-3`, …).
- Print the path relative to the project root.

## Follow-up

Close on the first case that applies, with one `Next (fresh session):` line where it gives a command.

- **`contexts` first registered the Bounded Contexts, with a named feature, local `Roadmap` item or tracker queue** – the `andthen:clarify` skill in `--mode feature` on the named feature or first local item.
  Tracker queue – follow [`project-document-templates.md`](../../references/project-document-templates.md) § ROADMAP.md's note only.
- **The report or record points to a mode not yet run, or another skill** – that invocation, as it prints it.
- **A fork the analysis surfaced, to settle and record** – the `andthen:decide` skill on it.
