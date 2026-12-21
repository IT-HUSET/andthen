---
description: UI/UX design – research, design systems, wireframes, clickable mockups, singly or chained; validating a built UI is the andthen:visual-validation skill. Trigger on 'design this', 'create a design system', 'wireframe this feature', 'mock up these screens'.
argument-hint: "[--auto] [inputs/path]"
---

# UI/UX Design

Design tokens, wireframes, Mockups, and style decisions are the canonical reference for every target platform (web, mobile, desktop); platform-specific implementation happens downstream.

## Input

`ARGUMENTS` is `$ARGUMENTS` minus flags and any revision request meant for planning.

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.

`Design System`, `Wireframes`, and `Mockups` are Project Document Index entries.
A first write to one of them at its default adds its Index entry through a `worker` subagent that invokes the `andthen:init` skill with `seed <Index entry>`.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

### Subagents

- Start each subagent with no inherited conversation history.
- Use the named role if installed, else a generic subagent on the session's model and effort.
- Never pin the model or effort in the prompt.

## Workflow

### 1. Resolve the mode

Match `ARGUMENTS` in any language.
Take `REQUIREMENTS` from `ARGUMENTS` as an inline description, file path or PRD reference.

| Mode | Triggers | Required input | Reference |
|------|----------|----------------|-----------|
| **research** | "user research", "journey map", "information architecture", "competitive analysis", "flows" | feature requirements, a PRD, or a problem statement | Step 2 below |
| **design-system** | "design system", "style guide", "design tokens", "component styles" | `REQUIREMENTS` | [`mode-design-system.md`](references/mode-design-system.md) |
| **wireframes** | "wireframes", "sketch the screens", "page layouts", "low-fi" | `REQUIREMENTS` | [`mode-wireframes.md`](references/mode-wireframes.md) |
| **mockups** | "mockups", "hi-fi", "clickable", a prototype of screens or flows | `REQUIREMENTS` | [`mode-mockups.md`](references/mode-mockups.md) |

Select the requested sequence or the sole or dominant match.
Apply **Level** to that selection before running it.

**Level** depends on whether `DESIGN.md` exists at the `Design System` location or an earlier mode writes it.

- Screens without a specified level or a requirements source alone → mockups with a design system, otherwise wireframes.
- Mockups requested without a design system → wireframes.
  Explain in the mode announcement that mockups need the design-system mode first.

Ask only for missing required input or unresolved intent (no match after applying **Level**, or competing matches without a dominant intent or explicit sequence).
Clarify an ambiguous "prototype" because working code belongs to the `andthen:spike` skill.

**Gate** – once modes and inputs are settled, announce the modes and why in one line so the user can redirect.

### 2. Run the mode

Read and follow the selected references from the table in the requested order, each mode feeding the next.

**Research** – identify users, pain points, flows and constraints, and define the information architecture.

- **Job-to-be-done** – one sentence: what the interface must make easy.
- **Primary journeys** – the 2–5 flows carrying most of the value, each an ordered list of user intents and system responses.
- **IA sketch** – the hierarchy and navigation model; prefer shallow, legible hierarchies.
- **Constraints** – accessibility (tap targets, contrast, focus, safe areas), platform, performance, localization length.
- **Open questions** – the few decisions design cannot proceed without, or `none`.

**Research gate** – all five outputs are written.

## Output

Name each mode's artifacts by path; a multi-mode chain does so in one session summary.

## Follow-up

Close on one `Next (fresh session):` line for the first case that applies, never a menu:

- **The run ended on research with open questions** – the `andthen:clarify` skill on the requirements source, or the problem statement, with: `<the questions>`.
- **A design system, with no screens designed yet, drawn from a PRD whose `Decisions Log` puts design before planning** – this skill on that PRD.
- **A design system, wireframes, or Mockups drawn from a PRD or other requirements document** – the `andthen:plan` skill on it.
- **Otherwise** – no line: a next mode runs here, since research findings live in this conversation.

When the input came with a revision request, add that request and the design paths to the `Next` line, because the `andthen:plan` skill must plan on them, never on the PRD alone.
