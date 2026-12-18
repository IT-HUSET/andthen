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

**1. Triage by durability.** Bin each substantive fragment.

| Bin | Examples | Where it goes |
|---|---|---|
| **Defensive knowledge** | "Watch out for X", error → root cause patterns, tooling gotchas with clear scope | One bullet under the fitting topic of the `Learnings` document, admitted against its header note; uncertain entries stay as recommendations |
| **Settled load-bearing choice** | A decision taken with no real alternative – no trade-off left to weigh, no ADR warranted | Recommend one bullet under the `Decisions` document's **Still Current** – do not auto-write |
| **Structural decision needing rationale** | "We chose X over Y because…" with real trade-offs and consequences | Recommend the `andthen:decide` skill – do not auto-create the ADR |
| **Transient context** | Open questions, hypotheses, things tried, failed approaches, a story blocked or stopped mid-way, next-session priming | The handoff doc itself |

**2. Apply durable mutations.** Write the `Learnings` bullets Step 1 admitted, creating the document per the Index preamble if needed.

## Output

Save to `.agent_temp/handoff/handoff-<UTC-ts>.md`, where `<UTC-ts>` is `date -u +%Y%m%d-%H%M%S`.
Use the template below.
Keep the opening warning and `Next session focus`.
Omit empty sections and index only paths not already cited.

````markdown
> Handoff context for a fresh session. May contain conversation excerpts – review before sharing or restoring.

# Handoff – <UTC-ts>

## Next session focus
<the last result and the evidence of its checks, what is still uncertain, and the next action with its owner; or "none">
<next skill if applicable, or what waits – at a reading pause or for whose evidence – without a start command>
<optional FOCUS as a topic, omitting blocked commands>
<for plan work, the user's order and stopping point with any pause and last result shown, approvals with source and scope, working root, branch and tip>

## Where we are
<active feature, artifact and phase by path; each uncommitted file; current choices; each person's correction with its source, listed apart from the choices>
<for delivery, confirmed stage, branches, reviewed and current revisions, changes since review, missing checks and approval scope>

## Open questions
- <each tied to a concrete next action where possible>

## Hypotheses & things tried
- <item>

## Pending durable writes
<Step 1's recommendations>

## Index
- <remaining paths to requirements, plan, FIS, reviews, ADRs and Ubiquitous Language>
````

Lead the reply with the `Next session focus` section, then print one line per applied mutation.

## Follow-up

Print the resume prompt as a fenced block the user pastes into a fresh session:

````text
Resume from .agent_temp/handoff/handoff-<UTC-ts>.md
````
