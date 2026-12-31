# Decisions: Evals

Rationale, evidence, history, and reopen conditions for the **Evals** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## Eval cells run the plugin, not the operator

Excluded from `~/.claude`: the user `CLAUDE.md`, output style, and MCP servers. A run is staged outside the repo so the repo's `CLAUDE.md` does not load either. The operator's rules made a cell measure them instead of the plugin (2026-09-24 `plan` cells). The roles are committed as project agents and stay because subjects without a `reviewer` ran critics as general-purpose at high effort. Codex keeps only what DartClaw's pinned state dir forces.

## A red eval cell needs a second red to block

45 full runs on 25–30 December 2026 dispatched 2745 cells. 95.3% passed, yet 2 runs were all green, at about 2760 USD list price. In the 29 runs since 28 December, 41 of 60 red cells failed on wording or placement, 12 on core behaviour and 7 on the harness (one reader's classification), and 5 of 56 were red again in the next run. Each red had led to a skill or rubric edit, which the next full run answered with other reds.

The suite went from 54 to 44 cases. `exec-plan-triage` came back on 2026-12-31 with its handover criterion and oracle only, because a discovery that never reaches the next story's FIS gets that story built wrong and no other case proves the handover. Both red runs among its 13 retained had failed on the suggested next command, not the handover. The Testing Strategy lists only the promises an eval proves, because rows marked as unproven read as a backlog nobody meant to work off.

Rejected: a pass-rate threshold, because it lets the same case fail in every run, and one rerun, because it cannot tell a flaky case from a broken one when the attempts disagree.

A cell that passes first time is not rerun, so a defect that shows in a third of attempts blocks only about two full runs in ten. `FLAKY` stays in the report for that reason.

Reopens if a release ships a defect that a case had shown as `FLAKY`, or if full runs stay red without a confirmed failure.

## `claude plugin eval` is not the eval harness

Long journeys cannot run in it. Wanted instead: baseline cells inside the DartClaw harness measuring core journeys against no plugin.

Reopens if plugin eval gains code graders or a second host.
