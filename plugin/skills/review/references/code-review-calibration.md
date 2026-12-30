# Code Review Calibration

Severity calibration for code and implementation review, applied after `review-calibration.md`.
The Findings Filter's withdrawal floor may cite an example a finding clearly matches.


## Severity Calibration

### Critical

**is NOT Critical (common over-escalation):**
> Missing input length validation on the admin-only internal configuration endpoint `/admin/settings`. Only accessible to authenticated admin users behind VPN.

Medium, because exposure is low (authenticated admins, VPN-only).


### High

**is NOT High (common over-escalation):**
> `console.log("debug: user data", userData)` left in the registration handler. The log contains the user's name and email.

Medium, because server stdout is not a data breach, unlike the client-side console.

**IS High:**
> The search results component fetches every matching record – no `LIMIT`, no cursor, no pagination UI. It works on the 50-row demo fixture, and the `Product` document's Scale fact states 2M+ records. – `components/SearchResults.tsx:23`, `api/search.ts:15`

An anchored cardinality the code cannot survive is a functional gap that surfaces only in production.

**is NOT High (common over-escalation):**
> The `UserProfile` component re-renders on every keystroke in the search bar. No memoization.

Low, because no profiling or performance requirement shows a cost.


### Completeness and wiring

A stub on a required path is a completeness gap; an aspirational TODO on working code is not, and missing tests are a coverage finding instead.

Exported-but-never-imported is a wiring gap; wired at a coarser level than someone wanted is a design question.


## False Positive Traps

Patterns that look like code issues but are not:

1. **Framework conventions mistaken for missing code** – verify whether the framework provides the behavior, such as file-based routing, before flagging its absence.
2. **Intentional trade-offs recorded in an ADR, the Decisions register, or an earlier comment** – check the decision records before escalating a design choice.
   A code comment the change under review adds to justify itself is the claim under test, not evidence, and withdraws nothing.
3. **Test utilities flagged as stubs** – a fixture is intentionally minimal.
4. **Optional features flagged as missing** – a gap maps to an actual requirement.
