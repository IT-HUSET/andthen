# Domain – Event Storming Mode

Run a Brandolini event-storming session that produces a textual report and the typed board it describes (`board-models.md`, kind `event-storm`).

## Rules

Step 1 (scope + level) and Step 2 (event harvest) are the gates.
An unattended run bypasses the gates and records each assumption as a hotspot whose label is its `ASSUMPTION:` line.

## Workflow

### Step 1 – Scope and Level
Confirm the topic and Brandolini's level – Big Picture, Process Modeling, or Design Level.

- **Greenfield** – drive the session from a PRD, a hand-written `intent.md`, or the user's narrative description of the workflow.
  Keep the timeline shallow and surface hotspots aggressively, because the goal is to find the questions.
- **Brownfield** – drive the session from observed behaviour: existing endpoints, message contracts, persisted entities, and the `andthen:describe` skill's codebase outputs when available.

A board already under `Models` for the scope holds the user's earlier answers, so the session resumes it and changes it rather than replacing it.
The `Domain Map`'s Subdomains and Bounded Contexts, when it has them, are scope input.

### Step 2 – Harvest Events
List the events chronologically, in past tense.
An unexplained gap in the timeline is a question to the user, and an unanswered one is a hotspot, never a guess.

### Step 3 – Reverse the Narrative _(Process Modeling and Design Level only)_
For each event, name the command that caused it and the actor that issued the command.
A command with no clear actor is a hotspot.

### Step 4 – Policies and Read Models _(Process Modeling and Design Level only)_
For each pivotal event, name the policy that reacts to it and the read model the deciding actor consults.

### Step 5 – Hotspots and Pivotal Events
Promote contested transitions, vocabulary conflicts, and unanswered causality questions to hotspots.
Identify the pivotal events, those that mark a change in pace, ownership, or invariants, as the candidate boundaries between subdomains and aggregates.

### Step 6 – Candidates
Produce the level-appropriate output:
- **Big Picture** → subdomain candidates anchored on pivotal-event clusters, each with a one-line rationale.
- **Process Modeling** → workflow boundaries with the commands/events/policies they own.
- **Design Level** → aggregate candidates with the invariants that would force their state into one transaction, and each one's root entity, the other entities inside it, and its value objects.

### Step 7 – Emit the Board
Project the session into the `event-storm` model from `board-models.md`, matching the report's `meta.level`, `scope` and `source`:

- Include every sticky, flow and Step 6 candidate.
- Use lanes where the timeline splits by process or actor.
- When an unanswered question concerns a specific sticky, set the hotspot's `attachedTo` field to that sticky's ID.
- Carry each aggregate's `invariants`, `root`, `entities` and `valueObjects` into its candidate.

Check the board against `event-storm.schema.json` and `board-models.md`, and write it only when it holds, to the resumed board's file, else `event-storms/<slug>.json` under the `Models` location (see **Project Document Index**; default `docs/models/`), `<slug>` the kebab of the report's scope.
A failing board is not written: print the violations and fix the board, never the level.

Rewrite the file after each round whose board holds, so a watching viewer shows the board live.

## Output

Event-storming-mode report must include:

1. **Executive Summary** – level run, scope, and the one or two findings that change the conversation
2. **How to Read This Report** – sticky-note color legend, level explanation, pivotal-event marker convention

   Brandolini's color palette, stable across the report:

   | Color | Element |
   |---|---|
   | **orange** | Domain event (past tense) |
   | **blue** | Command |
   | **yellow** | Actor |
   | **lilac** | Policy |
   | **green** | Read model |
   | **pale yellow** | Aggregate _(Design Level)_ |
   | **pink** | External system |
   | **purple** | Hotspot |

   An external system gets a sticky when the integration is itself a step on the timeline, which is rare but valid beyond Big Picture.

3. **Event Timeline** – chronological, pivotal events marked; at Big Picture, each event with the actors involved
4. **Commands and Actors** _(Process Modeling and Design Level only)_ – unattributed commands flagged
5. **Policies and Read Models** _(Process Modeling and Design Level only)_
6. **Hotspots** – unresolved questions, conflicts, and risks
7. **Subdomain Candidates** _(Big Picture)_, **Workflow Boundaries** _(Process Modeling)_, **or** **Aggregate Candidates** _(Design Level)_ – one section per Step 6 output, anchored on pivotal events with rationale
8. **Recommended Next Steps** – a one-line trigger condition each:
   - Big Picture subdomain candidates → this skill in `--mode subdomains`
   - Design-Level aggregate candidates → the `andthen:plan` skill on the PRD or intent doc the session was driven from, naming the board's path, else the `andthen:clarify` skill on this report
   - vocabulary conflicts surfaced as hotspots → this skill in `--mode glossary`

The board file's path is printed with the report's.
