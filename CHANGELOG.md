# Changelog

All notable changes to **AndThen** are documented here, in a brief and concise format.
Follows [Semantic Versioning](https://semver.org/) and [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.
[Preview skills](plugin/README.md#preview-skills) are excluded from the compatibility guarantee.
Changes to them, including renames and removals, are listed here.


---

## [1.6.0] – 2026-12-31

### Added
- **[`retro` (Preview)](plugin/README.md#retro) traces rework to project guidance and decisions.** Review project files or a delivery, or ask about agent work to include matching local transcripts.
  It suggests changes in chat and supports unattended runs with `--auto`.
- **Optional [next-step suggestions](extras/hooks/README.md#next-step-hintpy) for Claude Code and Codex.** A background hook uses Haiku or GPT-6 Luna to suggest one AndThen skill when your goal is still open.
  Install it separately to receive desktop notifications or choose inline delivery.
- **Permission settings per workflow step.** `extras/permissions/README.md` says how to run research apart from client code and credentials, limit the URL-fetching tools of `clarify`, `decide` and `plan` in a client repository while keeping search, and put `spike` and reviews of outside pull requests in a container.

### Changed
- **`implementer` now uses `medium` effort in Claude Code, Codex and Copilot.** Copilot tries Opus 5.6 first and GPT-6.2 Sol second for `implementer`, `reviewer` and `oracle`. Rerun `init` to update installed roles.
- **Fresh subagents.** Skills now explicitly start subagents without the calling conversation, including on Codex where a new agent can inherit it.
- **Less repeated work.** A model refresh can run in one session and a targeted repair keeps other findings intact. Plans keep cohesive work together across modules and link requirements once unless an outcome needs clarification.
- **Review and repair.** Full review reports recurring traps and leaves `Learnings` to `implement-fix`, which `--fix --auto` now calls even when all findings are Notes.
  An attended `implement-fix` groups repair questions before editing and asks about remaining Notes, decisions and backlog writes at the end.
  Every code repair, a one-line request included, runs the project's `full` test tier.
- **Start with a request in your own words.** `now-what` carries your request through setup, routes unexplained failures to diagnosis and starts small fixes independently of unrelated plans, with the same verification and local commit as a direct run.
  `clarify` asks openly about missing facts, recommends choices once the goal is clear, checks who relies on current behavior and seeks separate confirmation of its summary even with detailed input.
  Mapping an existing codebase with `describe` is optional and no longer offered before feature work.
- **A changed requirement keeps what was learned.** An approved change goes to its requirements source, and revisions keep earlier discoveries and unaffected stories even when the whole plan is pending.
- **Choose where the build stops.** Build through integrated checks or include an independent review without fixes. A whole-plan build carries approvals forward, and `ship` stops while a sign-off required before publishing is missing, even under `--auto`.
- **Check the evidence for each outcome.** Story results and PRs identify the check, result and revision or gap, cleanup protects cited files, and reviewers check the final change against approved requirements.
  A skipped check is reported as not run and fails the review only when the plan requires it and evidence is missing.
- **Publish the PR you previewed.** `ship` offers separate choices for delivery, tracker updates and cleanup in one approval round and withholds delivery if outgoing commits expose secrets or home paths.
  Under `--no-push` the host needs approval for the prepared head, base and commit, with a fresh preview and handoff if any change.
  The bundle of a plan that is not ready always stays.
- **A started plan stays in place when its requirements change.** `clarify` no longer moves the plan and FIS files into `superseded/`: a change to a story in progress is added to its FIS and applies when the story resumes, and a change to a finished story, or a story added to a started plan, is planned as new stories in the same plan.
  `ship`, `now-what` and `review` no longer treat a `superseded/` folder specially, so if a plan in progress has one, copy what its FIS Implementation Observations should teach into Learnings and delete it, or move its files back where no replacement plan exists yet.
- **See what changed and who acts next.** Results lead with checks and risks, including who can unblock your task after a `triage` fix. Delivery reports name the confirmed branch and revision, and the PR gives the planner’s and fixer’s choices, reasons and consequences and lists your corrections separately.

### Removed
- **0.x document migrations.** Skills no longer read an Index entry named `Context Map` as the `Domain Map`, `domain` no longer imports `context-map.json`, and `visual-validation --mode setup` no longer moves a `Visual Validation Workflow` section. Rename and move them by hand as [MIGRATING-FROM-0.x.md](MIGRATING-FROM-0.x.md) says.
- **`decide`'s Design It Twice step.** A contested decision goes straight from the shortlist to research on each option.
- **`testing`'s recorded strategy assumptions.** `--mode strategy` waits for an answer to each question it asks rather than writing an `ASSUMPTION:` line.

## [1.5.0] – 2026-12-15

### Added
- **`ship --no-push` leaves the push and the pull request to its caller.** It handles tracker writes and captures, then writes the captures and a v2 `pull-request.json` with the prepared commit ID to `--output-dir`, defaulting to `ship/` under the agent temp folder.
  A failed tracker lookup, preview, or write keeps the inputs needed for retry and the run reports what to retry while the handoff proceeds.
- **`clarify --auto` amends an existing PRD unattended.** It settles the gaps or decisions the call names, citing what the PRD, code and recorded decisions already settle and recording each remaining choice as an `ASSUMPTION:` line, then validates and reviews the PRD.
  A new PRD or `--brief` still needs the interview.

### Changed
- **The dangerous-command hook allows explicit scratch cleanup on POSIX.** A standalone `rm -rf` can remove literal targets that resolve strictly inside the current Git checkout's `.agent_temp/` directory.
- **Acceptance tests point back to the requirements they verify.** New or changed acceptance tests cite the durable PRD clause, tracker issue, or ADR they verify when one exists, once per group for a shared requirement.
  `exec-plan` cites the governing decision or requirement beside a non-obvious implementation choice and keeps FIS references out of code, tests, and lasting docs.
- **`spike` accepts whole features and user journeys.** Its verdict gives you the commands and sample data to try an interactive prototype after cleanup. With `--delusional`, you choose between the original question and a bolder experiment that challenges one of its assumptions.
- **The critical-rules starter groups its defaults under new `Git Discipline` and `Skill Runs` sections and skips the mode question when `--auto` is the only option.** It drops the worktree-cleanup and auto-loaded-instruction-file rules.
  `init` invites you to adapt the rules and shows a diff when you ask to update an adopted copy.
- **`clarify` keeps a roadmap of features, each the smallest part of the product that gives its users something on its own.** The product run writes `ROADMAP.md` and hands its first feature to `clarify --mode feature`, which asks which part comes first when your input holds several, takes its line off, and adds one per part you defer.
  A `Roadmap` Index entry naming a place in your tracker gets no file.
- **`plan` records required sign-offs in `plan.json`.** `now-what` and `exec-plan` wait for confirmation before the affected story, including on unattended and parallel runs.
  A suggested read remains optional.
- **`plan` commits, and on a shared branch asks about a feature branch with its first questions.** It commits the plan's outputs and uncommitted documents it depends on by individual file path, on the current branch under `--auto`. Each story's run prints the next command, the last one the plan's review, and `ship` then opens the pull request.
- **`plan` merges stories that would depend on each other only because they change the same screen, route or stored record, and ends the walking skeleton at the main flow's final outcome.** A merge stops at about 10 of the source's acceptance criteria per story, and nothing merges into the skeleton, which builds the thinnest version of each step and names its stubs in its scope.
- **`plan` keeps each spec to its PRD's clauses and traces what stories share.** A narrower reading of a clause is asked, never settled in the FIS, and each identity or record two stories share names its writing code in `sharedDecisions`.
  A proof on state the story does not write builds it through that production writer, with two or more of whatever shares one instance.
- **`init` no longer offers `Roadmap`, and ends by telling you to commit and push the setup.** Push where there is a remote, before the first feature: a story's worktree holds only what is committed, and `plan`'s feature-branch question needs the remote's default branch.
- **`now-what` recommends a first feature.** With no work named it offers the first line of `ROADMAP.md`.
  When an unplanned PRD covers several independently useful features, `now-what` recommends one and offers `clarify` to confirm its scope.
- **`clarify` closes on `plan`.** An open technical choice that binds beyond the work or is costly to reverse gets an `Or:` line offering `decide`, which is the `Next` line only when you asked to compare options or the PRD reverses a recorded decision; `clarify` never weighs a technical choice inside the interview.
  Reviewer notes marked `blocks: no` go under the PRD's Assumptions marked `(from review)` and stand unless you strike them.
- **`clarify` marks questions only someone else can answer with `For:` in the PRD, `PRODUCT.md` or `intent.md`.**
  It groups those questions by who answers them and closes on `clarify` to record the replies.
  For a PRD, `now-what` passes even partial replies to `clarify` and names the outstanding questions.
- **`domain` and `decide` join the new-project flow.** The product run adds an `Or:` line for `domain --mode subdomains,contexts` where several teams will own parts, and one for `decide` where `PRODUCT.md` leaves open a technical choice every feature builds on.
  Both close on `clarify --mode feature` on the next feature, a `ROADMAP.md` line or a tracker issue, and a requirement `decide` finds before the PRD exists goes with it.
- **`testing --mode strategy` asks one question fewer.** It no longer asks where scenario tests enter; the strategy still records it.
- **`ship` draws an SVG diagram only when you ask for one.** Mermaid, or a text block where the host renders none, stays the default.
- **`exec-plan` simplifies each story before its proofs and review, inside the story's one commit.** The `simplify-code` pass covers only the lines the story changed, so its edits are proven and reviewed; the separate `refactor` commit and the pass after each story or batch are gone. Under `--worktree` the fast tier runs on each merged batch before the next one branches.
- **A plan run says up front when its subagents may stall on a permission prompt, and commits write their paths out.** Before its first story and in its report it says when it cannot tell that subagents may run git and your checks unprompted.
  Every committing skill writes its paths literally or with `--pathspec-from-file`, never through a shell variable or command substitution.
- **Every unattended run keeps `--auto` on its `Next` line, except on `ship` and on `plan` outside a review repair.** `architecture`, `domain`, `ui-ux-design`, `simplify-code`, and `tracker` now carry it too, and publishing stays the choice of whoever starts `ship`.
- **Agents wait for a subagent's result instead of polling for it.** The critical-rules starter `init` places, `exec-plan`, `implement-fix`, `plan`, and `review` say the result comes from the dispatch's return, else the host's blocking wait, else its completion notice, and that a writer must stop before another agent takes over its work.
- **`ship` shows the full PR draft for approval before a push or handoff, with acceptance scenarios in each story's collapsed details.**
  It previews the issues it will refresh or close, including a parent it will create for a local PRD under `Record: tracker`, and creates no story issues.
  A failed preview or update keeps the bundle, leaves the affected closing links out, and stops the push unless `--no-push` hands off.
- **`review`'s gap lens checks the implementation against the ADRs that bind it.** Each `Accepted` ADR and Still Current decision a story's `assetRefs` or its FIS cites, or whose scope covers a changed file, gets a coverage-matrix row. A FIS line overrides a decision only by naming it or as the FIS Intent and Expected Outcomes, and a departure no ADR records gets a reconciliation finding for `decide`.
- **Unattended `review --fix` settles and records open decisions before continuing repairs.** `decide --auto` records binding decisions, `clarify --auto` amends an existing PRD for a CRITICAL or HIGH gap, and local repairs and follow-up reviews stay unattended. `review --fix` prints each choice made without asking, and `ship` lists those recorded in a PRD or ADR first, pointing at the PRD issue under `Record: tracker`; the report links the decisions and retains any independent review still due.
- **Key Dev Commands lives in `DEVELOPMENT.md` by default, and `init` indexes the conventions you already keep.** Setup derives check tiers when it finds a manifest, and standalone skills use an existing `docs/KEY_DEVELOPMENT_COMMANDS.md` even before it is indexed. `init` also indexes your `CONTRIBUTING.md` and existing ADR folder, where `decide` uses that folder's numbering.
- **Every skill that commits asks about a feature branch on any shared branch, not only the default.** A shared branch is the remote's default or one your `CONTRIBUTING.md` or instruction file says pull requests merge into, such as `develop`; `ship` takes that branch as the pull request's base before falling back to the default.
- **`tracker publish` labels the issue holding the PRD `prd`.** The label is renamed through the `Issue Tracker` document's Label Role Mapping, created on GitHub when the repository lacks it, and added only where missing; an already closed issue never gains it.
- **The `concise-critical` output style keeps reports short and lets explanations run as long as the idea needs.** A report is sized to what you must decide, an explanation is complete when you can act on it without a follow-up question, and a name such as an ADR number gets plain words on first use.
  On Codex, or with a copied Claude Code style file, update your copy.

### Fixed
- **Follow-up reviews distinguish new defects from regressions.**
  The `implement-fix` follow-up command names the original target and report, keeps the same review lenses and carries `--auto` when unattended.
- **`plan` asks its questions in a headless Claude Code run with a connector awaiting sign-in.** The host's note that the session is non-interactive made it skip its requirement round and assume the answers in about half of runs; only `--auto` does that now.
- **A resumed `exec-plan` reports outstanding verification when a completed story's FIS is missing or unreadable.** Available checks still run, and the report names the story whose obligations could not be collected.

### Removed
- **`scripts/andthen.py install --rules`.** The flag placed the starter unadapted and failed on every copy you had adapted; adopt the rules through `init`, or copy your own instruction file into an image. A build that pipes the one-liner with `--rules` now fails with exit 2, and `--ref v1.4.2` keeps the old behaviour.
- **`plan --stories-only`.** To check the story cut before the specs are written, ask for it, for example `plan <prd-dir>` with "show me the stories and wait before writing any FIS". `exec-plan` and `now-what` no longer route a story without a FIS to `plan`, and `plan` on a story's issue no longer resolves to that story; `story <id> of <plan.json>` still writes one story's FIS.
- **`tracker publish --only`.** Every publish, `ship`'s included, writes the whole plan.
- **One pull request per story as a route the skills follow.** On a story branch, name the base on every `ship` (`"into feat/x"`), because `ship` no longer finds it, and ignore the next story `exec-plan` prints there, because it no longer prints `ship`. Such a pull request still covers only the stories its branch changed.

---

## [1.4.2] – 2026-12-04

### Added
- **An interactive project guide and Skill Deck.** Browse all 21 skills, switch between workflow modes, and select a step to see who does the work. [Open the guide](https://it-huset.github.io/andthen/).

### Changed
- **`decide` surveys distinct approaches before a weighted comparison.** A closed list of options you name is compared as given, with the floor option shown unscored; without a list or a count, the range of viable approaches replaces the five-option default.
- **`clarify` writes `PRODUCT.md` first on a new project.** A request or brief describing the whole product resolves to product scope while `PRODUCT.md` does not yet say what the product is, from `now-what` too; `--mode product` and `--mode feature` name the scope outright and are optional. That run closes on `clarify` for the first roadmap theme, no longer on the Domain Map, and each feature run reads the brief `PRODUCT.md` was written from.
- **`init` always creates `PRODUCT.md`, `DECISIONS.md` and `LEARNINGS.md`, and before writing asks only which missing `Roadmap`, `Tech Debt` or `Ubiquitous Language` to create, plus what the project is in an empty repository.** Other offers are closing-summary lines you take up by replying, and `describe`'s unvalidated `*discovered.md` drafts stay out of the Index. It writes instruction files for the host running it, any you name and any configured in `.claude/`, `.codex/` or `.github/`, so a new project on Claude Code alone gets one `CLAUDE.md`.

### Fixed
- **Installed roles can run a more capable model than the calling session, and independent reviews and second opinions start without the caller’s chat history.** Update the `Subagent Model Policy` section in an existing rules file to adopt the dispatch and escalation changes.
- **The first write to `docs/specs/`, `docs/adrs/`, `docs/research/` or a design folder adds its Project Document Index entry**, so a session that runs no skill still finds the FIS and ADRs. `init` adds the entry for such a folder that already holds files.

## [1.4.1] – 2026-12-02

### Changed
- **`testing` writes tests outside-in, and deletes the ones it wrote only to drive the code.** A test enters where its caller acts, such as the route, command, or component a scenario's When names, through the real wiring, and a narrower test stays only for dense rules, a branch the outer entry cannot reach cheaply, or a bug reproduced where it lives, saying which; FIS `Proof` and `Verify` targets follow the same rule. Before a run completes it deletes each test it added that a caller-entry test was seen to fail alongside, naming both, and `testing --mode strategy` asks where your scenario tests enter, scenario tests only being the alternative.
- **The critical-rules starter's opening question fires when you run a skill by name with no flag or mode chosen, not only with no arguments**, so `exec-plan <plan.json>` offers `--worktree`; only the modes and flags that apply to the target are offered, and a scripted run passes `--auto` to skip the question. The fresh-session offer comes before it, neither it nor the `Next` offer fires inside a subagent, and an installed copy updates once you remove the old block and rerun `init`'s rules offer or `andthen.py install --rules`.
- **`plan` authors several stories in parallel after the walking skeleton's FIS, when there is one.** Each seam belongs to one story's scope, and the bundle review sends gaps in ownership back to the cut.
- **`plan` leaves execution's review, captures and changelog to `exec-plan`.** UI specs cite the design states they own, and a person's sign-off appears in the plan's Preflight report.
- **`plan`'s Preflight records a defensible reading as an assumption instead of asking you about it, for one story or several.** Each is listed under `Assumed:` in the closing reply, and only unresolved decisions are asked.
- **The `concise-critical` output style sizes a report after long work to what you must decide, not to how much was done.** It gives the result with anything skipped or unverified, then each open decision, and puts side issues, done work, and how it got there in one sentence per kind; reference codes mark only items awaiting your answer. On Codex, or with a copied Claude Code style file, update the copy.

### Fixed
- **`domain --mode contexts` fills each context's Code location, and after registration recommends `describe --model-only` when an architecture model exists, so the model takes the map's context ids.** `describe --model-only` and a first event-storm board add the `Models` entry to the Project Document Index.
- **`domain` event storming hands Design-Level aggregates to `plan` on the session's PRD, with the board's path.** Without a PRD it hands them to `clarify` on the report first, because `plan` cannot read a board alone.
- **`describe` closes on `decide`, which promotes `decisions-discovered.md` into `DECISIONS.md`, instead of on `plan` over `requirements-discovered.md`.** `decide` registers the ADRs listed there, asks you to confirm the discovered Still Current lines in one question, and decides any you reopen; it names no next step, because `requirements-discovered.md` describes what the code already does.
- **`plan` and `exec-plan` catch a setup step no story owns, and a plan no longer says how its stories execute.** `plan`'s self-review flags, and Preflight asks you, who produces a state a story needs before it runs (a cut branch, a version pin, a seeded record) when no task, earlier story, or named person does, and a plan run stops before dispatching a story whose state in `sharedDecisions` does not hold, instead of every parallel story stopping on it. `sharedDecisions` never pins checkout, parallelism, or ports, and under `--worktree` a story's own worktree wins over a checkout the plan names.
- **A story a plan run dispatches defers a sweep its task `Verify` names, instead of running it in its own tree.** It runs only the part of a `Verify`, `Proof`, or checklist item that proves its own scenarios and criteria, even while implementing a task, and records the rest (a suite or journey discovery, a "stays green" clause) for the plan run's single pass on the combined revision. A direct story run still runs each `Verify` whole.
- **`clarify` updates every line of `PRODUCT.md` that still states a rejection your PRD overturns.** The interview shows each such line beside the matching Non-Goal.
- **`decide` marks every PRD line that parks a decision it settled, not only `Open Questions` and `Decisions Log` rows.** Each keeps its text and names the ADR or Still Current line that settles it.
- **`domain --mode glossary` reads your ADRs for terms, and keeps status out of its definitions.** Each definition says what the term is and where it lives.
- **A plan's paths start at the project root, where its proof commands run, and `plan` titles each FIS with its story name.** The project root is the nearest directory above the plan whose instruction file holds the Project Document Index, else the git root, so a monorepo sub-project with its own Index keeps its plan relative to itself.
- **`init` seeds documents without the templates' `...` placeholder rows, and offers a missing `AGENTS.md` or `CLAUDE.md` only when a host you use does not read the existing one.** A `CLAUDE.md` written for Claude Code alone is not offered for renaming on the next run.
- **`review` closes a ready plan on `ship` when only PRD-side findings below HIGH remain.** They stay in the report's Next Steps instead of sending a finished plan back to `clarify`.
- **`plan`'s Preflight asks every scope trade unless a line it cites weighed that trade's floor and rejected it.** A decision that only covers the design leaves the trade asked.

## [1.4.0] – 2026-11-25

### Added
- **The critical-rules starter has a skill run without arguments ask before taking its defaults, and holds a run to its next step.** Such a skill first asks for any required input and which mode and main flags to use, recommending the defaults; `init`, `ship` and `handoff`, with nothing to choose, skip this question. Where the host can start a new session, such as the Claude desktop app, a closing `Next (fresh session):` command is offered as a choice that starts it there; elsewhere the printed line is unchanged. The run never swaps that line for a question of its own or skips it without your word, even where the host keeps follow-ups in the session, and a skill you run on a spec, plan, report, or issue in a session that already did other work first offers a fresh one. To update an installed copy for this and the starter's other 1.4.0 changes, remove the old block, then rerun `init`'s rules offer or `andthen.py install --rules`.
- **`plan --stories-only` stops a several-story run at the cut**: `plan.json` with no FIS, checked by one fresh reviewer and one Preflight round, without the bundle review or `oracle` second opinion. Each FIS is written later by `plan` on its story or the story's issue, whose child issue shows its scope and cited requirement headings until then.
- **A `decide` trade-off shows its weighted scores as an interactive visual before it asks**, where the host can draw one in the chat, with weights you can move to see whether yours change the winner. You still answer through the question; weights you keep re-run the comparison.
- **`visual-validation` and `ship` take a screen recording as evidence for an interaction change.** `visual-validation` judges a recording only from the frames it opens (the recording tool's contact sheet, or frames extracted with ffmpeg) and never in place of the stills, and `--mode setup` proves and documents a Recording procedure: an H.264 `.mp4` kept under GitHub's 10 MB video upload limit on free plans. `ship` offers a recording where that procedure covers the change, and keeps it only when its frames show the flow.
- **Example settings that shrink every Claude Code request** in [`extras/lean-context/`](extras/lean-context/README.md): three files, `trim`, `focused` and `minimal`, deny tools a session rarely calls and cut a desktop session's first request by about 24,000, 28,500 and 36,500 tokens.

### Changed
- **The optional `hooks/` and `permissions/` folders moved to `extras/`.** Hooks copied into `~/.claude/hooks/` keep working; settings that run a script from a clone's `hooks/scripts/` need `extras/hooks/scripts/`.
- **Claude Code's personal permissions example turns off telemetry, error reports, and `/feedback`.** It also stops feature-flag features such as `/skill-doctor` and Remote Control auto-connect; [its README](extras/permissions/README.md#what-claude-code-sends-to-anthropic) lists them.
- **The permissions examples hide more credential files, and Claude Code's let an agent push and open pull requests unattended.** All four files add `.envrc`, `~/.gnupg`, git's credential store, and the PyPI, Cargo, and Docker token files; Claude Code's two run `git push`, `fetch`, `pull`, and the `gh pr`, `issue`, and `label` commands outside the sandbox and no longer ask before them, before a retry outside the sandbox, or refuse bypass mode. They ask before `git reset --hard`, a forced `git clean`, and the other commands that discard uncommitted work [their README](extras/permissions/README.md) lists, and Codex's organization file asks before `git clean`.
- **`tracker publish` links each story issue to the plan's issue as a sub-issue and marks it blocked by its dependencies' issues, and `--only <ids,prd>` limits a publish to the named stories, and the PRD when `prd` is named.** It only adds missing links and reports one that fails without stopping; another backend opts in through the new `fetch links`, `set parent`, and `add blocked-by` rows of its `Issue Tracker` document.
- **`ship` keeps a published plan's issues current under either `Record:` setting, and offers the first publication on the plan's pull request.** Each pull request refreshes the stories it covers and the PRD its branch changed, and the one whose base holds no `plan.json`, or that finishes the plan, publishes the whole plan, so nobody re-runs `tracker publish`; under `Record: repo` the offer has no recommendation and `--auto` never takes it.
- **`ship` keeps private details out of what it publishes.** Its commit messages and pull request title and body carry no secret or URL with a password, no path into a home folder, and no `@name` outside a code span, which would notify that account.
- **One pull request per story is a route the skills follow.** `exec-plan` on a story's own branch names `ship`, not the next story; `ship` bases the pull request on the one other remote branch holding the plan, counts as open work only what the pull request ships, quotes the story run's `Reviewed:` line, which the run now records in the FIS, and under `--auto` ends on `BLOCKED:` where work is open.
- **Plan runs prove each story locally and run broad checks once on the combined revision, including one a story's FIS or the fast tier names.** The report names what ran and which checks remain outstanding.
- **`simplify-code` deletes comments that repeat the code, and the critical-rules starter says which comments to write.** A comment a reader could write from the adjacent code alone goes, a doc comment judged against its declaration, and story, task, and finding IDs of a plan, spec, or review report are cut out of comments; a reason, a constraint, a contract the signature leaves open, and a comment a project guideline requires stay.
- **The critical-rules starter's Subagent Model Policy is one routing table and a short list of spawn rules.** `oracle`'s two cases and the catch-all join the table, every subagent prompt pins its scope and done-criterion, and the example lists the role descriptions already carry are gone.
- **`clarify` and `triage` pick a probing technique as the answer calls for, the Five Whys among them, instead of running the Five Whys on every request.** `visual-validation` reads large screenshots whole without scaling or tiling them, `exec-plan` and `implement-fix` leave foreground or background dispatch to the host, and the `concise-critical` output style keeps the check result behind each claim.

### Fixed
- **`plan` records every order a story must keep in `dependsOn`, including stories that change the same or adjacent lines.** Such an order used to go only into `sequencing`, which no executor reads, so `exec-plan --worktree` could run those stories side by side and fail their merge. `sequencing` now only explains a story's place, to its FIS author and readers.
- **`exec-plan` on a FIS that no `plan.json` holds names `plan` on the issue your request named, else on the FIS, which writes the plan.** The admission stop used to end on a `Next` line for a plan directory that does not exist.
- **`ship` shows the pull request body in full before it asks.** Runs wrote the body to a file and showed its path and section names, so the yes approved text nobody had read.
- **`review`'s gap lens checks each Discovered Requirement in a FIS.** One that another story's run appended after this story finished got no Coverage Matrix row, so nothing proved it.

## [1.3.0] – 2026-11-20

### Changed
- **`ship` uploads its PR images and recommends screenshots for UI changes.** Diagrams stay Mermaid unless Mermaid cannot lay them out; an SVG and any screenshots of the pushed commit upload with the PR (`gh pr create --attach`, gh 2.99 or later), and one that fails is listed while the PR still opens. Where the project has a `Visual Validation` document, screenshots are the recommendation, so `--auto` takes them.
- **Visual validation accounts for every required view before passing.** Setup maps journeys to states and viewports, proves the capture procedures, and records gaps. Validation inspects whole layouts and their regions against expectations for that viewport, including scrolled and interactive states, and a required view marked `not judged` keeps a UI story unverified.
- **The critical-rules starter drops its date and dash rules, commits only an agent's own hunks of a file another session also edited, and has agents delete their own throwaway scratch.** The skills' commit rule takes the same hunks, so `exec-plan`, `implement-fix`, `review --fix`, `triage`, and `simplify-code` leave such a file uncommitted only where the hunks cannot be separated. Rerun `init`'s rules offer, or `andthen.py install --rules` after removing the old block, to update an installed copy.
- **`init`'s Codex role agents pin the GPT-6.2 models.** The `oracle` moves from GPT-6.1 Sol at `xhigh` to GPT-6.2 Astra at `high`, the `implementer` and `reviewer` move to GPT-6.2 Sol at their previous efforts, and the `worker` and the Copilot templates keep their pins. To update an installed copy, rerun `init`, or run `andthen.py install --replace-roles`.
- **A new `Learnings` document asks each trap's fix to name the lint rule, type, or test that would catch it, and admits a trap a frontier model knows once it was made in the project more than once.** Every skill that appends a trap follows its header, and `review` counts a mistake made at two or more sites as a recurring trap, even when one finding covers them all. An existing document keeps its header, so copy the new header comment from the template to adopt it.
- **`plan` closes by stating how each story will be built.** Under `Approach:`, its closing reply gives each story's approach and, where the FIS names one, the simpler option it was chosen over, so you can tell which FIS to open without opening them all. Nothing waits on it, and `--auto` prints it too.
- **Every fitness function `architecture` proposes states its failure message**, in `fitness` and `review` modes, saying what to do instead.
- **`review` no longer treats a comment the reviewed change adds as a recorded trade-off.** An ADR, the Decisions register, or an earlier comment still withdraws a design-choice finding, but a comment justifying the change's own workaround is part of the claim being reviewed.
- **The `concise-critical` output style bans preamble instead of all narration.** Current models go quiet during long tool runs under a "No narration" rule; progress updates and closing `Next:` lines stay allowed. On Codex, update the copy pasted into `developer_instructions`.
- **`init`'s project `CLAUDE.md` sends documentation lookups to the `worker` role**, where it named a generic subagent on the session's model. An existing project keeps its copy, so edit its `Documentation Lookup Tools` line to adopt it.
- **Reports and the pull request list what a run decided without asking.** An `exec-plan` story report quotes each `ASSUMPTION:` line and each divergence or reading the run chose under `Decided without asking:`, a best reading of a FIS gap now being an `ASSUMPTION:` line too, and a plan run gathers them per story. `ship` writes them into a visible `## Decided without asking` table (choice, where recorded, what would change it) above the unchanged Ship summary, because the FIS files that hold them go with the bundle.
- **An `exec-plan` story report leads with what you read in place of the diff**: how the story works as built, where to read closely, what the run decided without asking, and the `Reviewed:` line, with commits, tidies, and proof lines below as reference. Per-task status and the Chain Attestation leave the report, and a plan run's summary carries each story's how-it-works and `Reviewed:` blocks plus one list each for the other two.

## [1.2.0] – 2026-11-15

### Fixed
- **The critical-rules starter and the `concise-critical` output style get back rules that earlier rewrites dropped**: subagent labels lead with the role or model family, with Claude Code's Agent `name` left unset; a failing check is fixed, never bypassed; and the minimum fix to an issue elsewhere that blocks a required check counts as a Boy Scout tidy, in `implement-fix`, `exec-plan`, `triage`, and `testing` too. The output style again names forced triads and candour commentary as AI tells, and a later list of reference codes numbers on. Rerun `init`'s rules offer, or `andthen.py install --rules` after removing the old block, to update an installed copy.
- **Skills get back guards the 1.0 rework dropped.** A `review` Fix never reverts a change it cannot attribute to the reviewed work. `simplify-code` defers changes to code no baseline check exercises. `tracker publish` stops at the preview on a body over the tracker's limit (GitHub: 65,536 characters) instead of shortening it. `plan` cuts a story with no user-facing behavior by module, proven by tests.
- **`ship` writes a story PR for that story only**: the body, Ship summary, and issues to close cover the stories whose `plan.json` rows the branch's own commits changed, not stories already merged into its base. A body with no review report no longer claims no review ran.
- **`decide`'s trade-off scores share one scale.** Each option's research subagent returns evidence against the confirmed criteria, and the session scores every option criterion by criterion. Previously each subagent scored only its own option. The Findings Filter reviewer now gets the scores and their evidence.

### Changed
- **`ship --auto` pushes the branch and opens its pull request.** The flag also authorizes required tracker publication and starts a feature branch when invoked on the remote's default branch. Attended runs keep the preview and confirmation before publication.
- **`decide` and `plan` each name the `oracle` role at one gate (ADR-031).** `decide` takes one second opinion on the one-way doors a run decided, before you confirm them. `plan`, when it breaks the work into several stories, takes one on the reviewed specs before its final questions: an answer for each open item, and what the specs still leave an executor to guess. A one-story `plan` run takes none. Both are read-only. In a Claude Code measurement the `plan` one caught the build-changing gaps the self-review had missed, for about $2.90 and five minutes more per several-story plan. Rerun `init` to refresh installed role agents and rules.
- **`init`'s role agents are recalibrated against private-task coding benchmarks and measured cost per task.** The Claude Code and Copilot `implementer` runs Opus instead of Sonnet, at `high` effort. The Codex and Copilot `worker` uses GPT-6.1 Terra instead of GPT-6 Luna, at `medium` on Codex, which needs Codex CLI 0.159.0 or later. The Subagent Model Policy drops its S/A/B tier letters, and without roles a generic subagent always runs on the session's model. To update an installed copy, rerun `init`, or run `andthen.py install --roles` or `--rules`.

---

## [1.1.0] – 2026-11-10

### Added
- **`python3 scripts/andthen.py install` sets AndThen up on every host and proves the result** ([ADR-030](docs/adrs/ADR-030-one-setup-script.md)). It installs the plugin from the tree the script sits in, or from one it downloads first when piped through `curl … | python3 - install` or given `--ref v<version>`, reads each host's installed version back, and with `--roles`, `--rules`, and `--trust <path>` also places the role agents and the critical-rules block at user level and trusts a project in Codex; any mismatch or refusal exits non-zero. It re-registers the `andthen` marketplace from that local tree, so host upgrade commands stop following GitHub until you add `IT-HUSET/andthen` again.

### Changed
- **`exec-plan` fails a story only on a stop it names.** A red gate is work to finish until a `triage` repair turns nothing green, and a direct story run prints its `Next` line only once the story is `done`, failed, or stopped at admission, so an unfinished story no longer routes back to itself.
- **`init`'s `oracle` role pins Claude Fable 5.2 at `high` effort** on Claude Code, where it pinned Opus at `xhigh`, and the Codex and Copilot templates keep their pins. Rerun `init` to replace an installed copy.
- **`plan` starts a cross-story flow with a walking-skeleton story**, proved end to end, and lists every reader of a shared seam it replaces. Its self-review checks seams existing code carries, each party and entry point of a gated action, and two tokens keyed or formatted alike for confusion.
- **`implement-fix` proves every other entry point and reader a fix touches**, because closing one gate path left its sibling open.
- **`review`'s outcome lens walks a leg a deferral does not name**, instead of letting one deferral close every row.
- **`clarify`'s PRD self-review reports an unstated result for an actor or entry point**, delegated and scheduled work included, not only for an unhandled input.
- **`clarify` keeps the `Product` document's Non-Goals current in both directions, on an amendment too.** A Non-Goal the PRD overturns is narrowed to what you still reject or removed, because a standing bullet makes the `review` outcome lens grade the commissioned feature a HIGH no fix round can clear.
- **`decide` closes the PRD rows it settles.** An `Open Questions` or `Decisions Log` row the run answered keeps its text and names the ADR or Still Current line that closes it, instead of reading as still parked.
- **The critical-rules starter is tighter, and its rules no longer contradict one another.** It tells the agent the codebase is its own ("This codebase is yours, and you keep building on it"), bounded to Boy Scout tidies, asks once before committing on the default branch, and drops the macOS shell, subagent-naming, and prompt-cache-polling rules; `init` updates an installed copy only when you ask it to.
- **`tracker publish` needs no `Issue Tracker` document on GitHub.** An absent document takes the built-in `gh` default for both verbs, as `triage` already did, so the first publish no longer asks you to run `setup` first, and `comment` gains its `gh` mapping.
- **`implement-fix`, `review --fix`, `triage`, and `simplify-code` commit their verified change**, where they left it in the working tree, so they match `exec-plan`. Only green work commits, staged by path; a file holding another session's edit stays uncommitted and named, a run another skill invokes leaves the commit to that skill, the remote's default branch first gets one ask for a feature branch, and push and PR still wait for `ship`.
- **`ship` collapses per-story detail and the `## Ship summary` tables in `<details>` blocks** where the host renders them, so a reviewer reads the merge decision without scrolling past tables written for tooling. The lens table gains a fourth column, `Remediated` (`yes` or `-`), `yes` when the report behind a verdict carries a `**Remediated**:` line, so a `FAIL` whose findings were fixed after the review no longer reads as open; a viewer parsing three columns must accept four.
- **Every `review` lens verdict is `PASS` or `FAIL`.** Code, security, and outcome wrote `Ready`, `Needs Fixes`, or `Blocked`: `Ready` is now `PASS`, and both others are `FAIL`, because nothing acted on `Blocked` differently and `ship` blocks on an open CRITICAL or HIGH finding itself. A mixed report is `FAIL` when any lens fails, where a gap `FAIL` used to rank level with `Blocked` above `Needs Fixes`; the `**Readiness:**` line labels stay, but a parser matching the old values must read the new ones.

### Removed
- **`scripts/install-skills.sh`, `install-skills.py`, and `andthen-plugins.py`, with `--display-brand`, a custom `--prefix`, `--claude-skills-dir`, `--claude-user` and its `--claude` alias, `--validate-only`, `--path`, and the `rc` and `stable` release lines.** Use `python3 scripts/andthen.py install` for the plugin (hosts upgrade with their own commands), `andthen.py install --loose` for loose skills (always `andthen-<name>`; Claude Code takes the plugin), and `python3 scripts/validate-plugin.py` for the content check; automation calling the old names breaks.

### Fixed
- **`clarify` saves an amended PRD back to its issue under `Record: tracker`**, as it does a new one, so the issue no longer keeps the old text. While a plan is under way it leaves the write to the plan's next `tracker publish` or `ship`.
- **`ship` writes the Ship summary's Requirements as bare IDs** (`FR3`). Its wording let a run copy the whole `#### FR3: Its title` heading into the cell, and a viewer that reads the IDs rejected the section.

---

## [1.0.1] – 2026-11-06

### Changed
- **`tracker publish` leads a story's child-issue title with the plan directory's name** (`workspace-invitations S02 - Accept an invitation`), because story ids restart in every plan, so `S01 - …` named nothing on a tracker several plans share. Issues already published keep their titles.

---

## [1.0.0] – 2026-11-05

Changes since 0.40.4; each `v1.0.0-rc.N` tag's CHANGELOG.md keeps that candidate's notes.

### Added
- **Four skills, 21 in all.** `decide` interviews you over a solution's technical choices and writes ADRs, each labelled a one-way or two-way door ([ADR-025](docs/adrs/ADR-025-decide-skill.md)). `ship` closes out a branch and opens its pull request ([ADR-026](docs/adrs/ADR-026-ship-skill.md)). `domain` models subdomains, bounded contexts, the glossary, and event storms into the `Domain Map`, which replaces `docs/CONTEXT-MAP.md`, and the `Ubiquitous Language` document ([ADR-029](docs/adrs/ADR-029-domain-skill-and-domain-map.md)). `tracker` runs `publish`, `triage`, and `setup` against the issue tracker ([ADR-028](docs/adrs/ADR-028-tracker-record.md)).
- **GitHub Copilot CLI is a supported host** beside Claude Code and Codex CLI. `init` offers Copilot role agents and writes the conversation style into `~/.copilot/copilot-instructions.md`, and `scripts/andthen-plugins.py` switches release lines (`rc`, `stable`, `--path`, `--copilot-only`). CI checks that every skill loads; the evals do not cover Copilot.
- **A story reaches `done` only on executed proof.** A FIS names each proof as `<file>#<test>`, `cmd: <command>`, or `inspect: path:LINE`; `exec-plan` runs them and writes one output line into the story's `verified` in `plan.json` (schema v2).
- **`review` has four lenses and two forms beyond a report.** `code`, `gap` (implementation against its FIS), `security`, and `outcome` (the finished feature against its PRD, walked as its Target Users); `--quick` returns one pass's findings inline, and `PR 42` reviews a pull request in a scratch worktree.
- **`ui-ux-design` writes clickable mockups** into `docs/mockups/<feature>/`, built from your design system with working in-page interactions and checked for contrast, off-token values, and dead links. Wireframes go to `docs/wireframes/<feature>/`.
- **More documents skills read and write.** `Testing Strategy` (`testing --mode strategy`), `Key Dev Commands` (the `fast` and `full` tiers and a run-one-test row), `Visual Validation` (`visual-validation --mode setup`), `Domain Map`, `Issue Tracker`, and an optional `Review Policy`. The `Product` document gains Proportionality facts, which `clarify`, `decide`, `plan`, `architecture`, `domain`, and `review` size proposals against, and Product Principles for design tiebreakers.
- **Optional role agents.** `init` offers `oracle`, `implementer`, `reviewer`, and `worker` for Claude Code, Codex, and Copilot, each pinning a model and effort per task tier.
- **Example permission and sandbox settings** for Claude Code and Codex in [`permissions/`](extras/permissions/README.md): sandbox on with no network, credentials and `.env` files hidden from commands, `git push` asking first, and `block-dangerous-commands.py` as a pre-tool hook.
- **`COOKBOOK.md`.** Task-oriented recipes (the prompt, what comes back, where to go next), how the workflow fits together, working in a team, and one worked example.

### Changed
- **Breaking: 0.x skills, flags, and files are retired with no aliases.** [`MIGRATING-FROM-0.x.md`](MIGRATING-FROM-0.x.md) has a copy-paste migration prompt and a table mapping every retired name to its 1.0 replacement.
- **The workflow is `clarify` → `plan` → `exec-plan` → `review --fix` → `ship`.** Each step ends on one paste-ready `Next (fresh session):` command, `--auto` is the only way to run unattended, and a question waits for your answer, with a recommendation, unless a line states it. `now-what` routes by inspecting project state; work on the remote's default branch starts on a feature branch.
- **`clarify` writes the PRD.** It interviews in rounds, plays the settled picture back before writing, and writes acceptance criteria as EARS rules. `--brief` stops at `intent.md`; amending a PRD whose plan has started says where the change goes. `clarify` and `decide` can list every question at once for someone else to answer.
- **`plan` writes `plan.json` plus a FIS per story, a single story included.** It sizes a written source itself, flags a story past about 12 tasks, links each story's `sourceRefs` to the PRD's `#### FRn:` sections, and writes acceptance scenarios in the domain's terms with concrete values. On a tracker item it reuses the `issue-{n}-*` directory `clarify` wrote, and a re-plan numbers new stories after the highest old ID, which published issues keep. A several-story plan closes on `exec-plan` for the first story, so each story runs in its own session.
- **`exec-plan` runs a FIS or a plan directory.** A plan run gives each ready story to a fresh subagent (`--worktree` runs independent ones in parallel), commits each story with `Story-ID:` and `Plan:` trailers, runs `simplify-code` on it, and appends what it learned to the stories still to run. A test a FIS proof already ran keeps its assertions unless they contradict the scenario. Test-first is a project convention you set in your `Testing Strategy` document or request.
- **`ship` closes out the branch.** It lands each FIS's Implementation Observations as `Learnings` bullets, asks whether to delete the plan bundle and the feature's design folders, and after one confirmation pushes and opens the PR. The body states intent, outcomes, proof, where to read closely, the change's door and blast radius, and ends on a fixed `## Ship summary`.
- **`ship` links the issues it finishes.** In both record modes it adds a closing link for the parent once the plan is ready and for each `done` or `skipped` story's child issue; under `Record: repo` it reads the children from the parent's `## Stories` checklist. A link closes only from a PR into the default branch, so for another base, such as a milestone branch, `ship` names the issues left open for you to close after the merge.
- **The issue tracker can hold a feature's record.** With `Record: tracker` in the `Issue Tracker` document, `clarify` saves the PRD to its issue, `plan` takes it back, and `ship` publishes the final issues and deletes `prd.md` with the bundle. `tracker publish` gives each story issue its intent, outcomes, and acceptance scenarios with no file or commit link, and shows what each write changes before asking once. It never unchecks a finished story or drops a checklist entry (a story removed from the plan keeps its entry, and publish names its open child for you to close) and keeps a found issue's title.
- **`tracker triage` and the Operation Table.** `tracker triage` labels and routes incoming issues, skips those carrying an `andthen-projection` line, puts its Agent Brief above that line, and sends a bug with an unknown cause to `triage`. The GitHub mapping for `list issues` is an exact-phrase body search across all states, and the Operation Table's placeholders are `<N>` (id or key), `<title>`, `<body-file>`, `<query>`, `<label>`; on a keyed tracker the parent's checklist names each child by its key (`ENG-123`), not `#<number>`.
- **`implement-fix` is the one no-spec change skill.** It takes a request, a review report, or a tracker item URL (working from its `## Agent Brief`, else its body), runs one round of re-validate, fix, verify, and re-check, and leaves the change in your working tree. A large Fix set goes to fresh `implementer` subagents, and an attended run ends on one question over each open Note, decision, and deferred finding.
- **`review` reports have one format, and a finding names every place its defect occurs.** A follow-up after fixes covers only what changed, earlier reports are input and never scope, and a report states the revision it reviewed. The code lens checks consumers a symbol search misses, production scale against an anchored cardinality, and resilience against the `Product` document's Proportionality facts.
- **`triage` questions its premise** after two failed fixes, looks for a root cause's other instances, and hands over to `oracle` once, when installed, before it stops. Traps go to `Learnings` and deferred fixes to the `Tech Debt` backlog.
- **`architecture` keeps `advise`, `review`, `decompose`, and `fitness`**, grading against Ousterhout's deep modules and weighing Locality of Behaviour. Modeling the domain is `domain`; `describe` maps the codebase, and `--model` adds the typed `architecture-model.json` under the `Models` location.
- **`visualize` is rebuilt small.** It draws an AndThen artifact as one self-contained HTML page with inline SVG figures under `.agent_temp/visualize/`, rendered and looked at before you get it. The 0.x modes, templates, and notes loop are gone ([ADR-027](docs/adrs/ADR-027-visualize-skill.md)).
- **`visual-validation` returns a blocking verdict it has to earn.** It lists per region what differs from the reference before deciding, judges a screen against its own feature's mockup first, else its wireframe, and recaptures after a fix.
- **`testing` names tests that cannot fail** or are coupled to structure, and its Anti-Cheat Invariant binds every mode. Sociable tests are the default.
- **The Project Document Index lists only documents that exist.** `init` asks only what it cannot infer, and the first skill that writes any other document creates it and adds its entry from a template.
- **The critical-rules starter `init` offers** asks agents to think long-term, prefer deep modules, say how they know, make Boy Scout tidies, commit only their own changes by path, wait without outliving the prompt cache, and check that a reported problem still exists before fixing it. Ask `init` to update installed rules.
- **`concise-critical` writes for a reader coming in cold.** Concision is one short-by-default rule that never cuts requested detail; a finding says in everyday words what is wrong, then what to do and where, and a question says what is being decided and what each answer leads to. Codex: re-paste `developer_instructions`.
- **Optional hooks in `hooks/` are current.** Re-copy them: `block-dangerous-commands.py` refuses force pushes and the Windows forms of its list, and `context-hint.py` shows the session's size without spending a turn.
- **No Python needed.** `tracker publish` is skill text, and no script reads or writes `plan.json`. Tests live in a root `tests/`, so an installed plugin carries runtime files only, and CI runs the suites on ubuntu, macos, and windows.
- **Smaller changes.** A GitHub issue is read with its comments, so a decision made in the thread reaches the run; `spike` builds in its own worktree and commits only its own paths; `simplify-code` proceeds with the lowest-risk subset without pausing and re-runs the checks its baseline ran; and `handoff` lists the session's uncommitted paths.

### Removed
- **Skills**: `prd`, `spec`, `exec-spec`, `preflight`, `quick-implement`, `quick-review`, `remediate-findings`, `refactor`, `map-codebase`, `ubiquitous-language`, `issue-triage`, `explain-changes`, `excalidraw-diagram`, `e2e-test`, `merge-resolve`, and `ops`.
- **Flags and modes**: `exec-plan --tdd`, `testing --mode tdd`, `review --council` and `--mode doc`, team mode (`--team`, `--max-parallel`), the tracker transport flags (`--issue`, `--from-issue`, `--to-issue`, `--to-pr`, `--create-story-issues`), `--visual`, `--skip-review`, and `--defer-shared-writes`.
- **Files and scripts**: the 12 plugin agents and `generate-codex-agents.sh`, the `State` documents and `STATE.md`, legacy FIS execution and `plan.md`, the glossary's typed model and `context-map.json`, and `scripts/validate-plan-json.sh`.

### Fixed
- **The security scan counts Semgrep findings from structured output**, so a scanner error never reads as clean.

---

## [0.40.4] – 2026-08-27

### Changed
- **`concise-critical`: substance floor, narration ban, answer-first** – concision never cuts requested detail, error output, or destructive-action confirmations; step narration ("Let me look at…") banned; conclusion-last becomes answer first / ask last; short answers stay plain prose. Codex: re-paste `developer_instructions`.

---

## [0.40.3] – 2026-08-21

### Changed
- **`concise-critical`: reference codes must be introduced** – a lead-in ties each letter to its bolded kind word before first use. Codex: re-paste `developer_instructions`.

---

## [0.40.2] – 2026-08-20

### Changed
- **"Always-on" rules/tiers renamed "always-loaded"** across docs, templates, and the `init` skill – the rules are loaded into every prompt, not running; "always-on" stays only for the review Critic sub-lens, which does run in every review.
- **CRITICAL-RULES preamble trimmed to the precedence sentence** – agent-read files don't describe themselves.

### Fixed
- **Sub-agent names stay readable.** The concision rules were leaking into identifiers ("S38r", "TDguards"): the `concise-critical` style now scopes compression to prose (names you assign stay descriptive words), and the CRITICAL-RULES delegate rule requires plain task words plus the model name in every sub-agent name. Codex: re-paste `developer_instructions`.

---

## [0.40.1] – 2026-08-19

### Changed
- **`concise-critical` output style names the AI tells it forbids** – opening/closing filler, unnamed authority, filler vocabulary, trailing "-ing" justifications, forced triads, stacked hedges – and asks for the mechanism or number instead of the adjective; a sentence that would hold for any project is cut. Reference codes now carry their kind word where used (heading or "**R1 (risk)**"), never a bare letter, and only the six standard kinds get letters – other lists number under their heading. Same rules reach Codex through `developer_instructions` – re-paste the body.
- **CRITICAL-RULES-AND-GUARDRAILS.md assumes a shared worktree** – stage by path, never whole-tree `reset`/`restore`/`stash`/`clean` or `.git/*.lock` deletion without sanction; another agent may be mid-edit.
- **CRITICAL-RULES-AND-GUARDRAILS.md tightens deliverable prose** – specs/PRDs/docs state mechanisms and numbers, not qualities (a sentence that would hold in any project is cut); dashes used sparingly (en dashes still, but prefer a period or comma).

---

## [0.40.0] – 2026-08-18

### Added
- **`concise-critical` output style – conversation-style rules at the system-prompt tier.** The plugin registers `skills/init/templates/output-styles/concise-critical.md` (critical stance, extreme concision, state-each-fact-once, plain language, conclusion last, reference codes for 3+ items) as an output style; opt in with `"outputStyle": "andthen:concise-critical"` – never forced. Codex users paste the body into `developer_instructions`.
- **`init` wires the always-on tiers at user level.** New final step, once per machine: appends CRITICAL-RULES to `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md` and sets the conversation style (`outputStyle` / Codex `developer_instructions`) on confirm – or, with **rules-only**, folds the conversation rules into the instruction files instead. Detects what is already wired, never overwrites; re-run `init` on any project to wire later. The plugin README carries a paste-prompt for wiring without init.

### Changed
- **CRITICAL-RULES-AND-GUARDRAILS.md drops the conversation-style rules** (critical stance, concision) now carried by the output style, so no rule lives in two tiers; everything sub-agents must also see – commit, attribution, date, and artifact rules – stays. The template's setup comment documents both tiers. Shell-alias system-prompt injection dropped from the wiring options.

---

## [0.39.2] – 2026-08-17

### Fixed
- **`map-codebase` merges into existing docs instead of overwriting them.** Re-runs against an existing `Stack`, `Architecture`, or `Key Dev Commands` document regenerate the derived tables (key components, integration points, stack inventories, commands) and preserve the judgment sections (system overview, data flow, key constraints), appending new items marked `(new)`; rows whose component is no longer found are flagged, not dropped. A document written to a different structure is left untouched, with the analysis written beside it as `<NAME>.discovered.md`.

---

## [0.39.1] – 2026-08-15

### Fixed
- **Review find-passes must return their findings – and stay read-only.** Find-passes now spawn as plain result-returning sub-agents: host teammate/naming options route a pass's output off the channel the orchestrator collects, so completed reports vanish silently (observed in the field); council's Agent Teams path is the sole exception and must collect each member's findings from team state. Every finding-producing child prompt also carries the skill's read-only rule, so improvised destructive verification (e.g. mutating code to test test-suite strength) runs only against an isolated copy.

---

## [0.39.0] – 2026-08-14

### Added
- **Architecture Model – a typed model of the codebase as it stands.** `architecture-model.json` (canonical schema in `references/architecture-model.md`) captures contexts, module-level nodes each anchored to a repo-relative `ref`, and evidence-tagged edges, so every drawn dependency is refutable against the code. Producers validate the invariants before writing and the atlas renderer re-checks them and refuses an invalid model; `scripts/validate-architecture-model.sh` is the AndThen-repo dev check for the same set, not a shipped gate (exit `0` valid / `1` violations / `2` bad usage).
- **`map-codebase --model` emits the model.** Nodes and edges come from dependency tooling, import scans, and change coupling; agent judgment is confined to clustering, naming, summaries, and tours, and marked `inferred`. Target altitude is 10–60 module-level nodes – file-level granularity re-clusters instead of shipping.
- **`visualize` renders it as an atlas.** A new `architecture-model` artifact type renders through a bundled deterministic Node renderer into a self-contained 3D view – contexts as drafting sheets, nodes as markers, `inferred` items dashed – with a 2D list fallback, the standard notes loop (anchored to nodes and contexts), and the same CSP-locked no-network output as every other render. Notes route back to the `andthen:architecture` skill for design follow-ups or the `andthen:map-codebase` skill for corrections.
- **Atlas navigation.** Zoom anchors on the pointer, shift/middle/two-finger drag pans (bounds-clamped), double-click on empty space recenters.
- **Domain Model – the glossary as a typed atlas artifact.** `ubiquitous-language --model` projects the canonical Ubiquitous Language document into `domain-model.json` (`Domain Model` in the Project Document Index) – a sibling kind sharing the architecture-model invariant core, checked identically by producer and renderer.
- **Typed models are transient projections.** Markdown documents and the code are the persistent sources of truth; both atlas models default to `.agent_temp/models/` and regenerate on demand – a projection disagreeing with its source is stale, never authoritative. A `Context Map`, when present, owns bounded-context identity across both kinds. Point a model's Project Document Index row at a committed path only to pin reviewed snapshots.
- **`map-codebase --model-only` refreshes the projection cheaply.** Runs only the codebase survey and model emission – no documentation outputs – so regenerating an atlas on demand stays lightweight.
- **Domain lens in the atlas.** `visualize` renders `domain-model.json` with overloaded terms floating between their contexts' sheets on dashed tethers (verbatim doc labels, italic), strikethrough avoid-term chips, and DDD-category lens chips; notes route to the `andthen:ubiquitous-language` skill. Architecture-atlas rendering is unchanged.

### Changed
- **Module-aware story slicing.** The `plan` skill gains the **Module fan-out rule** (Single-session corollary): where module/package/service boundaries are strong, stories confine to one module; genuinely cross-module features seam-split into per-module stories, interfaces in `sharedDecisions[]`. Boundary discovery consumes the Architecture Model when present.
- **Wave Discovery Triage in `exec-plan`.** Mid-run discoveries propagate at wave boundaries instead of only the end-of-run rollup: constraints append to not-yet-started stories' FIS via `ops`; contract-invalidating discoveries surface for decision (`--auto` blocks the story).
- **Dual-tool projects get one canonical instruction file.** `init` now generates `AGENTS.md` as the full root instruction file and `CLAUDE.md` as a thin `@AGENTS.md` import (Claude-specific additions below the import) instead of two byte-equivalent copies – Claude Code's official interop pattern. Partial setup offers conversion of existing duplicated pairs and counterpart creation follows the same shape.
- **Foundational Rules wiring is opt-in.** The shipped CLAUDE/AGENTS template's Foundational Rules section now carries commented setup options only – no active reference line. User-level copy into `~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md` remains the recommended wiring; `init` still installs `docs/guidelines/CRITICAL-RULES-AND-GUARDRAILS.md`.

### Fixed
- **`exec-plan --worktree` no longer requires `--team`.** Per-story worktree isolation (create → verify → squash-merge → teardown) now runs in the default sub-agent mode too; the lifecycle moved to the mode-agnostic `worktree-mode.md` reference, with `team-mode-orchestration.md` keeping only the team-side wiring.

---

## [0.38.1] – 2026-08-12

### Changed
- **Plan fix rounds are severity-gated and policy-routed.** Step 6 dispatches rework only for readiness-affecting findings (CRITICAL/HIGH, cross-story contract breaks, coverage/chain gaps, mechanical-validity defects); lesser findings fold into an occurring dispatch or land as **Documented residuals** in the completion summary – never a dedicated round. Fix dispatches route per the Sub-Agent Model Policy by heaviest finding (all-mechanical rounds downshift), and reviewer/validator reports are findings-only, citing anchors. Targets the measured dominant cost of bundle generation: remediation dispatch overhead.
- **Ops hot path slimmed.** `update-learnings` shard mechanics and `update-ledger` per-form actions moved to the skill-local references `learnings-shards.md` and `ledger-forms.md` (read on use), plus a dedup/tighten pass across the skill and its references – ~5.5k chars off every ops invocation; contracts unchanged.

### Fixed
- **Spec drift fix.** Removed stale pre-batching OPS-34 and realigned OPS-59 to the per-pair `REJECTED:` grammar (spec-only; skill behavior unchanged).
- **Learnings shard contract polish.** Shard-wins merges keep non-bullet content on every path (not only ceiling graduation), repeat-checking a trap counts as touching its topic's shard, and the Decisions `BLOCKED:` string is aligned between skill and spec.

---

## [0.38.0] – 2026-08-07

### Removed
- **Generic starter guidelines dropped.** `DEVELOPMENT-ARCHITECTURE-`, `UX-UI-`, and `WEB-DEV-GUIDELINES.md` no longer ship – frontier models follow these practices unprompted, and generic guides dilute the rules that matter. `CRITICAL-RULES-AND-GUARDRAILS.md` is now the sole starter guideline (absorbing the few unique rules); the template's guidelines section becomes a placeholder for project-authored guidelines.

### Changed
- **Learnings become a bounded index with topic shards.** `LEARNINGS.md` is capped at 150 lines: `ops update-learnings` routes entries to sharded topics, graduates overflow topics to `learnings/<topic-slug>.md`, and gains a `remove` form for check-superseded or stale entries; skills read the index whole and open only task-relevant shards. Entries stay under 200 chars (trap + pointer, postmortems linked not inlined), and recurring traps prefer encoding as a lint rule/test over prose. CRITICAL-RULES adds the matching boundary: harness auto-memory holds personal/machine-local context only – project-durable knowledge belongs in committed docs.
- **Executors investigate before blocking.** A five-rung Resolution Ladder governs ambiguity; `exec-spec --auto` may amend scenario articulation only with fixed tags/Proof, while Intent/outcome changes still stop. Review ambiguity is re-tested only with new evidence.
- **Reconciliation gates are durable.** Same-run entries stay visible, AUTO_MODE cannot self-clear them, and completion is not presented as shipped before human reconciliation. `exec-plan` persists drift/ambiguity before Done, repairs worker input blockers once, and serializes multi-repo FIS writes.
- **Discovery records sharp questions, not fog.** `clarify` emits imprecise areas as `Area to revisit:`, `now-what` excludes those from open-question counts, and signed Preflight deferrals remain execution holds.
- **Sub-agent routing runs on three tiers.** The **Sub-Agent Model Policy** owns model and effort: judgment routes to session/xhigh, implementation to top/medium, and small well-specified work to cheap/medium-or-xhigh. Availability/ceiling-checked examples otherwise inherit; dedicated agent configs are the explicit exception.
- **Browser and simplification work are capability-led.** E2E selects any qualifying browser provider; simplify-code adds a Necessity/YAGNI lens that removes only proven-inert complexity and defers observable removals without approval.
- **Generated guidance and FIS files are leaner.** Init drops generic tool tutorials; skills avoid redundant rule reloads; optional FIS sections are omitted; bound scenarios may use precise title + executable Proof without duplicated GWT. Verify describes outcomes, and OVERSIZE measures words as well as lines.
- **Review gates are consolidated.** Plan batches use one cross-cutting fresh-context review with external-claim falsification; standalone PRD/spec use one full review plus bounded verification. Plan writes batch verified or cleared FIS pointers per sub-wave, and final gap remediation must re-pass.
- **External inputs remain inert end to end.** Trust survives agent boundaries; operations and paths are re-derived/contained; PR reads and publication are SHA/repo-bound; visual HTML is escaped and CSP-locked.
- **Issue triage follows the no-attribution rule.** Tracker comments and Agent Briefs no longer add an AI-attribution marker.
- **Document/visual gates focus on substance.** Doc lint collapses into one aggregate LOW finding; visual completion uses the same canonical scenario/task sets as its KPIs.

---

## [0.37.0] – 2026-07-25

### Added
- **New `andthen:issue-triage` skill.** Triages incoming issue-tracker items into a routed backlog – one category and one recommended state per item, ratified before any write, then labels, an AI-attributed comment, and (for `ready-for-agent`) a durable agent brief; `--auto` applies only safe transitions. Distinct from the `andthen:triage` skill, which debugs a live failure.
- **New `andthen:spike` skill.** Answers exactly one named design question by building a throwaway runnable spike on a `spike/<slug>` branch, then reports a Spike Verdict; the spike is evidence, not product – it never merges and is never reused directly, only the decision flows on. Model- and user-invocable; upstream skills route empirical-unknown questions to it; screen/flow/mockup questions redirect to the `andthen:ui-ux-design` skill.
- **Three new document types.** `Issue Tracker` (`docs/ISSUE-TRACKER.md` – backend, label role mapping, and an operation table for non-GitHub trackers), `Context Map` (`docs/CONTEXT-MAP.md` – bounded contexts + integration patterns), and `Out of Scope Registry` (`docs/OUT-OF-SCOPE.md` – cross-feature rejected concepts), with ready-made templates.

### Changed
- **Issue operations resolve through a tracker backend (GitHub default).** Issue-facing skills resolve the optional `Issue Tracker` document before any issue op; absent or `Backend: GitHub` keeps the exact `gh` behavior, another named backend substitutes per its operation table with every body shape, label, and footer unchanged. PR flows stay GitHub-native.
- **`andthen:init` gains a tracker gate and recommendation-first optional docs.** A dedicated gate settles where agent workflows read and publish issues (recommend GitHub when a remote is detected, else local artifacts); optional docs now lead with a detection-derived recommendation ("default" accepts it) and add the Out of Scope Registry to the Domain group.
- **`andthen:architecture --mode strategic-design` registers a Context Map.** The accepted map graduates into the `Context Map` document (user-gated, idempotent per context/pair); the `andthen:spec`, `andthen:clarify`, and `andthen:ubiquitous-language` skills read it, and glossary clusters group by its bounded contexts.
- **`andthen:plan` names two story-sizing rules.** The **Single-session rule** – a story plus its FIS must fit one fresh-context exec run, so an `OVERSIZE:` signal (shared with the `andthen:spec` skill) means split rather than push on – and the **Wide-refactor exception** – large mechanical changes sequenced expand → migrate → contract, one build-green story per batch.
- **Firmly rejected directions graduate to the Out of Scope Registry.** The `andthen:clarify` and `andthen:prd` skills record rejected concepts (not deferrals) into the registry, and the `andthen:clarify` and `andthen:issue-triage` skills check it before acting so an already-rejected concept isn't silently re-litigated; already-implemented closures never enter it.
- **Published descriptive bodies follow a Durability rule.** PRD issues, plan-issue summaries, triage agent briefs, and comments name interfaces and behavior, not file paths, line numbers, or code snippets, so they outlive the code snapshot.

---

## [0.36.0] – 2026-07-16

### Added
- **Codex plugin channel.** The same `plugin/` directory now installs as a Codex plugin – `plugin/.codex-plugin/plugin.json` plus a repo-level Codex marketplace (`codex plugin marketplace add IT-HUSET/andthen`, then `codex plugin add andthen@andthen`). Codex caches the plugin whole, so shared references travel with it (no build step) and skills register under the same `andthen:<name>` ids as Claude Code; CI now enforces version consistency across CHANGELOG and all three plugin manifests, and Codex review agents (TOML) remain on the installer path.

### Changed
- **Sigil-free skill cross-references in shipped content.** Skill/reference/agent prose now references skills as "the `andthen:<name>` skill" – never host invocation sigils (`/andthen:<name>`, `$andthen-<name>`), which render as the wrong syntax on other hosts. The installer's slash-form rewrites are removed and a pre-copy validator rejects sigil forms – runnable standalone via `--validate-only` and CI-gated on plugin changes; `SYS-15` codifies the contract.
- **Skill descriptions trimmed to a lean trigger surface.** 27 of 29 frontmatter descriptions reworked (two already lean) to front-load the primary use case, keep 2–4 distinct trigger phrases, and drop body restatement – the always-loaded description footprint shrinks ~36% (≈1,540 → ≈980 words) with cross-skill disambiguation constraints preserved. `SYS-21` updated to codify the tightened contract.
- **Tighten pass over the five largest skill bodies.** `exec-spec`, `exec-plan`, `visualize`, `ops`, and `plan` pruned of duplication, sediment, and no-op prose (16 surgical edits, every removed fact still living at a reachable canonical); a stale `## Binding Constraints` pointer in `plan` now names the `bindingConstraints[]` array it feeds. Verified by a fresh-context contract-preservation review.
- **Skill-authoring rubric extended with skill-craft concepts.** Leading words, a four-way pruning taxonomy (Duplication/Sediment/Sprawl/No-op), gate clarity × demand, the premature-completion failure mode, and negation→positive-target steering – landed in the authoring/prompt guidelines and the project-local tighten skill.
- **`andthen:preflight` interview questions now carry decision context.** Each question leads with where the decision surfaced, what it affects, and why an unattended run would fork on it; each option states its observable consequence – enough to decide informed without re-opening the FIS, kept deliberately brief.

---

## [0.35.0] – 2026-07-05

### Changed
- **`andthen:preflight` now reconciles resolutions into the FIS body.** Ratified decisions are reworked into the sections they affect (the DECISION NOTE stays as provenance) and the resolved set is checked for contradictions before the verdict – `READY` means a coherent artifact, not just an empty ledger.
- **Review-family `--output-dir` now creates missing directories.** The directory is created (`mkdir -p`) and verified writable using the argument exactly as the caller wrote it (env-var form like `--output-dir "$VAR"` accepted) – no more re-typed existence pre-check; `BLOCKED` (auto) / warn-and-fallthrough (default) fires only on genuine create-or-write failure.
- **Sub-agent model routing is now an overridable policy.** Inherit-the-session-model + vary-effort ships as the labeled **Sub-Agent Model Policy** default in the guardrails; orchestrating skills defer to it by name, so projects/users can swap in tiered or custom strategies as first-class overrides – never version-pinned, tier aliases only.

---

## [0.34.0] – 2026-07-02

### Changed
- **`andthen:review` is leaner and proof-led** – the skill now centers reviews on a Coverage Matrix: each primary surface records evidence, positive proof, and the falsifier attempted before verdict. Test/sign-off artifacts get explicit test-contract falsification so weak assertions surface on the first pass instead of through repeated review loops.
- **`andthen:review` code lens adds a named smell baseline** – code review now checks a curated Fowler-inspired smell set as heuristic findings: project standards override it, baseline smells are never hard violations, and tooling-owned issues stay with tooling.
- **Skills infer intent from plain language – fewer flags needed.** `andthen:architecture` and `andthen:ui-ux-design` now proceed directly when your phrasing names a single mode (naming the mode so you can redirect), showing the guided menu only when the intent is genuinely ambiguous or a required input is missing. `andthen:review` picks its lens(es) from the concerns you name ("check correctness and security") above the target-signal fallback, and reads a bare "PR 42" as read-only scope.
- **Cost/outward flags stay explicit by contract.** `--council`, `--team`, `--worktree`, `--fix`, `--to-pr`, and `--to-issue` are never inferred from phrasing – they spend tokens, write code, or post externally, so they require the explicit flag. Partition fan-out is the one deliberate exception – keyed on surface shape (a semantically wide or proof-bearing diff, e.g. a standard FIS or changed tests/migrations/APIs), it makes proof-led reviews parallelize by default, with `--no-fanout` to opt out; READMEs now lead with natural-language examples and show the flag form as the equivalent.
- **`andthen:review` permits required sub-agents explicitly.** Review now treats skill invocation as permission for required review sub-agents and checks lazy-loaded delegation tooling before running inline.
- **Plugin-wide skill tightening (behavior-preserving).** Applied the same lean, proof-led pass to the rest of the skills: removed restated contracts, wrong-altitude prose, and accreted seams across 49 skill files (~-22k chars). Every deduplicated contract keeps a single reachable home; parser tokens, deterministic grammars, cross-skill contracts, and calibration catalogs are unchanged. Also fixed three drift/correctness issues found in passing – the `andthen:map-codebase` skill's read-only wording now matches its documented outputs, the `andthen:visualize` skill's static affordances list `Copy section`, and a dangling "Output Path Semantics" pointer in the `andthen:prd` skill now targets the Step 1 dispatch.

---

## [0.33.0] – 2026-06-30

### Added
- **New `andthen:preflight` skill** – an interactive convergence gate that drives a single FIS or a whole plan bundle to zero open blocking decisions before an unattended `exec-spec`/`exec-plan` run. It detects decisions via `review --mode doc`, settles open ADRs inline via `architecture --mode trade-off`, routes requirements-altitude gaps to `clarify`, interviews the user on each implementation-blocking decision, and persists every resolution by altitude; it emits a machine-stable `Preflight: READY | DEFERRED | BLOCKED` verdict, and under `--auto` it never interviews but enumerates the unresolved blocking decisions as a signal. A recommended gate – the executors honor it but never require it.

### Changed
- **`andthen:ops` records decisions** – two new write forms: `update-fis decision-note <key> <resolved|deferred>` persists a preflight decision to the FIS (resolved → `## Implementation Observations`; deferred → a signed-off `## Deferred Decisions` block), and `update-decisions still-current <topic>` appends a load-bearing non-ADR choice to the `DECISIONS.md` registry. The `Preflight:` token is registered alongside `Auto-Remediation` in the loop-convergence signal grammar; `spec`/`prd` now recommend a preflight pass on residual blocking decision Notes.

---

## [0.32.0] – 2026-06-26

### Changed
- **PRD/FIS doc self-review runs in fresh context** – the `andthen:prd` and `andthen:spec` skills run post-save doc review in fresh context; FIS review blocks `spec-ready` on unresolved architecture/requirements decision Notes, and FIS-generating callers (`andthen:plan`, `andthen:exec-plan --from-issue`) preserve that block instead of force-advancing the story.

---

## [0.31.0] – 2026-06-14

### Changed
- **Skill hot-path trimming, second wave** – slimmed the always-on `SKILL.md` prompts for the remaining 16 skills, took deeper passes on `review`/`exec-spec`/`exec-plan`/`remediate-findings`, and trimmed 9 shared references in place. Reference-only content moved to skill-local refs (progressive disclosure); restatement cut; over-specified procedure compressed. Behavior-preserving – parser tokens, cross-skill contracts, and calibration examples are unchanged.
- **Machine-stable loop-convergence signals** – the `Auto-Remediation: PENDING/STALLED/CLEAR` (`andthen:review`) and `NO-OP: no-auto-applicable-findings` (`andthen:remediate-findings`) signals now carry a documented bare-line grammar (line-anchored, no fence/indent/marker, emitted once) so a consuming workflow engine can branch deterministically without scraping markdown. The contract names `Auto-Remediation` the canonical loop input and steers consumers away from a severity-based gating count, which can disagree with fix-character routing and deadlock the loop. Emission behavior unchanged.

---

## [0.30.0] – 2026-06-14

### Changed
- **Review routing keys on fix character, not severity** – `andthen:review` and `andthen:quick-review` route a finding to the auto-apply **Fix** bucket when its correction is mechanical and bounded, not by defect severity, so bounded MEDIUM/LOW fixes are no longer stranded in **Note**. Design-judgment gaps and decision/reconciliation findings still stay Note; severity still drives the verdict.
- **Hot-path skill trimming (context efficiency)** – the 12 largest always-on `SKILL.md` bundles are ~17% leaner (−7.5k words) by relocating step-specific detail into skill-local references and cutting restatement; behavior, parser tokens, and cross-skill contracts unchanged. Lowers the context cost paid on every invocation.

### Added
- **Review→remediate loop convergence signals** – `andthen:review` emits an `Auto-Remediation: PENDING | STALLED | CLEAR` loop signal beside the `## Verdict` block, and `andthen:remediate-findings` returns a `NO-OP: no-auto-applicable-findings` terminal signal, so a converging loop escalates a no-auto-fix stall to a human once instead of churning. Loop control stays with the consumer.
- **exec-plan per-story gate honors Fix/Note routing** – a story's quick-review gate now blocks only on **Fix-routed** findings; accepted **Note-routed** findings no longer fail the story (nothing is auto-applicable) but are recorded as surfaced notes and rolled up at completion for human review.

---

Releases 0.1.0 – 0.29.0 (2026-03-13 – 2026-06-12) are culled from this file; read them in git history (`git log -p -- CHANGELOG.md`).
