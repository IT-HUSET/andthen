---
description: Simplify code for clarity, reuse, and leanness (YAGNI) – reduce complexity, over-engineering, and comments that repeat the code while preserving exact behavior. Trigger on 'simplify this code', 'clean this up', 'refactor this'.
argument-hint: "[--auto] [scope: paths and/or description]"
---

# Simplify Code

Simplify the scope for clarity, reuse, and leanness, with behavior preserved exactly.

## Input

`$ARGUMENTS` minus flags is the scope: paths, a description, or both.

- `--auto` makes the run unattended: read [`unattended-runs.md`](../../references/unattended-runs.md) and follow it.

Every run reads [`verification-evidence.md`](../../references/verification-evidence.md).

## Rules

- Print each recommended skill invocation as a complete, paste-ready line in the host's syntax, including its target path or request and required arguments.
- **Boy Scout rule** – keep cleanup within the user's scope.
- Observable or exported removals are `behavior-affecting`: propose them, require explicit approval.
- **Architecture.** A cleanup that would move code across a component boundary the `Architecture` document draws belongs in the `andthen:architecture` skill first, not in this run.
- **Intent anchor.** When Step 1 read an Intent anchor, drop any cleanup it rejects – one contradicting a Non-Goal, implementing an outcome the artifact defers to a later story, or restructuring code the artifact chose a shape for – and record each in the completion summary as `dropped: <anchor> in <FIS path>`.

### Subagents

- Start each subagent with no inherited conversation history.
- Use the named role if installed, else a generic subagent on the session's model and effort.
- Never pin the model or effort in the prompt.

## Workflow

### 1. Scope & Baseline

1. Resolve scope in precedence order:
   1. The paths the arguments name.
   2. The files the description matches.
   3. The current branch diff against its base/upstream (fall back to `git diff HEAD`).
   4. Files named or edited earlier in this conversation.

   In an unattended run, stop when the diff or conversation fallback yields an empty or incoherent set.
2. Use the check commands the invocation supplies, else resolve them per `verification-evidence.md`, for this baseline and Step 4.
   A green result supplied for this tree is the baseline; otherwise run them and record the result.
3. The governing FIS is the Intent anchor: the one the arguments name, each FIS of a plan they name, else the one discoverable for the scope's paths. Read its `What We're NOT Doing` and `Architecture Decision` sections, and the PRD or `Product` document only where it cites them.

### 2. Analysis

**Reuse** – existing utilities, helpers, and project primitives that replace new or hand-rolled code, and divergence from the codebase's dominant pattern for the same job.

**Quality** – stringly-typed code where a domain type exists, and dead code.
Dead code and unused exports count only when the project's analyzer or a structural search proves them unused – a text grep does not.

**Efficiency** – no-op updates, needless pre-checks, unbounded structures, uncleaned listeners, and overly broad reads.

**Necessity (YAGNI)** – generality with no current requirement, guards for states already excluded by types, caller contracts, or upstream validation, and tests that duplicate the same intent, boundary and failure sensitivity, or assert implementation rather than behavior.

Remove only complexity proved inert across its real boundary. One caller or overlapping coverage is not proof (Chesterton's Fence).

**Comments**

- Delete a comment a reader could write from the adjacent code alone, which for a doc comment is its declaration and never the body, because it repeats the code and drifts from it.
- Cut a story, task, or finding ID of a plan, spec, or review report out of a comment and keep what else it says, because those documents are deleted when the branch ships.
- Everything else stays: a reason, a constraint or trap, a contract the signature leaves open, a comment a project guideline requires, a licence header, and anything a tool or the running program acts on.

No check catches a wrong deletion, so a comment you cannot classify stays.

Delete a restating comment even where restating comments are the codebase's dominant pattern.

Proceed with the conservative, lowest-risk subset.
Defer risky or scope-widening items, and any item in code no baseline check exercises, because a green re-run proves nothing there.
A Comments item changes no code that runs, so it waits on no check.

### 3. Simplification

For large or separable scopes, use parallel implementer subagents by lens or path, each returning its changed paths and the items it deferred.

**Gate**: approved `behavior-affecting` removals have their tests and callers updated.

### 4. Verification

After any edit, re-run the checks the baseline ran.

**Gate**: every previously green check passes with no new lint or type errors.
Report a check that already failed at the baseline, and leave it unfixed.
Undo a cleanup that breaks a check.

## Output

Commit the verified change per `verification-evidence.md` § The commit rule.
The completion summary names the commit, what was applied and deferred, each `dropped:` item, `Intent Context: none discoverable` when no anchor was found, and the verification evidence per `verification-evidence.md`.

## Follow-up

Run standalone, a substantial change ends on a `Next (fresh session):` line invoking the `andthen:review` skill over the changed paths.
