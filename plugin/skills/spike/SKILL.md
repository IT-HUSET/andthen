---
description: Answer a design question or prototype a feature end to end with throwaway runnable code. With --delusional, offer a bolder experiment that challenges a premise of the request. Trigger on 'spike', 'prototype this feature', 'which approach is feasible'. Screen mockups belong to the andthen:ui-ux-design skill and shippable code to the andthen:implement-fix skill or the spec-driven path.
argument-hint: "[--delusional] <design question | feature or user journey to try>"
---

# Spike

A **spike** answers exactly one design question with throwaway runnable code.

## Input

`$ARGUMENTS` names a design question, a feature, or a user journey to try.

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.

- **Evidence, not product.** Spike code **never merges and is never reused directly**. Reusing it would carry the shortcuts a spike is allowed to take – skipped tests, hard-coded inputs, ignored edge cases – into production.
- **The caller's checkout is not yours.** Other work – the user's dirty files, a concurrent session's edits – lives in the checkout you were invoked from, so the spike runs in its own worktree with every file-writing tool bound to that root. Never stash, clean, switch, or stage the caller checkout: a stash or `git add -A` there swallows work that arrived after you looked. If isolation cannot be established, stop before writing anything.
- **Exempt from testing and review discipline.** The code is throwaway, so the test-first, review, and coverage gates do not apply: optimize for reaching the answer fast.

## Workflow

### 1. Scope the question

For a feature or journey, propose one question that trying it would answer and the observation that would settle it.
For a named question, state the deciding observation.

Route requests that building cannot settle by what the caller needs:

- an under-specified or open-ended requirements question – the `andthen:clarify` skill;
- an architectural choice that analysis can settle – the `andthen:decide` skill;
- a mockup to judge screen or interaction design – the `andthen:ui-ux-design` skill.

With `--delusional`, name a premise the original question takes for granted and offer one bolder question that challenges it while preserving the caller's goal and constraints.
Say what becomes possible and what observation would rule the alternative out.

**Gate**: the caller has confirmed one question and its deciding outcome, choosing between the original and the alternative under `--delusional`.
An orchestrating skill's pre-named question needs no confirmation without `--delusional`.

### 2. Open the spike worktree

1. Derive a kebab-case `<slug>` from the question.
2. Create it: `git worktree add <caller-root>/.agent_temp/spike/<slug> -b spike/<slug>`. The directory is untracked, and the caller's own `.agent_temp/` ignore already covers it. Any failure stops the run with the verbatim git error before a byte is written.
3. Bind every tool to that root with the host's worktree mechanism when it has one (Claude Code's `EnterWorktree`); without one, write through absolute paths under the spike root. Confirm with `git rev-parse --show-toplevel` from inside that every write lands there.

**Gate**: `spike/<slug>` is checked out in its own worktree, every file-writing tool resolves paths under it, and the caller checkout is untouched.

### 3. Build and run

Build and run the smallest experiment that produces the deciding observation, including the whole feature journey when the answer depends on how its parts work together.
Capture the result or the failure you observed.

Commit the files the spike owns by path, bypassing repo hooks, since throwaway code must not fight them.
Run `git add <spike paths>`, then, as its own command, `git commit --no-verify -m "spike: <question>" -- <spike paths>`, so an approval prompt shows one action.

**Gate**: the experiment ran and any spike code is committed on `spike/<slug>`.
Report the deciding observation, leaving any judgment that requires the caller to try the prototype to them.

### 4. Return and report

Remove the worktree and keep the branch: `git worktree remove <spike root>`, with `--force` only for build artifacts and scratch output that reproduce nothing. Report a removal failure; never work around it with a clean or checkout in the caller checkout.

**Gate**: the worktree is removed or its removal failure reported; `spike/<slug>` still exists, unmerged, carrying everything the Verdict's Evidence cites; the Spike Verdict is emitted.

## Output

```
## Spike Verdict

**Question**: <the one question>
**Answer**: <what running it established and any judgment left to the caller>
**Evidence**: `spike/<slug>` – run with `<exact command>`
**Caveats**: <what the spike did not cover; what would differ in real implementation>
```

For an interactive prototype, give paste-ready commands under **Evidence** to reopen the retained branch in a separate worktree, enter it and launch with sample data, then describe how to try the agreed journey.
If cleanup failed, use the surviving worktree in those commands.

## Follow-up

When the decision is load-bearing, register it durably so it outlives the branch: an ADR through the `andthen:decide` skill, or, for a FIS-local choice, the decision stated in the FIS prose it governs, through the owning `andthen:plan` skill. Register the *decision and its evidence pointer*, never the code.
