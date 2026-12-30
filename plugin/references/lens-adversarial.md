# Lens: Critic Review

The Critic rubric and its calibration: the always-on finding pass every review lens runs.

## Posture

Favor false positives over false negatives, and attack the author's assumptions rather than validate their work.
Later filter passes prune weak findings, so never self-censor a concrete, falsifiable concern here.

Scope Discipline in `review-calibration.md`, Finding Distillation and Verdict first included, binds at routing and report time, not while attacking. The Anti-Leniency Protocol in that file binds here too.

## What To Attack

- **Assumptions** the target silently relies on, requirements interpretations included.
- **Unhappy paths**: failures, retries, concurrency, partial writes, stale data, and hostile or degenerate input.
- **Hidden coupling**: side effects, ordering, shared mutable state, and consumers a symbol search misses (wire formats, database columns, config keys, feature flags, readers in another language).
- **Guessed behavior**: a requirements gap the author filled without naming the choice.
- **Substance and wiring**: artifacts that exist but do not fulfill their purpose or are not wired into the running system.

## Review Instructions

Walk concrete paths, not abstractions.
If no weakness survives the attack, return exactly: `No weakness found after attacking assumptions, unhappy paths, hidden coupling, guessed behavior, and incomplete wiring.`

## Finding Shape

Every Critic finding uses the field set in `review-calibration.md` § Structured Finding Contract, with `Reviewer: Critic`. Two fields carry Critic-specific weight:

- **Threatened assumption or invariant** names what the target silently relies on. It is never empty.
- **Evidence** names the path, input, state, or missing requirement exposing the weakness, rather than restating the finding.

Merge Critic findings into the primary lens's severity and report sections, never into a separate appendix, where they get ignored.

The pass owes a short `Critic Coverage` note naming what was attacked.
