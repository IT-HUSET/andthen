# Artifact fixture corpus

One minimal, real-shaped artifact per type in the table below, plus one sample of the notes payload a
viewer sends back. Downstream tooling pins this directory by AndThen tag and renders these files to
check conformance; `tests/test_fixtures.py` reads the table, so a new type ships with a fixture here
and a row below, or the suite fails.

The **owning skill** is the skill that maintains the source artifact; it heads a notes payload. **Where
notes go** is what that owner does with them.

| type | fixture | owning skill | where notes go |
|---|---|---|---|
| `prd` | `prd.md` | `andthen:clarify` | `andthen:clarify` amendment context, or conversational input to a fresh `andthen:plan` run |
| `plan` | `plan.json` | `andthen:plan` | `andthen:plan` on the plan's source, saying what changed, `andthen:exec-plan` execution caveats, or `andthen:review --mode gap` |
| `fis` | `s01-harden-the-session-cookie.md` | `andthen:plan` | `andthen:plan` pointed at the FIS, saying what changed, standalone or plan story, or `andthen:exec-plan` execution context inlined beside the spec |
| `intent` | `intent.md`, `intent-intake.md` | `andthen:clarify` | `andthen:clarify`, which folds an intent doc into the PRD, or amends it under `--brief` |
| `product-vision` | `product-vision.md` | `andthen:clarify` | `andthen:clarify`, which amends the vision document |
| `review-report` | `review-report.md`, `review-report-mixed.md` | `andthen:review` | `andthen:implement-fix` for actionable findings, or `andthen:review` for re-scoping |
| `tradeoff` | `tradeoff.md` | `andthen:decide` | the next `andthen:decide` run |
| `adr` | `adr.md` | `andthen:decide` | the next `andthen:decide` run |
| `architecture-review` | `architecture-review.md` | `andthen:architecture` | the next `andthen:architecture` run in `--mode review` |
| `domain-map` | `domain-map.md` | `andthen:domain` | the next `andthen:domain` run in `--mode subdomains` or `--mode contexts`, whichever owns the annotated section |
| `contexts` | `contexts.md` | `andthen:domain` | the next `andthen:domain` run in `--mode contexts` |
| `fitness` | `fitness.md` | `andthen:architecture` | the next `andthen:architecture` run in `--mode fitness` |
| `decompose` | `decompose.md` | `andthen:architecture` | the next `andthen:architecture` run in `--mode decompose` |
| `event-storming` | `event-storming.md` | `andthen:domain` | `andthen:domain --mode subdomains` (Big Picture), or `andthen:plan` on its source PRD with the board's path (Design Level), else `andthen:clarify` on the report |
| `event-storm` | `event-storm.json` | `andthen:domain` | the next `andthen:domain` run in `--mode event-storming` |
| `architecture-model` | `architecture-model.json` | `andthen:describe` | `andthen:domain --mode contexts` or `andthen:architecture --mode review`, or `andthen:describe --model` for model corrections and regeneration |
| `ubiquitous-language` | `ubiquitous-language.md` | `andthen:domain` | `andthen:domain --mode glossary`, which merges glossary corrections into the document |
| `pr-description` | `pr-description.md` | `andthen:ship` | conversational input to a fresh `andthen:ship` run on the branch |

`visual-review-notes.md` is the notes payload in the exact shape a viewer copies or sends: the H1 names
the owner and the artifact path, each `## Section:` block carries one section's heading verbatim, notes
are `- ` bullets in creation order, and a multi-line note continues with two-space indentation.

The two review reports follow the `andthen:review` skill's `references/report-template.md`, which
`tests/test_review_report.py` checks them against: `review-report.md` is a single-lens code report with the
always-present header fields, `review-report-mixed.md` a remediated follow-up review over a code, gap, and security
chain, carrying `Resolved chain`, `Follows`, `Remediated`, the lens-conditional sections, and the one
`## Verdict` section a mixed report has.

`pr-description.md` is a pull request body `ship` writes. It carries the visible
`## Decided without asking` table and ends on the `## Ship summary` section, both in the shape
`plugin/skills/ship/references/pr-section.md` fixes, which `tests/test_fixtures.py` checks it
against. `prd.md` carries the template's `#### FRn:` Feature Specifications that section's requirement IDs
name, and the `> **Shipped**:` line `ship` stamps when it deletes a plan; `plan.json` is a finished plan
whose bundle stayed, so it carries the `shipped` marker instead. Each is a sample of its own type, not one
consistent history.

The two model `.json` fixtures are sample documents for a downstream renderer; nothing in this repo
validates them; their shape contract is the `*.schema.json` shipped beside its prose reference in
`plugin/skills/describe/references/` (`architecture-model`) or `plugin/skills/domain/references/`
(`board-models`, for the `event-storm` kind). `plan.json` is also read by
`tests/test_audit_cookbook.py`, which pins its `schemaVersion` against `plan.schema.json`, and by
`evals/test_checks.py`, which runs the eval plan validator on it. Change a fixture
and run every suite that reads it.
