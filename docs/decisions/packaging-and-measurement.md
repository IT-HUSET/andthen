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

## Skill text says what and leaves the how

By 2026-12-30, 34 commits to `plugin/` since 1.5.0 had taken the shipped text from 81,745 to 78,514 words, although several set out to tighten it.
A cut that relied on the model's default needed an `eval compare` deciding no difference, and `evals/README.md` computes that verdict for two equal arms in 16% of runs at a 0.9 pass rate and 55% at 0.95.
Writers therefore reworded method text rather than remove it, and reviewers restored precision.

An `oracle` second opinion on 2026-12-30 backed the split and rejected rewriting each file from its contract: such a diff rewords every survivor and cannot be reviewed, and the contracts leave out behaviour such as `exec-plan`'s UI gate and `implement-fix`'s annotation order.
Hence delete first, reword second, and a fresh reviewer who restores only a lost what.

The first pass under this rule took every skill and shared reference to about 73,600 words, and the reviewers' restorations were nearly all a condition lost while regrouping, not a cut technique.

Rejected: a word target, which cost `clarify` and `now-what` behaviour earlier in 1.6.0, and dropping the ledger.

Reopens when behaviour cut as how is missed in real use, or an eval case confirms a failure that traces to such a cut.

## An added instruction needs a cause, and a requirement is none

Of the 36 additions to 1.6.0 that passed the Decision Rule, 18 sat off the main path and passed as silent, most on runs from research sessions staged on 2026-12-15, and five rule systems built from passing units were rewritten whole afterwards (2026-12-19).
The same day the maintainer dropped counting runs: a silent failure on the main path lost its exemption from evidence, and the evidence is that the model likely needs the text, not a number of runs.

Reopens if skill text cut as off the main path is missed in real use more than once.
