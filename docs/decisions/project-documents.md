# Decisions: Project documents

Rationale, evidence, history, and reopen conditions for the **Project documents** bullets in [DECISIONS.md](../DECISIONS.md) § Still Current. Each decision is stated there; a section here holds only what would not fit its one line.

## Durable documents carry no size ceilings

A size count's blindness is why the ceilings, their `hard` form, `prune`, and the admission regexes all retired. A part read never applies to a document a task is checked against, because there it misses silently; it suits history or user-facing reference that pruning would damage. Sharding is by hand, one pointer line per shard, with no verb or size check, and a shard is opened when the task names its topic.

The numbers that are load-bearing live where they are used: the FIS oversize threshold in `plan` and the authoring guidelines, the 200-character glossary row rule in the Ubiquitous Language header.

Reopens on a document-growth failure the read-whole convention did not prevent, or a part read that missed what the task needed.

## The Cookbook holds prompt recipes, and no requirement is shown or proved there

The Cookbook doubled as the workflow reference from 1.0: 10.1k words at `v1.0.0`, 13.0k at `v1.5.0`, 14.7k before the cut, about half of them recipes.
1.6.0 added 1.7k of those as passages its story specs cited as proof (`inspect: COOKBOOK.md:<line>`), so each review round answered a finding with more Cookbook text.
The cut left 6.3k words: the recipes, the worked example in six steps, and the framework comparison, kept at the maintainer's word.

The workflow reference (one section, seven subsections besides the case study) went as duplicates of `README.md` § The workflow and the plugin reference.
Two became recipes (how a plan runs and ships, GitHub Projects as a roadmap), and README's document table gained the column saying what each document is changed through.
Five facts now stand in skill text only: Preflight offering `decide` for an answered fork, the ADR at a pivot during a build, review traps becoming lint rules or tests, frozen FIS prose, and the `full` tier on a single-FIS run.

The case study "Which deadline applies?" delivered FR2 of the PRD behind 1.6.0's story S02, which asked the Cookbook to show a promise followed across releases.
That medium and FR2's first criterion are withdrawn; its other two criteria are skill behaviour and stand.
The PRD was not amended that day, because `clarify` then moved a finished plan under `superseded/` (withdrawn the same day, [authoring.md](authoring.md) § `plan` has no re-entry handling); the three story specs that cite the Cookbook carry a `#### DRIFT` line until it is.

Rejected: a separate workflow reference file, since the README and the plugin reference already state it; a trimmed case study; a word-count test for the Cookbook ("No word count orders a cut").

Reopens on a workflow question users raise that neither the README nor the plugin reference answers.

## The Index entry catalog carries no Product Backlog or Changelog entry

No skill reads a backlog: a deferral stays in its PRD's `Scope > Out of Scope`, a put-off fix in Tech Debt, and a deferred part that could ship on its own also becomes a `Roadmap` line. A changelog would need a completion clause in `exec-plan` and `implement-fix`, not an Index entry.

## The `Roadmap` document is a flat queue of features not started, and `clarify` keeps it

Decided 2026-12-07 at the maintainer's word. Students on a course got stuck getting from `PRODUCT.md` to a first feature and keeping it small. A newcomer run of 1.4.2 confirmed it: "a booking app for a small yoga studio with a waiting list" became three roadmap themes, the first theme one PRD with 8 FRs and then 9 stories, and nothing offered a cut or said what came next.

The measure is the smallest part of the product that gives its users something on its own, wherever a feature is cut. "One pull request" sizes the delivery, not the feature, and "what must ship together to solve one problem" would not have cut the yoga case, whose PRD called everything the MVP. The phase template (success criteria, a milestone table, status) went, because a line that leaves when its PRD is written needs no status kept, and `init` stopped offering the document, because the product run creates it.

The queue may live in the tracker, decided the same day after a second opinion. The signal is the `Roadmap` Index entry itself, because it already declares where the document lives and can name the board, milestone or query in the project's words. Rejected: an `Issue Tracker` line (a second statement of the same fact; the existing `Backend:` line cannot carry it, because every GitHub project defaults to `gh`); a local `ROADMAP.md` draft filed to the tracker (it forces that line, an emptied file with no good state, and a second list after a declined filing); `now-what` reading the tracker for order (a new listing operation per backend). The user picks the item and starts `clarify` from its URL, not `plan`, because a roadmap item is a line, not settled requirements, and only from the URL does the PRD carry the issue that `ship` closes. Filing deferred parts as issues (a `tracker` verb `file`) waits for a team that asks: until then they stay in `Out of Scope`.

