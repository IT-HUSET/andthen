# Levels and Strategy – Writing the Testing Strategy Document

Canon: Farley's feedback economics, Fowler's pyramid critique, *Software Engineering at Google* on coverage and flaky tests.

## Workflow

### 1. Establish current practice

Read the test tree, `Key Dev Commands` Testing rows, CI workflow and `Product` Proportionality facts.
Size the before-merge bar to stage and scale.
If the facts are absent or `unknown`, say so and use what the project already runs.

### 2. Ask about unresolved decisions

Ask the user only what step 1 left open, in one round with a recommendation per question.

- Which areas and journeys would cost most if they failed silently?
  Give them named tests and reserve the few E2E journeys for them.
- Is test-first required?
- What coverage gate, if any, applies to changed lines?
- What mutation gate applies to changed files?
  With no mutation tool already in use, set no gate because a full run is slow.
- Who may approve quarantining a flaky test, and for how long?
- When conventions conflict, which wins?
- With no tests yet, which framework?

**Gate** – every question is answered.
A reply of "default" accepts all recommendations.

### 3. Write the Testing Strategy

Create a missing document per the Index preamble.
Link to `Key Dev Commands` without copying commands, because copies drift.

- **Levels In Use** – when each applies, where scenario tests enter, how to reach that entry in-process and which boundaries use real dependencies or fakes.
- **Framework and Fixture Conventions**
- **What Must Have a Test Before Merge** – include the step 2 answers.
- **Known Gotchas**

**Gate** – update only sections this run learned something about, leaving all others byte-identical.

## Level budgets

| Level | Time budget |
|---|---|
| **Unit** | Milliseconds; thousands in seconds. |
| **Integration** | 100ms to a few seconds; hundreds in a minute or two. |
| **E2E** | Seconds each; dozens take minutes. |

**Farley's caveat**: integration slower than a couple of minutes stops developers running it locally – parallelize, or demote some to unit.

## Coverage ranking

Rank by the blast radius of a silent failure (money, data loss, security, legal, user-visible correctness) against change frequency:

- high blast radius, high change – first, integration-heavy;
- high blast radius, low change – next; unit may suffice when the logic is dense;
- low blast radius, high change – lightly;
- low blast radius, low change – left to types and lint.

Structural risk (deep inheritance, many callers, cycles) and irreversibility (durable-state mutation) move a target up.
