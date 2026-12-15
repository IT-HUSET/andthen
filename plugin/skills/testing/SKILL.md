---
description: Test strategy, coverage, and test authoring (test-first where required), including the Prove-It bugfix flow and FIS scenario → test mapping – suites at every level, E2E included. Trigger on 'write tests for this', 'TDD this', 'prove it with a test'.
argument-hint: "[--mode strategy|prove-it] [target/scope]"
---

# Testing

Prove each behavior where its caller acts, with no more tests than the proof needs.

## Input

`$ARGUMENTS` minus flags is the target or scope. `--mode strategy|prove-it` picks the mode, else the request's wording does; with neither, or when unclear, the mode is `write`.

- `write` (default) – author tests for behavior.
- `prove-it` – the bugfix flow: a failing test reproduces the defect before any production change.
- `strategy` – author the project's `Testing Strategy` document. It writes no tests.

Read and follow:

- `strategy`: [`levels-and-strategy.md`](references/levels-and-strategy.md), and for a question it asked that no one answered, [`unattended-runs.md`](../../references/unattended-runs.md) § Recording an assumption.
- `prove-it`: [`prove-it-pattern.md`](references/prove-it-pattern.md).
- Every mode, before choosing or binding a test command: [`verification-evidence.md`](../../references/verification-evidence.md).

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

`Testing Strategy` and `Key Dev Commands` are Project Document Index entries.

- **Prove-It before claiming a fix**: a failing test that goes green is the only proof.
- **Test-first where required**: where the request or the `Testing Strategy` document requires test-first, each test runs red, failing because the behavior it proves is missing, before the code that turns it green.
- **The `Testing Strategy` document** (default `docs/TESTING-STRATEGY.md`) names this project's levels, fixtures, before-merge bar, and gotchas. A convention it states is never re-derived from general testing theory.
- **A missing document**, or one silent on the level or convention in question, is named the way `verification-evidence.md` names a missing command. Apply the defaults below, and wherever the test work is reported, say what was missing and that the defaults stood in, because silent defaults read to the next agent as this project's own decisions.
- **Falsifiability** – removing the protected behavior makes its owning test fail. Before declaring coverage done, break the implementation and watch each test go red (a mutation tool the project already runs, scoped to the changed files, does this: each surviving mutant is a missing assertion); tests written after their code are where this slips most. Three shapes cause it:
  - **Tautological assertion** – the expected value comes from the code under test: its output, its logic re-derived, or a stub's canned value asserted back. Take it from the requirement or a hand-worked example; a characterization test (`prove-it-pattern.md`) pins current output on purpose and goes once the fix lands.
  - **Vacuous assertion** – it never runs (an un-awaited async test, a callback never called, a loop over an empty collection, a swallowed assertion error) or checks nothing a bug would change (a not-null where any value passes, an absence check on a fixture without the value).
  - **Success-only double** – a mock or fake that only succeeds, so the caller's error paths never run. Give it the real dependency's failure modes – errors, timeouts, empty or partial results, constraint violations – or use the real dependency.
- **Scaffolding goes.** A test this run wrote to drive or observe its implementation is scaffolding once a test entering where the caller acts catches the same break, because a suite of them reads as verification and catches nothing more.
  Delete it before the work completes, while it is green and only after watching that covering test go red for the break, and name each deleted test with its covering test in the report.
  A test a FIS `Proof` or `Verify` names, and a defect's regression test, is never scaffolding.
- **Anti-Cheat Invariant.** Tests guard against agent-introduced regressions only while they keep telling the truth. Never delete a test except with the whole surface it covers, as scaffolding, or as a characterization test once its fix lands. Never disable it (`.skip`, `xit`, `@Disabled`, equivalents) or pass by weakening assertions. A flaky test is reported, never skipped on your own call: quarantine happens only on a person's decision, per the `Testing Strategy` document. A wrong test is rewritten – wrong against its requirement, never because the code disagrees – and a test whose subject was intentionally removed is replaced with a test for the new behavior. A test a FIS `Proof` runs changes its assertions only to match its scenario's text, quoting the clause, or to follow a scenario amendment or a decision that outranks the text, recorded as a `spec-stale` DRIFT line naming the test.

## Workflow

`strategy` runs step 1, then follows its reference's Workflow in place of steps 2 to 4, applying their rubric.

1. **Read the `Testing Strategy` document and the `Key Dev Commands` rows**, per `verification-evidence.md`. Gate: each level, convention, and command the work binds to is stated there or named missing.

