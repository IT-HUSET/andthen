---
description: Compact the conversation into a handoff document a fresh session resumes from – before `/clear`, when low on context, at a session boundary. Trigger on 'handoff', 'wrap up for resume', 'fresh start'.
argument-hint: "[what the next session will focus on]"
---

# Hand Off Conversation to a Fresh Session

Route the session's durable fragments to their homes, then write the document a fresh agent resumes from cold.

## Input

`$ARGUMENTS` is the optional focus for the next session (`FOCUS`).

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Reference, don't duplicate.** Point to artifacts named in the **Project Document Index** by path; the next session reads them directly.
- **Redact secrets; omit when unsure.** Tokens, keys, credentials, PII, and shell output that may carry them become `[REDACTED:<kind>]`, or the entry is dropped, because `.agent_temp/` is not private.
- **No per-mutation confirmation.** Keep every write idempotent.
- **Compress to what changes the next session's decisions.**

## Workflow

**1. Triage by durability.** Bin each substantive fragment. Ends with every fragment in a bin.

| Bin | Examples | Where it goes |
|---|---|---|
| **Defensive knowledge** | "Watch out for X", error → root cause patterns, tooling gotchas with clear scope | One bullet under the fitting topic of the `Learnings` document, admitted against its header note; uncertain entries stay as recommendations |
| **Settled load-bearing choice** | A decision taken with no real alternative – no trade-off left to weigh, no ADR warranted | Recommend one bullet under the `Decisions` document's **Still Current** – do not auto-write |
| **Structural decision needing rationale** | "We chose X over Y because…" with real trade-offs and consequences | Recommend the `andthen:decide` skill – do not auto-create the ADR |
| **Transient context** | Open questions, hypotheses, things tried, failed approaches, a story blocked or stopped mid-way, next-session priming | The handoff doc itself |

**2. Apply durable mutations.** Write the `Learnings` bullets Step 1 admitted, creating the document per the Index preamble when it does not exist. Ends with every admitted entry a written bullet.

**3. Write the handoff doc** at the Output path with required headings.

## Output

Save to `.agent_temp/handoff/handoff-<UTC-ts>.md`, where `<UTC-ts>` is `date -u +%Y%m%d-%H%M%S`. Use this exact template:

````markdown
> Handoff context for a fresh session. May contain conversation excerpts – review before sharing or restoring.

# Handoff – <UTC-ts>

## Next session focus
<what changed, check results with evidence, uncertainty and next action with owner or none>
<optional FOCUS as a topic, omitting any blocked command>

## Where we are
<active feature, artifact and phase by path, uncommitted changes by file, current choices and sourced corrections separately>
<for delivery, confirmed stage, branches, reviewed and current revisions, changes since review, missing checks and approval scope>

## Open questions
- <each tied to a concrete next action where possible>

## Hypotheses & things tried
- <item>

## Pending durable writes
<Step 1’s recommendations, omit this section when empty>

## Recommended next skill
<next skill, or at a required stop, what waits, owner and evidence, with no start command>

## Index
- PRD: <path or omit>
- plan.json: <path or omit>
- FIS: <paths or omit>
- Review reports: <paths or omit>
- ADRs: <paths or omit>
- Ubiquitous Language: <path or omit>
````

Lead with the focus block and list applied mutations.

## Follow-up

Print the resume prompt as a fenced block the user pastes into a fresh session:

````text
Resume from .agent_temp/handoff/handoff-<UTC-ts>.md
````