The maintainer cut the rest the same day for leanness, judging it special handling that current models do not need: a tracker `Roadmap` entry only means `clarify` writes no `Roadmap` document. The product run keeps its cut question and no longer closes on the first unbuilt theme, the feature run's close names no deferred parts, and `now-what` asks for no tracker item. The feature run's roadmap rule is one sentence (remove the line the PRD starts, add one per part deferred as a feature of its own), with no rule on where a line goes, its shape, or a PRD that starts no line, and the product run keeps an existing `Roadmap` document rather than reconciling it.

Reopens on a run where a feature cut by the measure still yields a plan too big to review as one, where the queue disagrees with what was built, where a prose `Roadmap` entry is not read as the tracker, or on a team that asks for the filing.

## Project conventions live in the community files that already hold them

Decided 2026-12-09 at the maintainer's word, after an `oracle` second opinion. The skills cited "the project's written convention for starting work" and a PR process with no home, and assumed work merges into the remote's default branch, which this repo breaks: it integrates into `develop` while GitHub's default is `main`, so on `develop` the feature-branch question never fired and `ship` without a named base targeted `main`. No run is cited; the need rests on what the text directed.

GitHub code search counts at a repository root (approximate, 2026-12-09): `CHANGELOG.md` 1.25M, `CONTRIBUTING.md` 694k, `ARCHITECTURE.md` 161k, `DEVELOPMENT.md` 32k, `RELEASING.md` 20k, `BRANCHING.md` 0.5k. GitHub treats `CONTRIBUTING.md` as a community health file at the root, in `.github/` or in `docs/`.

- **Key Dev Commands defaults to `DEVELOPMENT.md`**, because one file per role beats an AndThen-named file beside a project's own; a hand-written one gets the tier table merged in, never a `.discovered.md`. `Architecture` keeps the `.discovered.md` rule, because appending would put two system descriptions in one file. A `CONTRIBUTING.md` holding commands is a discovery source, not the entry's target, because a prose section without tiers would have every run report them missing.
- **A shared branch is the default or one the written convention names**, defined once in `verification-evidence.md` § The commit rule. Rejected: replacing "default branch" with one "integration branch", which stops the question firing on `main` where a patch may still land, and breaks the platform fact that closing links work only into the default branch.
- **Rejected**: a `### Git Workflow` section in the instruction file (an agent-only copy of what contributors need), a `BRANCHING.md` or `WORKFLOW.md` (no convention), indexing `RELEASING.md`, `CODEOWNERS` or `SECURITY.md` (no skill acts on them), and an `init` offer to draft branch rules in `CONTRIBUTING.md` from branch names (a minority path, and attended `ship` already shows the base before its yes).
- **ADRs kept elsewhere are found by content**, never folder name, because this repo's `docs/decisions/` holds Decisions shards.

Reopens on a run where a shared branch is missed or wrongly asked about, or where a project's conventions live somewhere neither file nor instruction file reaches.

## No `Stack` document

Adopting projects showed versions drifting from the lockfile within weeks. Where its content goes instead: a library choice with a reason is a Decisions row, a rejected one a Product non-goal.

Reopens if a polyglot repository with no single manifest needs an inventory the Architecture document cannot carry.

## Tracker setup is first-use, not an `init` gate

The skills that need the backend first: a reader handed a non-GitHub URL, and `tracker triage` or `tracker publish` with no GitHub remote. Under `Backend: none`, `tracker publish` and `tracker triage` name the line to change and run no `gh` flow.

Reopens if a project needs the backend declared before any skill sees a URL.

## The critical-rules starter's comment rule is one test, and `simplify-code` enforces it

