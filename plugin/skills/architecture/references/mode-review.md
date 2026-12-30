# Architecture – Review Mode

Full architecture health assessment, graded against the calibration.

## Workflow

1. **Dependency graph and metrics** – over the packages or modules, in a monorepo or workspace every package and its declared dependencies.
   Measure per-package Ca, Ce, I, A, D, and LOC, plus mean cyclomatic complexity and CCD / ACD / NCCD where the tooling measures them.
2. **Structural checks** – assert the calibration's principles (ADP, SDP, SAP) and zones over the graph, and flag God Modules on the calibration's composite.
   When the tooling cannot measure complexity, a God Module candidate is recorded at `confidence` 50 or below with the missing measurement as its `verification_needed`.
3. **Connascence** – for the highest-coupling boundaries (top 3–5 by Ce or most frequently crossed), classify the connascence at each and score it with the calibration's formula.
4. **Anti-pattern scan** – entity trap, distributed monolith, information leakage, speculative generality, premature decomposition, convenience coupling, shallow module, pass-through layer, hidden behaviour, temporal decomposition.
5. **Deep modules** – when the scope targets one module, class, or public API, the calibration's findings and questions for such a scope.

## Output

`review-output.md`'s Report Structure, in its order.
