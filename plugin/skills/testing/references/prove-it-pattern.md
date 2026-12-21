# The Prove-It Pattern – Test-First for Bugfixes

Canon: Feathers (characterization tests), Beck (test-first, Red-Green-Refactor), the Beyonce Rule (Bender & Winters).

## Workflow

1. **Reproduce** – write and run a minimal reproduction as an automated test.
   It must fail with the reported symptom and identify the bug by name and message alone.
   When no test can reproduce the defect, classify the report before touching production code.
   - under-specified – ask the reporter for the missing conditions;
   - environmental – capture the data, config, or version as a fixture (a fixed clock, a seeded RNG, canned config);
   - non-existent – close the report with the passing test as proof.
2. **Fix** – make the minimum production change that turns the repro green.
   The rest of the suite must still pass.
3. **Refactor on green** – tidy the code this fix changed, plus Boy Scout tidies.
   A Boy Scout tidy is behavior-preserving cleanup in an edited function or doc section.
   - Elsewhere, limit cleanup to minor changes that are mechanical, touch only comments or docs, or have checks that would catch a mistake.
   - An obvious small bug in an edited function also qualifies with a test that fails first.
   - The minimum fix elsewhere to unblock a required check qualifies too.

   What no tidy can fix is reported.
4. **Keep the test**, renamed or relocated freely; the Anti-Cheat Invariant applies. A slow repro runs at the integration tier or behind a regression tag: slow beats absent. Gate: the regression test is named with its file.

## Characterization tests – for untested legacy code

When the bug sits in code with no coverage, pin current behavior with a characterization test before changing it. Then add the test asserting the *correct* behavior and watch it fail. Fix: the correct test passes and the characterization test fails, so delete or update it.

## Output contract

A `prove-it` report includes the **pre-fix failure output** (the exact message, not "it failed"), **the minimum change** that flipped it green, and **the retained regression test** by name and file. Without the first, the bug was never proven to exist.