Sources, cited from memory and not re-checked against the books.
The test is Ousterhout's (*A Philosophy of Software Design*, "Comments should describe things that aren't obvious from the code"): a comment someone could write from the code beside it adds nothing.
Deleting such a comment is Beck's Delete Redundant Comments tidying (*Tidy First?*), Martin's redundant and noise comments (*Clean Code*, ch. 4), and DRY applied to comments (Hunt and Thomas, *The Pragmatic Programmer*).
Martin and Ousterhout part on interface comments: Martin would extract a function to avoid a comment, Ousterhout holds that an interface comment is part of a deep module.
The starter already prefers deep modules, so the rule keeps a contract the signature leaves open and carries no "say it in code first" sentence.

Evidence, 2026-11-20, from AndThen Studio (Dart): 6,012 of 45,054 non-test lines were comments, about 170 of them `/// Creates a …` constructor docs.
Studio had carried a far longer comment rule set since its second commit, and its over-commenting followed that rule set's own "DO document public members" and one-sentence-summary tier, so the cause there was a conflict inside a long rule, not a missing one.
An `oracle` sample put the comments the test removes at roughly a tenth of the total; the multi-line blocks carry contracts and reasons and stay.

Probe: `simplify-code --auto` over three Studio files holding 538 comment lines and 24 restating constructor docs, on scratch clones, the project's 1,700-test fast tier green in every run.
With the text before the lens, one run deleted none and ended at 563 lines, having extended a doc-comment table that duplicates an enum.
With the lens as shipped, two runs ended at 513 and 495 lines; every removed line restated its declaration, and one run kept 17 constructor docs in an exported file because Studio's guideline requires full docs there.
A run of an earlier wording kept restating docs for being "the codebase's dominant pattern", which is why the lens says that is no reason.

The starter is worded for the writer and the lens for the cleaner ("Delete a comment…"), because a deletion imperative in the starter plus the Boy Scout tidy rule would have every run delete comments in files it only reads.
A three-sentence starter rule was cut to one on the maintainer's word that the file was already too long.
Its examples of a contract, the doc-comment qualifier, and the reason clause stay in the lens, and the writer-side ban on plan and report IDs went, since Studio held about 10 such lines.
No run has measured the starter's rule against the one line it replaced ("Comments explain *why*, not *what*").

Reopens on a run where the lens deletes a comment that carried a reason, or on a rule-ablation run showing the starter's rule changes nothing a model writes.

## The critical-rules starter holds defaults for most projects, and every adopter adapts it

Decided 2026-12-06 at the maintainer's word, with the preference rules kept on that bar.
The 1.5.0 removals rest on reasoning, not on headless runs as the date and dash rules did:

- **"`AGENTS.md` and `CLAUDE.md` are auto-loaded, so never write instructions to read them"** is cut with no keeper. The failure it prevents is one wasted file read, neither destructive nor silent.
- **"Remove a temporary worktree and its branch when the work lands"** is cut. Each skill that creates a worktree tears it down at that step once the work lands: `exec-plan` (`story-worktrees.md`), which keeps a failed story's worktree on purpose, `review` (`pr-target.md`), and `spike`, which keeps its branch against the rule. A worktree an agent or host creates outside a skill has no keeper.
- **"When the task replaces an internal API, migrate its callers…"** moved into the ownership rule as its first nested bullet, without a bold lead of its own. It now fires on any change, a tidy included, and covers a name or file. "Internal" stays, because deleting public surface is a public API change the starter forbids unasked. "What a symbol search misses" stays, as the one silent failure in the rule.

The setup script placed the template verbatim and failed on an adapted block, so `--rules` was removed on 2026-12-07 (ADR-030, amended).

Reopens on a run where another agent resolves a path into a worktree left behind outside a skill, or where an agent's read-the-instruction-file lines cost more than a read.

## `init` wires the rules and role agents in prose; the setup script places role agents only

`wire.py` re-derived what the agent already has in context. Its reopen condition, an unattended `init` needing a machine-checkable wiring result, was met on 2026-11-10 for unattended environments: ADR-030 gives the setup script user-level placement of role files, each written whole, with the install's exit code as the result. Attended setup keeps the prose, and the rules have no unattended placement since 1.5.0.

## The architecture-model schema is for code-structure graphs only

A JSON model carries its own schema. ADR-029 holds the one-record rule and its rationale.