2. **Choose the entry, then the level.** A test enters where its caller acts, for an Acceptance Scenario where its When is performed, and runs the real wiring from there.
   A narrower entry is the exception, and the test's name or a one-line comment gives its reason: rules too dense to enumerate from the outer entry (pricing, parsing, date arithmetic), a branch the outer entry cannot reach cheaply (a partial failure, a race), or a defect reproduced where it lives.

   Level follows trust boundaries, not entry or file count. A **trust boundary** is a line you do not own the other side of at runtime – filesystem, DB engine, third-party API, browser event loop, OS. Crossing none is a unit test, one at a time is integration, many (usually with a browser or the full stack) is E2E. Of the levels the `Testing Strategy` document allows, pick the one crossing only the boundaries the behavior lives at: a UI scenario enters at its component in-process and adds a browser only for behavior that lives in the browser.

   The default is the sociable test: real collaborators, doubles only at trust boundaries. Behavior that lives at a boundary (a query, a file format) is proved against the real dependency, and an HTTP API through a contract test, since a fake of it proves the fake. E2E is reserved for journeys the business cannot ship without, because they cost minutes and rot fastest.

   A test whose label and boundaries disagree is slow, fragile, or proves nothing:
   - **"Integration" that is E2E** – crosses services, a browser, or a queue. Split it into contract tests at each boundary plus per-service integration.
   - **"E2E" that is unit** – asserts a value that never leaves the backend. Demote it.

   Rank what to cover by the blast radius of a silent failure and by change frequency. A global coverage percentage as a target is a vanity metric; uncovered changed lines are a real signal. Gate: each planned test names its entry and level, each narrower entry its reason, and no label disagrees with its boundaries.

3. **Author**, following the mode's reference where it has one. Every mode follows the design below. Canon, assumed known: GOOS (Freeman & Pryce), Dodds' Testing Trophy, Farley's diagnosability and friction-as-feedback, Beck's Test Desiderata.

   When adding or changing an acceptance test, cite the source of the behavior it asserts if that source survives merge: the PRD path and requirement anchor, the tracker issue and relevant clause, or the governing ADR.
   Cite once at group level when the source applies to every test in the group.

   **Structure-insensitive: test behavior, not implementation.** A test drives the public interface and asserts what a caller observes, so only a behavior change turns it red; a structure-sensitive one looks identical while green. Any one of these signals means a rewrite:
   - reaching past the public interface – private members, internal state, collaborators the caller never sees;
   - assertions on internal call counts, unless the repetition *is* the behavior (retries);
   - a red bar after a rename, reorder, or extract-method;
   - assertions on output formatting nothing downstream consumes.

   **An Arrange block outgrowing Act and Assert combined** means one of three things. Stubs stand where real collaborators belong: use them, promoting to integration when they cross a boundary. The unit carries too many responsibilities: split it. Or the setup belongs in a named fixture (`a_customer_with_overdue_invoices`, not `setup_db_with_data_3`).

   **Mocks.** Mock at system edges only – filesystem, network, clock, randomness. A repository may be an in-memory fake for its callers. Never mock the unit under test: needing to means the unit was mis-identified.

   **Snapshots** need explicit per-file updates, never `--update-all`, because bugs sail through rubber-stamped updates.

4. **Prove.** Reuse the project's framework; a new test tool must run in CI without extra ceremony. The run-one-test row of `Key Dev Commands` is the invocation a scenario `Proof` binds to. Gate: every test went red with its behavior removed, then green with it restored.

   **FIS scenario → test mapping:**
   - Reuse a bound `**Proof**:` only when its target resolves and runs; its annotated state then overrides the mode's initial state. Its name stays, because its selector is the binding.
   - Name a new scenario test for the behavior in the scenario's words.
     Keep FIS paths and local IDs out of the test because the bundle is normally deleted at ship.
   - A report, screenshot, or other documented artifact may support an unbound scenario, but is never a Proof binding.
   - Where nothing executable can observe the outcome, the FIS declares that with an `inspect: path:LINE` Proof rather than dressing an artifact as a test.
   - A purely visual case names that supporting artifact and routes to the `andthen:visual-validation` skill.

## Output

Behavior covered, the entry and level chosen and why, key tests added or updated, each deleted scaffolding test with its covering test, the red failure quoted for each test written test-first and for `prove-it`, each tidy with its file, the document path and sections written for `strategy`, pass/fail counts where available, and remaining critical gaps.
