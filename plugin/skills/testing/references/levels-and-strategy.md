# Levels and Strategy – Writing the Testing Strategy Document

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
  With no mutation tool already in use, set no gate.
- Who may approve quarantining a flaky test, and for how long?
- When conventions conflict, which wins?
- With no tests yet, which framework?

**Gate** – every question is answered.
A reply of "default" accepts all recommendations.

### 3. Write the Testing Strategy

Create a missing document per the Index preamble.
Link to `Key Dev Commands` without copying commands.

- **Levels In Use** – when each applies, where scenario tests enter, how to reach that entry in-process and which boundaries use real dependencies or fakes.
- **Framework and Fixture Conventions**
- **What Must Have a Test Before Merge** – include the step 2 answers.
- **Known Gotchas**

**Gate** – update only sections this run learned something about, leaving all others byte-identical.

## Coverage ranking

Rank by the blast radius of a silent failure first, then by change frequency.
Structural risk and irreversibility move a target up.
Leave low blast radius with low change to types and lint.
