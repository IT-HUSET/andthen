# Review Verdict Model

Unified severity scale and per-mode verdict/readiness definitions for every lens of the `andthen:review` skill; how a verdict renders is `report-template.md`.


## Severity Scale

| Severity | Meaning |
|----------|---------|
| **CRITICAL** | Security vulnerabilities, data loss, broken core behavior, contradictory requirements that make implementation impossible, or any issue that blocks shipping. |
| **HIGH** | Significant maintainability, performance, or correctness issues; major missing-requirement or implementation-drift gaps that need resolution before the work is considered done. |
| **MEDIUM** | Non-trivial quality, consistency, or clarity issues worth addressing – will cause rework or confusion if shipped unaddressed, but does not block release on its own. |
| **LOW** | Worthwhile improvements, polish, or cleanup. Safe to defer; address opportunistically. |


## Per-Mode Verdict / Readiness

These mean **FAIL** for each affected lens, regardless of score:

- a missing or disputed binding condition;
- a load-bearing check that failed on the reviewed change;
- a check or independent review that the target's `plan.json` requires and the reviewed change still lacks.

Any other check the review could not run, such as a fork PR's static pass or an unavailable scanner, is reported as not run and fails no lens.

### Gap mode (`--mode gap`)

| Dimension | Question | Threshold |
|-----------|----------|-----------|
| Functionality | Does it work correctly for specified requirements? | >= 7 |
| Completeness | Are there stubs, TODOs, placeholders, or missing features? | >= 9 |
| Wiring | Is everything connected end-to-end? | >= 8 |

When none of the FAIL conditions above applies, **PASS** requires all three thresholds.
Otherwise **FAIL**.

### Code mode (`--mode code`)

Severity counts plus a readiness verdict:

| Readiness | When |
|-----------|------|
| **PASS** | None of the FAIL conditions above applies, and there is no CRITICAL or HIGH finding and no group of three or more MEDIUM findings requiring rework. |
| **FAIL** | Anything else. Severity and the failing check stay in the findings and the evidence, so the verdict carries no level of its own. |

### Security mode (`--mode security`)

The code-mode scale: LOW/MEDIUM items are hardening and defense-in-depth opportunities, and a failing load-bearing security scanner is `FAIL`.

### Outcome mode (`--mode outcome`)

The code-mode scale, severity anchored by the lens's own § Severity. A PRD-side finding (`spec-stale`, `ambiguous-intent`) counts toward readiness only at CRITICAL or HIGH: below that it asks the user for a PRD decision, which no `--fix` round can make.

### Mixed mode (a resolved multi-lens set)

A PASS or FAIL per lens, and **overall readiness** `FAIL` when any lens fails, else `PASS`.
