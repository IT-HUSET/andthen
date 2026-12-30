# Architecture – Advise Mode

Guidance for architectural questions, greenfield design, refactors, and mentoring, as text.
A question that needs a context map, a discovery session, or glossary work goes to the `andthen:domain` skill in `--mode contexts`, `--mode event-storming`, or `--mode glossary`.

## Rules

Every recommendation names the framework or principle driving it ("Per SDP (Martin) …"), what is gained and lost, and the counter-argument or the condition under which the principle bends.

Lenses:

- **Farley's complexity tools** name what a design costs, on two probes: what must be built or mocked to test the component, and which dependency lengthens the path from a change to confident production.
  A business release gate is not coupling.
- **CUPID** (Dan North) is an assessment lens: rate each property 1–5 with concrete observations.
- **DDD**, strategic and tactical, on the calibration's Boundary and Domain terms and its traps.
- **Deep modules** (Ousterhout) for in-process module, class, and public-API questions, on the calibration's Deep Modules terms.
- **Locality of Behaviour** (Carson Gross) weighs against separation of concerns at the same scope, on the calibration's hidden-behaviour trap.

## Output

The answer in its project context, with concrete examples from this codebase and its constraints, its implications and direct next steps.
For a design question, also the viable approaches assessed with the lenses, the recommendation, and how to validate it.
