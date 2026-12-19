# Decisions: Packaging and measurement

Rationale, evidence, history, and reopen conditions for the **Packaging and measurement** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## AndThen owns the artifact contracts; downstream tooling owns its views

The `scripts/fixtures/renders/` corpus carries its owner routing. A downstream viewer's own views include its boards and atlas. ADR-027 holds the rest of the rationale.

The trade-off visual gets no render gate, unlike `visualize`, because it stores nothing and the answer still comes through the question. Reopen it when a run's visual shows scores that differ from its matrix.

## No tests inside the plugin directory

Reopens only if a host gains an install-time exclude.

## Codex does not substitute `${CLAUDE_PLUGIN_ROOT}` or `${CLAUDE_SKILL_DIR}` in skill text

Skill-root-relative paths work because both hosts announce that root; `../../references/<name>.md` is for a canonical, `<skill-dir>/scripts/<name>` for a bundled script.

Reopens if the Agent Skills spec standardizes a path variable; upstream `openai/codex#35702` asks for Claude-compatible aliases.

## Leanness is measured per consuming path, and dedup never creates a reference file

One 40-word sentence copied into five skills costs less than five links to an 850-word canonical.

## An added instruction needs a cause, and a requirement is none

Of the 36 additions to 1.6.0 that passed the Decision Rule, 18 sat off the main path and passed as silent, most on runs from research sessions staged on 2026-12-15, and five rule systems built from passing units were rewritten whole afterwards (2026-12-19).
The same day the maintainer dropped counting runs: a silent failure on the main path lost its exemption from evidence, and the evidence is that the model likely needs the text, not a number of runs.

Reopens if skill text cut as off the main path is missed in real use more than once.
