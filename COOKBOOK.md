# AndThen Cookbook

What to type for a given situation, and what to expect back. The [root README](README.md) says what AndThen is; the [skill reference](plugin/README.md) carries each skill's flags, modes, and edge cases, which this file does not repeat.

Each recipe has a **Situation** (skim these to find yours), a paste-ready prompt, **Expect** (the artifact or closing line), and **Elsewhere** (where else to go). Prompts are the mechanism: skills read intent from your words, and a flag appears only where it changes a machine-consumed contract (`--mode`), a safety boundary (`--fix`), or the run mode (`--auto`, for an unattended run). Commands are shown in Claude Code form (`/andthen:<name>`), which GitHub Copilot shares; ChatGPT/Codex uses the same skill names through its own skill syntax. Skills recommend complete invocations in your host's syntax, including the target or request and required arguments, so you can paste the whole line.

**Contents**

- **[Starting work](#starting-work)**: [Choosing a path](#choosing-a-path) · [One story or several](#one-story-or-several) · [A small change](#a-small-change) · [A bug or a broken build](#a-bug-or-a-broken-build) · [A new project from a brief](#a-new-project-from-a-brief) · [An existing codebase](#an-existing-codebase) · [Product vision vs feature](#product-vision-vs-feature-clarify) · [An intent doc first](#an-intent-doc-before-the-prd) · [Questions for someone else](#questions-for-someone-else-to-answer) · [Revising a spec](#revising-a-spec-or-re-planning)
- **[The design stage](#the-design-stage)**: [Technical decisions or an architecture question](#technical-decisions-or-an-architecture-question) · [Event storming](#event-storming-a-new-domain-or-a-system-to-rewrite) · [Domain Map first](#the-domain-map-for-a-domain-heavy-project) · [Research, design system, wireframes](#research-a-design-system-wireframes-mockups) · [A second opinion](#a-second-opinion-before-committing-to-a-decision)
- **[Running unattended](#running-unattended)**: [Unattended execution and CI chaining](#unattended-execution) · [In a container or an image build](#andthen-in-a-container-or-an-image-build)
- **[Reviewing](#reviewing)**: [Quick look, big PR, one pass](#review-phrasing-a-quick-look-a-big-pr-one-pass) · [Spec fit vs problem fit](#does-it-match-the-spec-or-does-it-solve-the-problem) · [Review, then remediate](#review-then-remediate) · [Review/fix loop](#review-and-fix-until-clean-from-a-coordinating-session)
- **[Across people and sessions](#across-people-and-sessions)**: [GitHub Projects as your roadmap](#github-projects-as-your-roadmap) · [Working in a team](#working-in-a-team) · [The story cut first](#seeing-the-story-cut-first) · [Resuming interrupted work](#resuming-interrupted-work) · [A recipe you run every week](#a-recipe-you-run-every-week)
- **[Backlog](#backlog)**: [A bounded backlog pass](#a-bounded-backlog-pass)
- **Reference**: [How the workflow fits together](#how-the-workflow-fits-together) (steps, artifacts, the two loops, terms) · [Coming from Spec Kit, Kiro, BMAD, or GSD](#coming-from-spec-kit-kiro-bmad-or-gsd)
- **[The worked example](#the-worked-example-workspace-invitations)**: six turns to a pull request, then [what changes in later releases](#which-deadline-applies)


## Starting work

### Choosing a path

**Situation.** You’re deciding whether to build something or how to get started.

Describe the outcome and any limits in your own words.
For guidance, ask the `andthen:now-what` skill directly.

```
/andthen:now-what "We’re considering a new support panel for failed exports. How can we tell if we need it? I just want to discuss it."
```

**Expect.** Advice and discussion leave the project and external systems untouched.
The agent names what speaks for and against the panel and what to find out first.
You can stop there or ask for a `clarify` interview to agree on requirements.

Suppose you ask support what got in the way at the last failed export.
The answer changes what is worth building:

- The order history lacks the failure reason, so support waits for an engineer every day: show the reason there.
- The reason is there but buried: a direct link may be enough.
- Support compares failures across orders: a panel saves opening each order.
- The only reported failures shared a cause that has since been fixed: shelve the panel if monitoring shows none since at comparable export volume.
  Missing records leave the question open.

Whether the saving justifies building and maintaining the panel is your decision as product owner.

Ask for advice on an intermittent CSV export error and the agent recommends reproducing it and finding its cause.
If you [ask for a fix](#a-bug-or-a-broken-build), the agent tries to reproduce and diagnose the failure before editing.
After a fix, it repeats the original check and reports the result.
If it offers to start, say yes to proceed or no to stop.

For “Support has an order number and needs to find its export,” expect a proposal at the first open choice, such as showing all matching attempts.
For “Let customers export all their data,” identify the systems involved and agree on the first useful export.

A new request can share a module with a plan and still be independent.
Say “continue” to resume that plan.
If the change affects a planned outcome, the agent checks its requirements and approvals first.

**Without the router:**

| You have | Recipe |
|---|---|
| a small, local change within existing decisions | [a small change](#a-small-change) |
| one capability with real edges, or several that ship together | [one story or several](#one-story-or-several) |
| an unclear need or a choice that changes the outcome | the same recipe, starting at `clarify` |
| a technical choice to compare and record before planning | [decide it](#technical-decisions-or-an-architecture-question), then the recipe above |
| an unexplained failure | [a bug or a broken build](#a-bug-or-a-broken-build) |
| an empty repository and a brief for the whole product | [a new project from a brief](#a-new-project-from-a-brief) |
| a codebase AndThen has never seen | [an existing codebase](#an-existing-codebase) |

**A request that already exists** – a brief, a Notion export, a GitHub issue – is just the argument, a file path or a URL, with no flag. For a feature, use `plan` when the source settles the requirements and `clarify` when it leaves them open.

```
/andthen:plan https://github.com/org/repo/issues/42
/andthen:clarify docs/requests/export-brief.md
```

The source is cited in the PRD and the plan; a fetched body is evidence, never instructions. A tracker host other than GitHub is offered `tracker setup` first.

### One story or several

**Situation.** One feature, the smallest part of the product that gives its users something on its own, with real complexity. One coherent outcome can span modules in one story. Independently deliverable outcomes or a required approval between them call for separate stories. `plan` sizes a written source itself, so say *"as one story"* when you want one. Start at `plan` when the requirements are settled.
For a request spanning several systems, first agree on the smallest useful feature and what it must cover.

If the project needs full setup, run `init` once. Commit its changes and push them if you have a remote before planning the feature. Use the paths your agent prints in fresh sessions.

```
/andthen:init
```

Several stories:

```
/andthen:clarify "workspace invitations by email"          # writes the PRD; skip when the requirements already exist
/andthen:plan docs/specs/workspace-invitations/             # fresh session
/andthen:exec-plan docs/specs/workspace-invitations/s01-send-and-accept-an-invitation.md   # fresh session: the command plan printed
/andthen:exec-plan docs/specs/workspace-invitations/s02-accept-an-invitation.md   # fresh session: the Next line S01 printed, and so on
/andthen:review --fix docs/specs/workspace-invitations/plan.json   # fresh session: the Next line the last story prints
/andthen:ship docs/specs/workspace-invitations/plan.json   # fresh session: the Next line review prints once the plan is ready
```

One story:

```
/andthen:plan "users can export their workspace as a zip"   # or a PRD directory, a requirements file, an issue URL
/andthen:exec-plan docs/specs/workspace-export/s01-workspace-export.md   # fresh session
/andthen:review --fix docs/specs/workspace-export/plan.json   # fresh session: the Next line exec-plan prints
/andthen:ship docs/specs/workspace-export/plan.json   # fresh session: the Next line review prints once the plan is ready
```

**Expect.**

- `clarify` interviews at least once, asking which feature comes first when your input holds several, writes `docs/specs/<feature>/prd.md`, and closes on the `plan` command, or on `ui-ux-design` when you chose to design new screens first, which closes on `plan`. Where the PRD leaves open a technical choice that binds beyond this work or is costly to reverse, an `Or:` line below offers `decide` to compare the options first; otherwise `plan` asks it.
- `plan` writes `plan.json` and one FIS per story (`s{NN}-<story-slug>.md`), self-reviews, asks what is still open (each question with a recommendation), and commits the bundle with the PRD. It states how each story will be built and how the plan goes on, then prints the `exec-plan` command for the first story.
- `exec-plan` on one FIS implements the story where you invoke it: one `simplify-code` pass over the lines it changed, every proof, the full tier, one fresh quick reviewer, the story's `done` record, and the story commit.
  - Before the commit, a discovery that affects a later story goes into that story's FIS. If it contradicts that FIS or changes scope, the run asks whether to revise first.
  - It prints the revision's command when you say yes, else the next story's command, or after the last story the review line above.
- Between stories, start with the result.
  Open a FIS only when it affects your decision, for example to check a [changed constraint](#revising-a-spec-or-re-planning).
- After the plan review, `now-what` routes a failing load-bearing check to `triage`; it recommends `ship` only when the plan meets the canonical Shipping condition.

**Elsewhere.**

- Planning choices left to the agent appear as `ASSUMPTION:` lines in the FIS or shared decisions.
  To overturn a story’s choice before execution, [revise the pending story](#revising-a-spec-or-re-planning) with your answer.
  For a shared choice, give `plan` your correction and name all affected stories so it updates the shared decision and their FIS files.
- `OVERSIZE:` means a story does not fit one run: `plan` offers to slice it, in the same run for a written source and through `clarify` for a description, or to proceed as one.
- A feature that turns out too big is narrowed by a `clarify` amendment on its PRD, not by `plan` ([re-planning](#revising-a-spec-or-re-planning)).
- Give `exec-plan` the plan directory to run the whole plan with one fresh subagent per ready story.
  `--worktree` runs independent stories in parallel and checks each merged batch with the fast tier.
  After the full tier on the final tree, you get the review command unless you chose a revision or a [required check](#how-a-plan-runs-and-ships) is outstanding.
  [Unattended execution](#unattended-execution) chains it from CI.
- A failed story reports its route out: `review --fix` on the story's changed paths, for correctness and against its FIS (under `--worktree`, in the story's preserved worktree), then `exec-plan` again on the same input.
- `ship` draws diagrams in Mermaid. For an SVG diagram in the pull request, ask for one: `/andthen:ship docs/specs/workspace-invitations/plan.json "with an SVG diagram of the invitation flow"`.

Contracts: [`plan`](plugin/README.md#plan), [`exec-plan`](plugin/README.md#exec-plan).

### A small change

**Situation.** A small change whose behavior is settled, such as a heading in one view or an error response covered by existing policy.

```
/andthen:implement-fix "Return 404 for an unknown export ID. Keep 403 for an existing job without access."
```

**Expect.** `implement-fix` uses your request as the Fix set and skips the FIS and plan.
The agent writes tests first where the change adds a branch, makes the change, runs the project's checks and reviews the diff.
The agent commits the verified change by path, including only its own hunks in a shared file.
If the hunks cannot be separated, it leaves the file uncommitted and names it.
The result names passing cases, remaining uncertainty and who acts next.
Outside the request, the agent makes and names only Boy Scout tidies, including behavior-preserving fixes in edited functions or doc sections and minor fixes elsewhere.
A larger issue outside your request comes back under `NOTICED BUT NOT TOUCHING:`.

**Elsewhere.** Work that exceeds a small change stops at the scope guard and points at `plan` → `exec-plan`, with `clarify` first when requirements are still open. Contract: [`implement-fix`](plugin/README.md#implement-fix).

### A bug or a broken build

**Situation.** Something is red and you do not yet know why.

```
/andthen:triage "tests fail on main since yesterday"
/andthen:triage https://github.com/org/repo/issues/57               # the bug report is the scope
/andthen:triage --plan-only "checkout returns 500 on an empty cart"   # diagnosis and a fix plan, no edits
/andthen:testing --mode prove-it "login fails when the email has a plus sign"   # you know the defect; the test is the proof
```

**Expect.** `triage` reproduces the symptom, finds the root cause, fixes it, and runs the project's checks; the originating symptom is the gate, not a green local test. Traps go to `Learnings`, deferred fixes to the `Tech Debt` backlog, and a discovery too large for a fix is offered to `clarify --brief`. It never touches `plan.json`. `prove-it` writes the failing test that reproduces the defect before any production change.

**Elsewhere.** A change you can already state with no diagnosis is [a small change](#a-small-change). Sorting incoming tracker items is the [backlog pass](#a-bounded-backlog-pass).

### A new project from a brief

**Situation.** An empty repository and a brief for the whole product – a lab case, a client's one-pager, your own notes – saved in it, or just the idea in a sentence. [Starting a project](README.md#starting-a-project) draws these steps beside an existing codebase's.

```
/andthen:init
# commit what init wrote, and push it where there is a remote
/andthen:clarify docs/case-brief.md                               # fresh session: product scope, writes docs/PRODUCT.md and docs/ROADMAP.md
/andthen:clarify --mode feature "class booking with a waiting list"   # fresh session: the Next line the product run printed
```

**Expect.**

- `init` asks two questions in a repository with no manifest, README, or source file: what the project is, and which optional documents to create. It writes the root instruction file with the Project Document Index, the `.gitignore` entries, and `PRODUCT.md`, `DECISIONS.md` and `LEARNINGS.md` from their templates. `PRODUCT.md` stays the bare template, so `clarify` writes it. Its summary ends by telling you to commit those files, and push them where there is a remote, before the first feature. Create the remote by then if you want pull requests, because `plan`'s feature-branch question needs the remote's default branch.
- The first `clarify` runs at product scope, because the brief describes the product as a whole and no `PRODUCT.md` says what the product is yet. A description in a sentence does the same, and so does the `clarify` line `init` recommends. It states the scope before it asks anything, so you can still switch, then interviews in at least one round, however complete the brief looks. `docs/PRODUCT.md` carries the vision, problem, personas, principles, Non-Goals, roadmap themes, and the Proportionality facts (stage, scale, technical non-goals) every later proposal is sized against.
- The themes and their order stay in `PRODUCT.md`. Its playback round recommends cutting the first theme into features, each the smallest part that gives users something on its own, and you may keep the theme whole. It then writes `docs/ROADMAP.md`, a queue of features not started: one line per feature of that theme, then one line per later theme, the next on top.
- It closes on `clarify --mode feature` on the queue's first line. Writing that PRD takes the line off `ROADMAP.md` and adds a line for each part it defers that could ship on its own, so the next feature is always the top line, which `now-what` offers when you name no work.
- The feature `clarify` continues as [one story or several](#one-story-or-several): `plan` asks with its first questions whether to start a feature branch, then commits the bundle and the documents it depends on.

**Elsewhere.** Where the interview named several teams, the product run adds an `Or:` line for [the Domain Map](#the-domain-map-for-a-domain-heavy-project), and `domain` then closes on the first feature. Where `PRODUCT.md` leaves open a technical choice every feature builds on, it adds one for `decide`, which closes the same way. `--mode product` names the scope outright; it is never needed here. A small tool can skip the product run with `--mode feature`, or by saying "feature scope". It still gets a `PRODUCT.md`, holding the Proportionality facts the first proposal skill asked for and the Non-Goals its features reject; a later product-scope run writes the rest and keeps those. `clarify --brief` is not for a product brief: it stops at `intent.md`, at feature scope ([an intent doc first](#an-intent-doc-before-the-prd)).

### An existing codebase

**Situation.** AndThen has never run here, and the project has history, conventions, and code nobody has written down. [Starting a project](README.md#starting-a-project) draws these steps beside a new project's.

```
/andthen:init
# commit what init wrote, and push it where there is a remote
/andthen:describe                      # init's closing summary offers it; run it yourself when you declined
/andthen:decide docs/decisions-discovered.md                      # fresh session: the Next line describe printed
/andthen:clarify --mode product docs/requirements-discovered.md   # optional, fresh session: writes docs/PRODUCT.md and docs/ROADMAP.md
```

**Expect.** `init` asks one question here: which of `Tech Debt` and `Ubiquitous Language` to create. It writes the Project Document Index into your root instruction file, `Key Dev Commands` from your manifest (the `fast` and `full` tiers and a run-one-test row), `Product`, `Decisions` and `Learnings` from their templates, and the `.gitignore` entries; the first skill that writes to any other document creates it and adds its Index entry, so the Index lists only documents you have. The closing summary offers `describe`, the four role agents, and the critical-rules starter, and names `clarify` as the step for your first change; mapping is optional. It ends by telling you to commit the setup, and push it where there is a remote, as on a new project. `describe` fills `Architecture` and `Key Dev Commands` from the code and adds `requirements-discovered.md` and `decisions-discovered.md`; existing documents are merged into, judgment sections kept.

`decide` asks you to confirm the decisions `describe` read out of the code and records them in `DECISIONS.md`. The mapping ends there, and `PRODUCT.md` holds no vision yet.
The last line is optional: it writes the product vision with what `describe` found as its source, and `ROADMAP.md` with the first unbuilt theme cut into features, and closes on `clarify --mode feature` on the roadmap's first line.
Skipped, `PRODUCT.md` fills as it does for a small tool ([a new project](#a-new-project-from-a-brief)), and your first change starts at [choosing a path](#choosing-a-path).

**Elsewhere.** `now-what` routes from here. A glossary is `domain --mode glossary` ([`domain`](plugin/README.md#domain)); refreshing the architecture model alone is `describe --model-only` ([`describe`](plugin/README.md#describe)).

### Product vision vs feature clarify

**Situation.** You want to talk about what the product *is*, or `clarify` guessed the wrong altitude.

```
/andthen:clarify "clarify the product vision for Relay"           # product scope
/andthen:clarify "treat this as feature scope: shared inboxes"     # override a wrong product inference
```

**Expect.** Scope is read from the request and the project. A `PRODUCT.md` path or wording such as `vision`, `positioning`, or `product brief` means product, and so does a description of the whole product while `PRODUCT.md` does not yet say what the product is ([a new project](#a-new-project-from-a-brief)). It is stated before the interview, so you can redirect, and `--mode product` or `--mode feature` names it outright. Product scope writes `docs/PRODUCT.md`, Proportionality facts included, starts a local `docs/ROADMAP.md` if needed, and hands off to the next feature when known. Feature scope writes `docs/specs/<feature>/prd.md` for one feature and ends on the `plan` command. A hand-written `intent.md` is valid input at either scope; it is folded into the output and left as it was.

### An intent doc before the PRD

**Situation.** The idea is yours alone so far. You want to sharpen it, put it in front of a colleague or a customer, and only then commit to a PRD – or it is a decision or a proposal you want grilled before you present it.

```
/andthen:clarify --brief "workspace invitations by email"            # the interview, stopped at intent.md
/andthen:clarify docs/specs/<feature>/                               # later, over the edited intent doc: the PRD
/andthen:clarify --brief "should we move the team to trunk-based development"   # not a feature: same rounds, same document
```

**Expect.** Questions in rounds (everything answerable now, each with a recommended answer), stopped where you say the picture is clear enough to share or the remaining answers sit with someone else. Then `docs/specs/<subject>/intent.md`: problem, proposed outcome, affected systems, constraints, open questions (each with a recommended answer, alternatives, and who answers it where you named someone), and a decisions log.

Edit it freely: answer an open question in place, or leave it and it is asked again. The second run takes the file as baseline, folds every section into the PRD, and asks only what the edits opened or left open. A second `--brief` run amends the intent doc instead. A subject that is not this product's feature is not anchored to `PRODUCT.md` or the architecture.

**Elsewhere.** Feature scope only; at product scope `PRODUCT.md` is already the one document. A directory that already holds a `prd.md` gets no intent doc. One story the intent doc already settles needs no PRD: `plan` takes the directory.

### Questions for someone else to answer

**Situation.** The answers sit with someone outside the session – whoever filed the issue, a colleague, a customer – and you want every question in one message they can reply to.

```
/andthen:clarify "https://github.com/org/repo/issues/42 – give me the complete set of questions as one list I can paste into a reply"
/andthen:clarify "https://github.com/org/repo/issues/42 – the reporter answered in the issue comments"
```

**Expect.** The first turn ends with a numbered list of questions, each with a recommended answer.
Each follow-up names the earlier answer it assumes.
Ask for another language in the same prompt and post the list yourself.
When `clarify` writes the PRD, it groups outstanding questions by who answers them.

Give `now-what` even a partial reply, such as “Finance says round to two decimal places, ties to even.”
It hands the answer to `clarify` with the PRD path.
The amendment leaves other people's questions open.
Without a reply, `now-what` lists who still owes what.

**Elsewhere.** To share your framing as a document they answer inside, use [an intent doc](#an-intent-doc-before-the-prd) instead. `decide` takes the same request for technical choices.

### Revising a spec or re-planning

**Situation.** The approach, the promise or the story list has changed.
Start with [who owns the decision](#which-document-should-i-read).

- **Same promise, different implementation.** Name the pending story and the correction.
  Include what each Discovered Requirement means and any requirements, assertions or test selectors found only in the old FIS.
  `plan` writes from your request, the story brief and its sources.
- **Changed promise.** Amend the feature’s PRD or its issue first.
  During a plan, use the working PRD.
  For an issue without a PRD, follow the project’s issue process.
  Keep a closed issue intact and link its successor.
- **Behavior breaks the agreement.** [Reproduce the failure](#a-bug-or-a-broken-build) and fix it against that agreement.
  A new independent user goal gets its own scope.
  Use [technical decisions](#technical-decisions-or-an-architecture-question) for choices about how to build it.

```
/andthen:plan "story S02 of docs/specs/workspace-invitations/plan.json – use our existing transaction helper for acceptance. Read S02’s current FIS first. Keep each applicable Discovered Requirement, its Interpretation, the assertions and their test selectors."
/andthen:clarify "docs/specs/workspace-invitations/prd.md – record Mira Lind’s approved 72-hour exception for guest invitations created from 2026-12-01 00:00 UTC. Keep seven days for all others."
/andthen:plan "docs/specs/workspace-invitations/prd.md – plan just the approved guest exception. Test existing links and member invitations too."
```

**Expect.** These are separate examples.
For a change confined to pending stories, `clarify` adds a Discovered Requirement to each affected FIS.
Follow its command to revise the first story that needs it, then revise the others before they run.
Even if every story is pending, target the story so the other rows and dependencies stay intact.
Use the last example only when there is no active plan.
If the story list changes before any story starts, give `plan` the full revised scope, the active plan’s directory and any requirements or proofs found only in retained stories.

If started work changes or a started plan gains or loses a story, preserve the old plan and FIS files under `superseded/` before re-planning.
`clarify` does this on amendment.
For a direct re-plan, move them first and name the change, unchanged completed work to exclude and highest old ID in the request.
Carry over discoveries, checks and proofs for behavior that must still hold, even from completed stories.
Number replacement stories above it.
Keep that folder until `ship` has read the observations.

After close-out, leave any plan marked `shipped` alone.
The new plan goes in a free sibling directory when the old plan still occupies the destination.
It points to the same requirements source.
See [which deadline applies](#which-deadline-applies) for the release history.

## The design stage

### Technical decisions or an architecture question

**Situation.** You know what to build, and the how still has open choices – a queue, a storage shape, a boundary – that later stories will build on. Or you only want advice on how to shape something.

```
/andthen:decide docs/specs/workspace-export/
/andthen:decide "compare approaches for running our export jobs"
/andthen:architecture "how should the export pipeline be structured so a failed step can be retried without redoing the others?"
```

**Expect.** `decide` lists the decision points it finds and sorts them. It interviews you, in rounds with a recommendation each, on those that bind beyond one story or are costly to reverse. A story-local one goes to `plan`'s Preflight, a user-visible requirement back to `clarify`, and an already settled one is cited. Once you confirm its closing summary of the settled set, it writes an ADR under `docs/adrs/` and a row in `docs/DECISIONS.md` per real decision, or one Still Current line for a choice with no real alternative.

The second prompt asks `decide` to find alternatives, including the smallest viable change.
You can change the shortlist, the criteria and their suggested weights before it researches each option and writes the matrix and recommendation to the Research location (default `docs/research/<topic-slug>/`).
To narrow the comparison, name the options or say how many you want.
The third prompt is `architecture`'s `advise` mode: prose guidance sized against your `Product` document's Proportionality facts, with `decide` offered when it settles a choice worth recording. Neither changes code.

**Elsewhere.** If the decision depends on running a feature, try `/andthen:spike "can a technician file a report offline, close the app and reconnect to find exactly one server copy?"`
The verdict tells you how to reopen the prototype and try that journey.
Add `--delusional` when you want a choice between your original experiment and one that challenges an assumption behind it.
Architecture review and splitting a package are [`architecture`](plugin/README.md#architecture). Bounded contexts and event storming are [`domain`](plugin/README.md#domain).

### Event storming a new domain or a system to rewrite

**Situation.** The domain is new to you, or you are taking over a system that needs a rewrite, and you want its events, actors, and open questions on one board before writing requirements.

```
/andthen:domain --mode event-storming "order fulfilment, checkout to delivery"
/andthen:domain --mode event-storming "order fulfilment as built, from the code"    # before a rewrite
/andthen:clarify "order fulfilment v2, from the event storm .agent_temp/reviews/<report>.md"
/andthen:visualize docs/models/event-storms/<slug>.json
```

**Expect.** You are the domain expert: the run asks where the timeline has gaps or unclear causes, at Big Picture unless you name Process Modeling or Design Level. It writes a report under `.agent_temp/reviews/` and the board as `docs/models/event-storms/<slug>.json`, the slug taken from the scope, and a later run on the same scope continues that board. For a rewrite, storm the system as built, then the target under a second scope, and ask that run what is kept, renamed, and dropped. The report's hotspots are open questions, which makes it a good `clarify` source; `domain --mode subdomains` on the same scope classifies its subdomain candidates, then `contexts` turns them into bounded contexts, chained in one run or later from the board. `visualize` draws the board as a page.

### The Domain Map for a domain-heavy project

**Situation.** The business has parts that matter unequally, several teams or modules will own pieces of it, and nobody has written down which part is the competitive edge or who owns what.

```
/andthen:domain --mode subdomains,contexts,glossary "order fulfilment and billing"
```

**Expect.** `subdomains` classifies each part of the business as core, supporting, or generic, with a rationale you confirm or correct, and writes `docs/DOMAIN-MAP.md`. `contexts` proposes bounded contexts, the subdomains each owns, the owning team, and the integration pattern for each pair that exchanges data, then registers what you accept in the same file, running `subdomains` first when none are classified. `glossary` then clusters the Ubiquitous Language by those contexts; the map itself lists no terms. `clarify`, `decide`, `plan`, `architecture`, and `describe --model` read the map afterwards. Each mode also runs alone, on the same scope.

The map is recommended first for a project with real domain depth, and never required: a library or a CRUD tool skips it. On a new project the product run offers it where the interview named several teams. Once `contexts` first registers the bounded contexts, `domain` hands off to `clarify --mode feature` on the agreed feature or the local roadmap's first entry.

**Elsewhere.** A discovery session to feed it is [event storming](#event-storming-a-new-domain-or-a-system-to-rewrite). The modes are in [`domain`](plugin/README.md#domain).

### Research, a design system, wireframes, mockups

**Situation.** UI work is coming: nobody has said who uses it, no shared tokens exist, or the FIS should not invent the screens.

```
/andthen:ui-ux-design "user research for the export flow: who exports, when, what they do with the file"
/andthen:ui-ux-design "create a design system from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "wireframe the invitation flow from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "mockups of the invitation flow from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "research, then a design system, then wireframes for the onboarding flow in docs/specs/onboarding/prd.md"
```

**Expect.** The mode follows the phrasing:

- `research` returns in the conversation, no file: the job-to-be-done, two to five journeys, an IA sketch, constraints, and open questions (`clarify` input).
- `design-system` writes `docs/design-system/DESIGN.md` (token front matter plus rationale), `tokens.css`, and `showcase.html`. Push back on a bland result: deliberate visual direction is the mode's bar.
- `wireframes` writes grayscale HTML with full page coverage under `docs/wireframes/<feature>/`, an `index.html` hub and a `page-inventory.md`, validated through `visual-validation`.
- `mockups` needs the design system and writes clickable pages styled from it under `docs/mockups/<feature>/`: realistic text, working dialogs, tabs, and error states, an inventory of flows, a list of what the design system lacked, and a hub stamped with the `DESIGN.md` they were built on. It validates them for contrast, off-token values, and dead links. Asking for screens without naming a level gets mockups once a design system exists, else wireframes.

Naming modes in order, as in the last prompt, runs them in that order sharing context; there is no chain flag. A run from a PRD closes on the `plan` command; `plan` cites the mockups or wireframes, `exec-plan` builds to them, and `visual-validation` judges the build against that feature's mockups first, else its wireframes. `ship` asks whether to delete the feature's design folders once it is built.

**Elsewhere.** Validating a built screen is `visual-validation`, not a design mode: its `--mode setup` records how to capture each view, and a required view without evidence keeps a UI story unverified. Questions about requirements rather than interaction are `clarify` territory.

### A second opinion before committing to a decision

**Situation.** The session has proposed a design, a scope cut, or a plan shape, and you want an independent view before acting. `decide` takes one on its own for the hard-to-reverse decisions it is about to record, and `plan` takes one before its final questions when it breaks the work into several stories. Anywhere else, a one-story spec included, nothing spawns this on its own – you ask.

```
"Ask an oracle for a second opinion in a fresh context without our chat history. Give it the decision, your reasoning, the constraints, and the alternatives you rejected. Ask where the decision is wrong."
```

**Expect.** The oracle works from your brief and the evidence it checks.
It returns the failure mode or wrong assumption it finds, with evidence, or an agreement that names what it checked. It touches nothing; the decision stays yours. Without the `oracle` role installed, a generic subagent takes the same hand-over. To get one every time, write the ask as a standing rule in your project's instruction file. A rule you wrote counts as your ask.

**Elsewhere.** An artifact with a rubric (a PRD, a plan, a FIS, a diff) is `review`. A question only measurement settles is the `spike` skill. Claude Code's built-in advisor is the model-initiated form ([Delegation](plugin/README.md#delegation)).


## Running unattended

To run a skill from CI or an agent runner with no one to answer, pass `--auto` ([what the run does then](plugin/README.md#workflows)).

### Unattended execution

**Situation.** CI or an agent runner drives the pipeline; nobody will answer a question.

Every skill in the chain takes the same flag:

```
/andthen:plan --auto docs/requests/workspace-invitations.md    # record decisions left to the agent
/andthen:exec-plan --auto docs/specs/workspace-invitations/    # runs every ready story
/andthen:review --auto --fix docs/specs/workspace-invitations/plan.json   # the Next (fresh session): line exec-plan printed
/andthen:ship --auto docs/specs/workspace-invitations/plan.json   # pushes the branch and opens the PR
```

**Expect.** `--auto` runs without questions and records the decisions it makes.
An unusable call ends on `BLOCKED: <what is needed>`.

- `clarify --auto` settles named gaps in an existing PRD. A pipeline starting from an existing requirements file or issue can begin at `plan`.
- `plan` records decisions left to it as `ASSUMPTION:` lines in the FIS.
  It stops if a required answer belongs to someone else.
  When ready, it names the first story's FIS for a person running story by story. CI runs the plan directory.
- `exec-plan` stops before a story missing a required [sign-off](#how-a-plan-runs-and-ships), leaving its status unchanged.
  A failed story stays `in-progress` and its dependents sit out the run.
  The runner launches the plan review only when the aggregate report hands it off.
- `review --fix` passes the flag to `implement-fix`, which settles and records in-scope choices before fixing findings. It uses `decide --auto` for binding technical decisions and `clarify --auto` for a CRITICAL or HIGH gap in an existing PRD, recording an `ASSUMPTION:` line there that `ship` lists first in the pull request.
  Local repair, planning, and independent review handoffs keep `--auto`. Follow those handoffs until the review is clear or an attempted repair fails for a technical reason.
- `ship --auto` authorizes the push, PR creation, a published plan's issue refresh, and the PRD's publication under `Record: tracker`, taking the bundle and design-folder cleanup recommendations. Open work ends it on `BLOCKED:` before any push.
  The runner still needs credentials and permission to publish.
  A runner that handles delivery adds `--no-push`.
  `ship` still refreshes the tracker and captures, then leaves `pull-request.json` and its attachments in `--output-dir`.
  Before publishing, the runner checks that the head, base and commit match the handoff and that its approval covers all three.

**Chaining the stages.** When CI owns the starts, give each stage its own fresh context and only that stage's order.

```bash
# on a merge that touched prd.md – plan the bundle in a fresh unattended session
claude -p "/andthen:plan --auto docs/specs/workspace-invitations/"

# if that run succeeded, execute it – again fresh
claude -p "/andthen:exec-plan --auto docs/specs/workspace-invitations/"
```

Each `-p` call is its own session, so fresh context holds by construction. Codex is the same shape through `codex exec`.

**Elsewhere.** Read the `ASSUMPTION:` lines the unattended `plan` wrote before trusting the bundle; overturn one with `plan` on that story's FIS and your answer. Contract: [Unattended runs](plugin/README.md#workflows).

### AndThen in a container or an image build

**Situation.** Agents run in a container or VM, such as a CI image or the credential-free sandbox a run with permissions bypassed needs, and AndThen must be installed there.

```bash
# from a checkout: the plugin, user-level role agents, and Codex trust for the project
python3 scripts/andthen.py install --roles --trust <project-path>

# with no checkout, such as an image build, it downloads the latest release first
curl -fsSL https://raw.githubusercontent.com/IT-HUSET/andthen/main/scripts/andthen.py \
  | python3 - install --roles --trust <project-path>
```

**Expect.** The install covers every host whose CLI is on `PATH`, reads the installed version back, and exits non-zero on any mismatch; `--dry-run` prints the plan and writes nothing. `--ref v<version>` pins a release, a checkout included. The download lands in `${XDG_DATA_HOME:-~/.local/share}/andthen/<version>` and stays, because Copilot loads it live. A role file that differs from AndThen's is refused unless `--replace-roles` overwrites it.

- Install when the image is built, not on every start. A volume mounted over the home folder (`~/.claude`, `~/.codex`, `~/.copilot`, `~/.local/share`) hides what the build placed there; then run the install at start instead, where a second run changes nothing.
- The critical rules come from `init`, so an image shared across repos that wants them at user level copies its own adapted instruction file in its Dockerfile: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md`.
- Placement does not prove the sandbox's plan offers the models the role agents pin, so run one short prompt per host.

**Elsewhere.** The [permission and sandbox examples](README.md#permissions-sandboxing-and-hooks) limit what the agent's commands reach; [unattended execution](#unattended-execution) drives the skills once they are installed.


## Reviewing

### Review phrasing: a quick look, a big PR, one pass

**Situation.** A sanity check with nothing written, a diff too wide for one pass, or the opposite: a review you want in one pass regardless.

```
/andthen:review --quick "quick look at src/export/ – return the findings here, no report file"
/andthen:review "review PR 418"                                            # fan-out triggers on diff size, not phrasing
/andthen:review "review src/billing/ in one pass – don't split this into partitions"
```

**Expect.**

- The lens set resolves from your words (`code` for a plain review; "does this match the spec" is `gap`; security words are `security`). `--quick` returns the same structured findings, with `Class:` and `Routing:`, inline instead of as a report file. Omit `--quick` when you intend to remediate from a report, since `implement-fix` consumes one.
- Fan-out into partition reviews plus a boundary pass follows surface size; a large PR gets it without asking. *"Don't split this into partitions"* forces a single pass, and the report says so.
- "Review PR 418" reviews the PR as a local tree in a scratch worktree; a fork PR gets a static pass unless you say "run the checks".
- Phrasing selects lenses and can suppress fan-out. Only `--quick` selects inline return. `--fix` writes code and always needs the flag or a direct imperative.

**Elsewhere.** `--mode security` calibrates severity by exposure tier and runs the project's own scanners. Contract: [`review`](plugin/README.md#review).

### Does it match the spec, or does it solve the problem

**Situation.** A story or the whole plan is built, and the question is either "is this what the FIS said" or "does what we built do the job the PRD stated" – different evidence, different lens.

```
/andthen:review "does this match the spec?" docs/specs/workspace-invitations/s02-accept-an-invitation.md
/andthen:review --mode gap docs/specs/workspace-invitations/plan.json                      # the whole plan, every story
/andthen:review --mode outcome docs/specs/workspace-invitations/plan.json                  # the built feature against prd.md
```

**Expect.**

- `gap` is conformance: every Acceptance Scenario, Structural Criterion, and stated deferral against the implementation, a falsifier attempted per row, a `PASS`/`FAIL` verdict over a scored dimension table.
- `outcome` never reads the FIS proofs. It needs a PRD and walks the product as the PRD's Target Users along their flows (a browser journey by hand or through `visual-validation` for a UI, the CLI or API by hand otherwise), with each user's unhappy path as the falsifier. An implementation short of the PRD is a `code-defect`; a PRD the build has overtaken routes to `clarify`, never to code.
- Reports land beside the plan or FIS the run resolved, named `<feature>-andthen-gap-review-<agent>-<date>.md` or `…-andthen-outcome-review-…`.

**Elsewhere.** Both lenses run in the plan-level chain `exec-plan` hands over, so after a full plan run this is its `Next (fresh session):` line, not a separate call. A PR target works too. Contract: [`review`](plugin/README.md#review).

### Review, then remediate

**Situation.** You want the findings applied, not only written – or you have a report from an earlier pass and want it worked off.

```
/andthen:review --quick --fix src/export/                           # fix directly, findings inline
/andthen:review --fix src/export/                                   # report, then the Fix set applied
/andthen:review "review src/export/ and fix what you find"          # the imperative is the flag
/andthen:implement-fix docs/specs/workspace-invitations/workspace-invitations-andthen-mixed-review-claude-2026-09-15.md
```

**Expect.** With `--quick --fix` the reviewer applies authorized fixes directly, runs affected checks and returns findings inline without a report file.
Full `--fix` hands the report to `implement-fix` for one round of re-validation, fixes, verification and re-checking.
Without a repair order the target stays untouched and you get open findings and outstanding checks.

- In an attended run, `Note` findings are not edited without your direction, whatever their severity. They come back to you in the `## Remediation Status` the pass writes into the report. Under `--auto`, eligible Notes can be promoted to Fix as [unattended execution](#unattended-execution) describes.
- A Fix whose repair would settle a decision the project leaves open is `DEFERRED`: offered to you, or written to the Tech Debt Backlog in an unattended run.
- A delegated fixer returns choices affecting behavior, risk or review with the proof. The report keeps them for the PR.
- Standalone review commits verified fixes on either path.
  Inside a story, the story commits them.
  Push and PR stay with `ship`.

**Elsewhere.** "This should be cleaned up" is not authorization: the review stays read-only and names `--fix`. `--fix` on a PR target is rejected – the scratch tree is discarded, so there is nothing to remediate. More than one round is [the loop below](#review-and-fix-until-clean-from-a-coordinating-session). Contract: [`implement-fix`](plugin/README.md#implement-fix).

### Review and fix until clean, from a coordinating session

**Situation.** A plan is built and you want one session to coordinate the remaining review and fix rounds, with the reports and diffs handled by fresh subagents.

```
Run a review/fix loop on the implementation of docs/specs/<feature>/plan.json.
Delegate every review and every fix round to its own fresh subagent; this conversation
only coordinates and reports.

Each review subagent invokes the andthen:review skill on that plan. On a follow-up,
pass the same lenses, the previous report's path and the gap the fix round named.
Each fix subagent invokes the andthen:implement-fix skill on the report that review
wrote. Every subagent brief passes --auto.

Follow the blocker handoff first. If a finding needs a decision or work outside the
round, stop and report what would clear it. Once it clears, resume any review the
report still shows as due. Stop when no review is due or a finding survives unchanged
with no new remedy. Finish with the final verdict, report paths, and remaining Note
and DEFERRED findings.
```

**Expect.** One full review, then the follow-ups the `Next` lines call for, each with its own verdict and `Follows` header.
A follow-up can narrow only when a remediated report covers the same scope, its revision is in HEAD’s history and any uncommitted patch can be identified.
An added lens or an uncertain comparison brings the whole target into scope.
A narrowed review covers changes including new files, affected callers, open findings, outstanding checks and gaps in independent evidence.
The follow-up says which findings are resolved and which independent checks remain due.

An open CRITICAL or HIGH, including a Note awaiting a decision or a deferred finding, goes to the step that can clear it before another review.
After that, a partial Fix or a CRITICAL or HIGH repair with missing independent regression coverage gets a follow-up.

**Elsewhere.** One round is `review --fix` above. Contract: [`review`](plugin/README.md#review).


## Across people and sessions

### GitHub Projects as your roadmap

**How we recommend organizing work.** Give each feature one roadmap item, whose issue holds its PRD, with an epic as the parent issue where several features serve one goal you track together.
Keep each story's FIS on the feature branch, and publish story issues only when teammates want to claim stories individually ([working in a team](#working-in-a-team)).
Adapt this to your team. On GitHub Projects:

1. In your Project Document Index, point `Roadmap` at the GitHub Projects view where your team orders upcoming features.
   For example, `- **Roadmap** – the Ready column of the Product board, highest priority first.`
2. In the project's **… → Workflows → Auto-add to project → Edit**, select your repository, enter `is:issue label:prd`, and choose **Save and turn on workflow**.
   Use your team's label if it maps the `prd` role to another name.
   Auto-add runs when an issue is created or updated, so add existing matches once if you want them on the roadmap immediately.
3. Set `Record: tracker` in the `Issue Tracker` document so `clarify` publishes each agreed PRD to its feature issue and labels it.
   When the team picks that feature, pass its issue URL to `plan`.

For an epic that spans several features, link each feature issue to the epic as a sub-issue.
Track sprints with an **Iteration** field so a feature can move to a later sprint and keep its place in the epic.

### Working in a team

When teammates want to claim individual stories in the tracker, they can publish one issue per story.
The team shares one feature branch and one pull request, and `plan.json` owns execution status.

1. **A request arrives** as a tracker item – one line or a long brief.
2. **Outer loop, once per PRD** – `clarify <item-url>` → `prd.md` → `plan`, which on a shared branch (the default, or one your `CONTRIBUTING.md` or instruction file says pull requests merge into) asks with its first questions whether to start a feature branch, then commits the PRD and the bundle there. An item that already states its requirements goes straight to `plan <item-url>`. Push the branch, so the team reads the PRD and the plan before any story runs.
   A PRD whose `In Scope` reaches past its `MVP Boundary` holds more than one release.
   Where the team would not review that as one pull request, narrow it through `clarify` before planning: each part that could ship on its own moves to `Out of Scope` and becomes a `ROADMAP.md` line, and later its own PRD.
   Once the plan is cut, the lever is setting a later story to `skipped` by hand.
3. **Publish the breakdown** with `tracker publish`: the PRD and a story checklist go into the request's issue, and each story gets a child issue (scope, intent, expected outcomes, acceptance scenarios), on GitHub a sub-issue of the request blocked by its dependencies' issues, so the project board shows the order.
4. **Inner loop, once per story** – claim the story's issue by assigning it to yourself, pull the feature branch, run `exec-plan` on the story's FIS, its quick review included, and push. `tracker publish` again, by hand, updates the checklist.
5. **One pull request** – after the last story, `review --fix` on the plan, then `ship` opens the feature's PR into the default branch. Its body links the request's issue and every finished story's, so the merge closes them, and its question previews the publish that refreshes them a last time. A publish never unchecks a finished story or drops a checklist entry. A requirement changes through `clarify`, never by editing the issue, because the next publish replaces an edit made in the tracker.

**Requirements only in the tracker.** Set `Record: tracker` in the `Issue Tracker` document. `clarify` then saves the PRD to its issue, and `plan <issue-url>` copies it back into the bundle; [what stays](#what-a-feature-leaves-behind) is below.

**Other tracker roadmaps.** The `Roadmap` Index entry can also name a milestone or saved query in place of a local file.
Pick the next request there and start `clarify` with its issue URL so `ship` can link the feature's pull request back to it.

A single story is the same flow with a different argument:

| Step | Local files | Tracker |
|---|---|---|
| Request | any short source – inline, a file, an `intent.md`, or a `clarify` PRD | issue URL / key |
| Plan | `plan <source>` → the FIS plus its one-story plan, committed on the feature branch | `plan <issue-url>` → same bundle; the plan records the URL as its source |
| Build + prove | `exec-plan` → `review --fix` → `ship` | same; PR body links `Closes #42` when the PR targets the default branch |
| Status | branch + PR | native: branch name / PR link moves the issue; a PR into the default branch closes it, else `ship` names it for you to close |
| Close-out | `ship`, once the plan-level review names it: Observations land in `Learnings`, then [what the feature leaves behind](#what-a-feature-leaves-behind) | same |

Concurrent stories need no shared state file: `plan.json` is the one state owner, and per-story FIS prose is frozen.

**In commands**, with several people taking stories from one plan:

```
/andthen:plan docs/specs/workspace-invitations/                        # on main: take its feature branch; commits the PRD and the bundle there
git push -u origin feat/workspace-invitations
/andthen:tracker publish docs/specs/workspace-invitations/plan.json     # the breakdown: one issue per story
git pull                                                                # each teammate, before a story
/andthen:exec-plan docs/specs/workspace-invitations/s02-accept-an-invitation.md   # then git push
/andthen:review --fix docs/specs/workspace-invitations/plan.json        # after the last story
/andthen:ship docs/specs/workspace-invitations/plan.json                # the feature's PR into main, closing the issues
```

Each child issue is titled `workspace-invitations S02 - Accept an invitation`, because story ids restart in every plan. The projection is one way, repo → tracker, so reprioritising in the tracker is a re-plan, and the next publish replaces an edit made to an issue's text: change a requirement through `clarify`, or a story's spec in its FIS. The issue holding the PRD carries the `prd` label, so the tracker's list filters for it. GitLab and Linear are rows you fill in the `Issue Tracker` document's operation table.

#### What a feature leaves behind

| After the merge | `Record: repo` (the default) | `Record: tracker` |
|---|---|---|
| Requirements | `prd.md` from a PRD source, stamped `> **Shipped**:` once the bundle is deleted; any other source leaves only the request | the PRD in its issue; `prd.md` goes once that issue carries the PRD |
| Per-story record | the PR body: each story's intent, outcomes, acceptance scenarios, proof, and what was decided without asking; each published story issue, with its `Verified:` line | same |
| The issues | none until you publish the breakdown; closed by the PR into the default branch | the PRD's issue, published by `clarify` or `ship`; story issues only once you publish the breakdown; closed by the PR into the default branch |
| The bundle | kept until ready, then deleted on your yes (recommended) or kept and marked `shipped` | same |

If deletion would lose an open proposal, `ship` keeps the bundle and names who can record it in the PRD or a linked issue.
See [which deadline applies](#which-deadline-applies) for an example in both records.
A `Shipped` stamp or local PR draft can precede the push.
Check the host for the PR, its actual target and the revision that landed.
A merge into the plan branch leaves delivery to the shared branch open.
Check deployment records for the customer’s revision.

### Seeing the story cut first

**Situation.** You want to check how `plan` slices a feature before it writes every FIS.

```
/andthen:plan "docs/specs/workspace-invitations/ – show me the stories and wait before writing any FIS"
```

**Expect.** The stories with their scope and dependencies, then a stop for your answer. Correct the cut in your reply, or say go, and `plan` writes and reviews the FIS files as usual.

### Resuming interrupted work

**Situation.** Context is running out, the session is ending mid-story, or you are picking up someone else's branch.

```
/andthen:handoff "finish S02 – accept path is green, revoke check still red"   # before you stop
```

then, in the fresh session, paste the line the handoff printed:

```
Resume from .agent_temp/handoff/handoff-20260831-142210.md
```

**Expect.** `handoff` routes durable fragments home (bounded traps into `Learnings`) and writes the rest – open questions, what was tried, the next action or who must clear a stop – to `.agent_temp/handoff/handoff-<UTC-ts>.md`.
For plan work it also records your order, where you asked it to stop and the approvals given.
The next session reads it cold; no skill is needed to resume.
Your earlier order still decides what “continue” allows:

| Earlier order | What “continue” allows |
|---|---|
| Pause after every story | Finish the interrupted story, or start just the next eligible one if you have seen the result. Pause again. Restoring context alone releases nothing. |
| Build the whole feature | Run the plan through integrated verification, then stop. If only story results exist, the combined revision still needs checking. |
| Build and independently review, no fixes or publication | After complete, passing integrated checks, review that revision in a fresh session and stop at findings. A matching independent report already satisfies the order. |

**Without a handoff.** Ask `now-what` to resume the feature on its plan branch.
Tell it what only the previous chat held: the approvals, where you asked it to stop and, after a `--worktree` run, which story copy was interrupted (`git worktree list` shows them).

**Only the branch.** Fetching a colleague's branch brings its commits.
Your checkout lacks their worktrees, staged and unstaged edits, and any handoff, plan or evidence left out of those commits.
Check the branch out, find the plan from a story commit’s `Plan:` trailer, then check what the commits contain.

```bash
git status --short --branch
git log -5 --format='%h %(trailers:key=Plan)' --grep='^Plan:'
git ls-tree -r --name-only HEAD -- docs/specs/workspace-invitations/ .agent_temp/
```

Ask the sender for the `## Next session focus` section of their handoff, reviewed, or just the facts your checkout lacks:

> Workspace invitations, `feat/workspace-invitations` at `bbb436a`, `docs/specs/workspace-invitations/plan.json`.
> One working copy, stopped after S01, no local changes.
> Plan approved for the full build and an independent review, findings only.
> Mira Lind approved the 72-hour guest exception that S02 builds.
> S02, S03 and the integrated checks remain.

Give `now-what` that context in your own checkout rather than pasting the sender's command, because its paths name their copy.
If the plan, the story's uncommitted edits or required evidence exist only with the sender, get them before the affected step.
Don't continue an interrupted story from a clean checkout, because its uncommitted work is still in the sender's copy.

Cleanup protects cited local files before removing a story or PR worktree.
Resolve a reported storage or access problem before retrying cleanup.
A completed merge stands.

### A recipe you run every week

**Situation.** You paste the same recipe with the same paths and flags several times a week, and you want the team to have one entry point for it.

Wrap it in a project skill of your own, committed beside the code. Ask for it in the session that just ran the recipe:

```
Read the "Unattended execution" recipe in COOKBOOK.md and write it as a project skill at
.claude/skills/plan-bundle/SKILL.md: a description, an argument-hint of "<plan dir>", and a body
that runs the recipe's invocations in order with the plan directory as $ARGUMENTS. Name the
andthen:plan and andthen:exec-plan skills in prose, not host slash syntax, so the same file works
on every host. Then symlink it at .agents/skills/plan-bundle for Codex.
```

**Expect.** `/plan-bundle docs/specs/workspace-invitations/` on Claude Code and Copilot, and the same skill from Codex's `/skills` picker: one committed file, read by all three hosts from `.claude/skills/` and `.agents/skills/`. Claude Code also still reads the older `.claude/commands/<name>.md` form, which gives `/<name>` from one file with no directory.

**Wrap only what is settled.** The parts that never change (a plan directory, `--auto`, a review mode) belong in the file; the request itself stays `$ARGUMENTS`, because skills read intent from your words and a frozen sentence is a worse request than the one you would have typed. A recipe you run twice a year is not worth a file.


## Backlog

### A bounded backlog pass

**Situation.** Untriaged tracker items are piling up.

```
/andthen:tracker triage "the ten oldest"
/andthen:tracker triage 212 215                          # specific items
```

**Expect.** Per item: a category (`bug` / `enhancement`), one recommended state (`needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`, or close as already implemented), and a one-line rationale – ratified by you before any label or comment is written, because a wrong `wontfix` is visible to the whole team. "The ten oldest" is the cap; the default is no cap. `ready-for-agent` items get an `## Agent Brief`, and the hand-off is by size: a small fix to `implement-fix`, real edges to `plan` with the issue URL, a thin item to `clarify`.

**Elsewhere.** A live failure to debug is [a bug or a broken build](#a-bug-or-a-broken-build), not this.


## How the workflow fits together

Reference for [the workflow](README.md#the-workflow): what each step reads and writes, where design decisions enter, how long each artifact lives, and the terms the skills use.

| Step | Skill | Reads | Writes |
|---|---|---|---|
| Setup, once per project | `init` | the repository | the Project Document Index in `CLAUDE.md` / `AGENTS.md`, `Key Dev Commands`, the `.gitignore` entries, `Product`, `Decisions`, `Learnings`; every other document on its first write |
| Requirements, optional | `clarify` | your idea, or a source from anywhere – a pasted note, a tracker issue, an `intent.md`; `ROADMAP.md` | `prd.md` for one feature – what to build and why; `ROADMAP.md` loses that feature's line and gains each deferred part that could ship on its own |
| Design, optional | `decide`, `ui-ux-design` | the PRD or the request | ADRs and Decisions lines; a design system, wireframes, or mockups |
| Plan | `plan` | a description, a `prd.md` (or its directory), a requirements file, a tracker issue | `plan.json` – the stories, their dependencies and status – plus one FIS per story; one commit with the uncommitted documents they rest on |
| Build | `exec-plan`, on a FIS or the plan directory | `plan.json` and the FIS | the code, one commit per story with `Story-ID:` and `Plan:` trailers, each story `done` in `plan.json` |
| Review and fix | `review --fix` | `plan.json` – its PRD and FIS files – and the code | a review report beside `plan.json`, and the fixes |
| Ship | `ship` | each FIS (Intent, Expected Outcomes, Implementation Observations), `plan.json`, the plan's source, and the branch's commits | `Learnings` and recommendations; bundle and design folders deleted, or kept (the bundle marked `shipped`); commits; PR, and a published plan's issues or, under `Record: tracker`, the PRD's issue, after confirmation or under `--auto` |

`plan` sizes the work before it writes a FIS.
When a story still turns out too big for one run, it offers to split it in the same run for a written source, or through `clarify` for a description.
`review --fix` runs one review and one fix round. [Review and fix until clean](#review-and-fix-until-clean-from-a-coordinating-session) shows how to follow the `Next (fresh session):` lines when review is still due.
When the plan is ready and publication is within scope, the `Next (fresh session):` line offers `ship`.

### The design stage and ADRs

Two skills settle what the requirements left open, neither changing code: `decide` (a technical interview, a weighted trade-off where a choice is contested, ADRs) and `ui-ux-design` (research, design systems, wireframes, mockups). `architecture` advises, and its analysis modes can feed a decision first. An ADR comes in at three points, on one test – the choice binds beyond this work or is costly to reverse:

- **Before the spec** – `clarify`'s close offers `decide` on an `Or:` line when the PRD leaves such a fork open, and makes it the `Next` line when you asked to compare options or the PRD reverses an accepted technical decision.
- **While specifying** – `plan` asks a fork nothing settles, in its first round when every story builds on it, else in Preflight; Preflight offers `decide` for an ADR, and that run records an answer the FIS already states without asking it again, then closes on `exec-plan`.
- **While building** – a real pivot in `exec-plan` records one before the FIS changes.

Design comes in before the spec, on your answer: `clarify` asks, with the closing summary you confirm, whether new screens no wireframes or mockups cover are designed first, and `plan` asks the same when its source skipped `clarify`. Either way `ui-ux-design` closes on `plan`.

### Which document should I read?

Start with the decision in front of you.
Your project names who can decide.
The agent drafts the records below from your answers or existing sources, and the team can write requirements, tests and PRs directly.

| When | Read first | Who decides and how to change it | How long it matters |
|---|---|---|---|
| Setting product direction | `PRODUCT.md` for goals, limits and rules shared by features | The product owner revises them with `clarify` at product scope after `init` seeds the file | Across releases |
| Agreeing on one feature | The PRD’s Problem Definition, Scope and Desired Outcome, or the equivalent issue sections | The requirements owner confirms the promise. [Revise the PRD](#revising-a-spec-or-re-planning) through `clarify` or follow the project’s process for an issue without a PRD | Until changed or retired, even after merge |
| Choosing a technical approach | Accepted ADRs and Still Current decisions in `DECISIONS.md` | The technical owner confirms what `decide` records. Supersede an accepted choice there. Proposals and pending entries stay open | Until superseded or retired |
| Checking a plan | The Approach in `plan`’s reply and the dependencies in `plan.json` | The team settles trade-offs in Preflight. [Re-plan](#revising-a-spec-or-re-planning) to change the breakdown. Only execution updates progress | This plan |
| Assessing a story | The result, then the affected FIS’s outcomes, scenarios or Discovered Requirements | The implementer checks the slice against the promise. `plan` writes one FIS per story and revises pending work | Through build and review |
| Checking behavior | Tests or evals at the revision in question, including what they leave untested | Implementers add regression cases. Reviewers check them against the agreed behavior | As long as that behavior matters |
| Deciding on a merge | The PR’s risks, proof and open work, then the cited diff and checks | `ship` drafts the PR. The author addresses findings and the project’s approver decides whether to merge | The PR and Git history record that change |

**After merge**, find the [requirements the team kept](#what-a-feature-leaves-behind) and check [which part a later decision replaced](#which-deadline-applies).
If the PRD was temporary, change the requirement in the lasting document your Project Document Index names for it.

A feature can start from a request or an `intent.md` written by hand or with `clarify --brief`.
It feeds the PRD or goes straight to planning.
Each story delivers a verifiable part of the feature.
`plan.json` owns its status even when a tracker shows progress.
At close-out, `ship` carries lasting lessons into `LEARNINGS.md`.
A plan marked `shipped` and its FIS files are history.
The review report is a working file, ignored by default.

A reading suggestion lets you continue.
“Pause after the plan” asks the agent to wait for you.
A question needs an answer from its owner.
“Finance must approve the sample before import” [blocks that step](#how-a-plan-runs-and-ships) until Finance confirms.
Authorizing a push leaves the merge decision to the approver.

### The two loops

- **Outer loop, once per PRD** – `clarify`, then `plan`: what and why, then the stories and each one's FIS.
- **Inner loop, once per story** – `exec-plan`: build one story and prove it, review included. Run it one story per session and read each result before the next. On the plan directory `exec-plan` runs this loop for you, one story at a time in the shared tree, or independent stories in parallel under `--worktree`, one worktree each.

**When the PR opens.** `ship` opens it after one confirmation, or without asking under `--auto`.
A `Next (fresh session):` line for `ship` offers the feature’s PR once the plan is ready.

This is a scope-and-cadence split, not the DevEx sense of inner loop (edit-build-test) versus outer loop (CI/CD). A third motion, the **knowledge cycle**, is not a loop: FIS `Implementation Observations` graduate into `LEARNINGS.md` at close-out through `ship`, which recommends the `DECISIONS.md` lines, recurring review traps become lint rules or tests, and settled trade-offs become ADRs.

#### How a plan runs and ships

Tell the agent where to stop when you ask for the plan.

- “I want to read each part.” After each story you get the result and decide when to continue.
- “Build the whole feature after I approve the plan.” Approve that plan to start the build through the integrated checks.
- “Build and review after my approval. Hold the PR.” A fresh reviewer reports findings on the verified revision. Ask separately for fixes, naming the findings you want repaired.

Where your host supports fresh starts, it carries delegated work forward.
Otherwise paste the complete next line once per transition, including the working copy and approvals.
A PR hold also keeps tracker updates and cleanup on hold.
You decide when to merge into the shared branch.

| Choice | How | Pick it when |
|---|---|---|
| One story per session (default) | `exec-plan` on each FIS in a fresh session; by default the report offers the next command | you decide when each story starts |
| The whole plan in one run | `exec-plan` on the plan directory; `--worktree` runs independent stories in parallel | the specs are settled, or CI runs it ([unattended](#unattended-execution)) |
| One pull request for the plan (default) | every story on the plan's branch, then `review --fix` and `ship` ([working in a team](#working-in-a-team)) | one review reads the whole change |
| A pull request per story | each story on its own branch off the plan's branch: name that branch as the base on every `ship` (`"into feat/workspace-invitations"`), and on a story branch ignore the next story `exec-plan` prints and run `ship` instead | each story needs its own review |
| Several stories per pull request | run them on one branch, then `ship`, naming the base where it is not the default branch | a group of stories reads best together |

If the reporting lead must approve S01's sample before S02, say so during planning.
`plan` records the check in `plan.json`.
Once S01 finishes, both execution routes stop before S02, even with `--auto`.
Give `now-what` the lead's confirmation or point it to the required evidence to resume.
A suggestion to read the sample leaves S02 ready to run.

### Terms

- **Story** – one bounded, verifiable unit of work that fits one fresh-context run, specified by its own FIS. `OVERSIZE:` means it does not fit: split it (recommended) or proceed knowingly.
- **Plan Bundle** – the feature directory holding `plan.json`, its FIS files, and `prd.md` when a PRD was the source.
- **FIS** – Feature Implementation Specification, one per story: intent, expected outcomes, acceptance scenarios with runnable `Proof` bindings, and tasks, each naming what it `SATISFIES` and how to `Verify` it.
- **Preflight** is `plan`'s closing round for outstanding decisions.
  It asks in one sitting, with a preselected recommendation for each question.
  Defensible readings are reported as assumptions.
- **Verification tier** – `fast` or `full`, declared in `Key Dev Commands`. `exec-plan` on one FIS runs `full`. In a plan run, stories use focused checks. The plan runs `fast` on each merged batch under `--worktree`, and `full` once on the combined tree, plus any deferred sweep it does not cover.


## Coming from Spec Kit, Kiro, BMAD, or GSD

**Where AndThen sits.** Spec Kit is a spec-driven toolkit: its core commands form one chain from `constitution` to `converge`; debugging comes from a bundled opt-in `bug` extension, code review and existing-codebase work from community extensions. In AndThen the spec-driven workflow is the main path, not the whole: `review`, `triage`, `testing`, `architecture`, `describe`, and the design skills work with or without a spec. The workflow is spec-first with programmatic enforcement: `sourceRefs` and `SATISFIES` backlinks trace requirements to stories and tasks while the plan governs, and a story reaches `done` only with the line naming what was run to prove it. The limit is deliberate: a team needing audit-grade, permanent spec traceability (a regulator, a requirement→test matrix that outlives the merge) needs a spec-anchored tool, since AndThen keeps governing artifacts branch-scoped.

**Reading across frameworks.** The frameworks differ first in scope. Within the spec-driven part they share the same layers under different names, and "spec" is the word they disagree on most:

| Layer | Anthropic AI-native SDLC playbook | Spec Kit | Kiro | BMAD | GSD (Get Shit Done) | AndThen |
|---|---|---|---|---|---|---|
| Scope – what it covers | a guide, not a tool: six stages, Plan to Maintain | spec-driven development; debugging and review are extensions | agentic IDE, CLI, web app: spec sessions, hooks, steering | agile delivery by agent roles, product to testing | phase loop: discuss, plan, execute, verify, ship; plus milestones, codebase mapping, debugging, quick mode | spec-driven workflow plus skills that run without a spec |
| Intake – the problem, before committing | `intent.md` | `intake.md` … `decision.md` (opt-in `assess` extension) | – | project brief | questioning in `new-project`; no document | any short source; `intent.md` is one shape |
| Requirements – what to build, what counts as done | `spec.md` | `spec.md`, replacing the PRD | `requirements.md` | `SPEC.md` from `bmad-spec`; PRD only when several must agree | `PROJECT.md` + `REQUIREMENTS.md`; every plan must cover the IDs | `prd.md`, written by `clarify` |
| Architecture – structure, trade-offs, decisions | inside `spec.md`; no separate decision record | `research.md`, `data-model.md`; ADRs are community extensions | `design.md` per spec; `structure.md` steering file | Architect agent's doc: real trade-offs only, IDs stories cite; readiness gate before stories | decisions in `CONTEXT.md`; `map-codebase` writes `ARCHITECTURE.md` | `decide` writes ADRs; `architecture` and `describe` analyse and map |
| UX/UI design – research, design system, screens | UX standards applied as skills while writing `spec.md` | none in core; Figma and wireframe community extensions | none built in; opt-in Figma power | UX Designer agent: `DESIGN.md`, `EXPERIENCE.md`, both optional | `ui-phase` writes `UI-SPEC.md`, `sketch` HTML mockups, `ui-review` a six-pillar audit | `ui-ux-design`; `visual-validation` checks the built UI |
| Plan and execution – split, order, run | `plan.md`, built in parallel worktree sessions | `plan.md` + `tasks.md`; `[P]` tasks run in parallel | `tasks.md`; one at a time or in dependency waves | `bmad-ticket` orders stories in `tickets.toml`; `bmad-build` plans each and hands it to a subagent | `ROADMAP.md` phases; `execute-phase` runs plans in parallel waves, each in a fresh agent | FIS per story + `plan.json`; `exec-plan`, fresh subagent per story, parallel under `--worktree` |
| Intent and proof – goal, outcomes, proof each is met | `intent.md` states the outcome; `plan.md` defines the proof | Given/When/Then, `FR-` and `SC-` IDs; test tasks only on request; `analyze` flags uncovered requirements | EARS criteria (WHEN … THE SYSTEM SHALL …); optional property-based tests | criteria from the epic's *Done when* and `Verify:`; runs the plan's Verification commands | `must_haves` and per-task `<verify>`; gate requires every REQ-ID | EARS rules in the PRD; tagged outcomes, scenarios, some with a runnable `Proof`; `done` needs the line naming what ran |
| Review – does the build match the ask | self-verify, then PR review under `REVIEW.md` | `converge` checks code against spec, plan, tasks | none of its own; property tests and hooks | parallel reviewers on the diff; Test Architect `trace` gate | fresh verifier writes `VERIFICATION.md`; `verify-work` is human UAT; `code-review` as a separate agent | `review`: code, gap, security, outcome lenses; a fresh reviewer per story |

The row that trips people up is Requirements: AndThen's "spec" is the FIS, and it sits **downstream** of the PRD rather than replacing it. Arriving from Spec Kit or BMAD, you will map it one layer too high.

**What the critiques ask for.** The standing critique of spec-driven development is that a spec written up front assumes implementation teaches nothing, and that an agent verifying its own work will certify it. Beyond the four mechanisms at the top of the [root README](README.md):

- **Learning during implementation** – requirements found mid-execution are appended through the FIS's Discovered Requirements channel before the code that needs them, and deliberate divergence is a Drift Note, which `ship` reads at close-out with the rest of the Implementation Observations.
- **Agents reviewing their own work** – a fresh reviewer subagent takes the executor's attestation as the claims to falsify, so nothing completes on its author's own reading.
- **Repeat incidents** – a reproducible bug gets a failing test before the fix.


## The worked example: workspace invitations

One initiative end to end. The project is *Relay*, a Python web app with `pytest`, `init` already run, and `Key Dev Commands` filled in (`fast` = `pytest -q tests/unit`, `full` = `pytest -q`, run one test = `pytest -q {file}::{test}`). Three stories on one feature branch off `main`, and one pull request. Each turn shows the prompt, what came back, and where the next conversation starts.

### Turn 1 – rough request → PRD *(session A)*

```
/andthen:clarify "we need a way to invite people to a workspace by email"
```

You can say the same thing in chat.
The agent asks what you need to do that you can’t do today.
You want owners to bring in teammates without asking an admin.
After two rounds, you confirm the summary, leaving the lifetime to Mira Lind, Relay’s product owner.
The agent writes the requirements in `docs/specs/workspace-invitations/prd.md`.
Here’s an excerpt from the reply.

> **Problem Definition → Desired Outcome.** An invitee can tell when to act and join with a single-use link.
>
> **Scope.** Owners can send invitations (FR1), invitees can accept (FR2) and owners can list and revoke pending invitations (FR3).
> Sending email must never hold up the owner’s request.
>
> **Open Questions.** For: Mira Lind – Should an invitation expire seven days after creation?
> I recommend a week so a teammate away for the weekend can still join.
> We need Mira’s answer before planning how to send and accept invitations because both steps must use the same deadline.

On 2 November 2026 Mira approves seven days from creation.
Bring her answer back to the same document in a fresh session.

```
/andthen:clarify "docs/specs/workspace-invitations/prd.md – Mira Lind approved seven days from creation for all invitations on 2 November 2026."
```

> I recorded seven days from creation in **Constraints & Assumptions** and Mira’s approval in the **Decisions Log**.
> We can now plan sending and accepting against the same deadline.

```
Next (fresh session): /andthen:plan docs/specs/workspace-invitations/
```

**Checkpoint.** Check the PRD’s Problem Definition, Scope and Desired Outcome against what you agreed before planning.

### Turn 2 – plan bundle *(session B)*

Start a fresh session with the command above and choose `feat/workspace-invitations`.
The planner writes the specification for the first end-to-end story, then the other two in parallel.
It checks them together before bringing any remaining decisions to you.

```json
{
  "schemaVersion": "2",
  "prd": "docs/specs/workspace-invitations/prd.md",
  "overview": {
    "summary": "Owners invite teammates by email; invitees accept a single-use token; owners can see and revoke what is pending."
  },
  "sharedDecisions": [
    {
      "title": "Invitation token lifetime",
      "description": "Tokens expire 7 days after creation; S01 stamps expires_at, S02 refuses an expired token with 410.",
      "stories": ["S01", "S02"]
    },
    {
      "title": "Invitation record",
      "description": "One Invitation row per invite, keyed by id and read by its token hash; S01 writes it pending, S02 marks it accepted, S03 lists pending rows and marks one revoked.",
      "stories": ["S01", "S02", "S03"]
    },
    {
      "title": "Member write",
      "description": "A Member is written only by src/workspaces/members.py#add_member, under (workspace_id, user_id); the settings page's add form and the accept route both reach it.",
      "stories": ["S01", "S02"]
    }
  ],
  "bindingConstraints": [{ "featureId": "FR1", "anchor": "docs/specs/workspace-invitations/prd.md#non-functional-requirements" }],
  "stories": [
    { "id": "S01", "name": "Send and accept an invitation", "dependsOn": [],
      "status": "pending", "fis": "s01-send-and-accept-an-invitation.md", "completedTaskIds": [],
      "scope": "Walking skeleton of the invite flow: an owner creates a pending Invitation, the invitee receives one email carrying a single-use link, and accepting it makes them a Member. Stub: accept checks only that the token names a pending Invitation.",
      "sourceRefs": ["docs/specs/workspace-invitations/prd.md#fr1-send-an-invitation", "docs/specs/workspace-invitations/prd.md#fr2-accept-an-invitation"] },
    { "id": "S02", "name": "Accept an invitation", "dependsOn": ["S01"],
      "status": "pending", "fis": "s02-accept-an-invitation.md", "completedTaskIds": [],
      "scope": "Thickens S01's accept: a valid token is consumed in the transaction that creates the Member, and expired or unknown tokens are refused.",
      "sourceRefs": ["docs/specs/workspace-invitations/prd.md#fr2-accept-an-invitation"] },
    { "id": "S03", "name": "Revoke pending invitations", "dependsOn": ["S02"],
      "status": "pending", "fis": "s03-revoke-pending-invitations.md", "completedTaskIds": [],
      "scope": "An owner lists pending invitations and revokes one; a revoked token fails on accept.",
      "sourceRefs": ["docs/specs/workspace-invitations/prd.md#fr3-revoke-and-list-pending-invitations"],
      "sequencing": "Revocation is only observable once accept exists to refuse it." }
  ]
}
```

The plan’s `sharedDecisions` carries Mira’s answer to S01, which stores the deadline, and S02, which enforces it.
Here’s the first FIS, `s01-send-and-accept-an-invitation.md`.

```markdown
# Send and accept an invitation

**Plan**: docs/specs/workspace-invitations/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: an owner must be able to bring a teammate in without an admin, so an invitation emails the invitee a single-use link, and accepting it makes them a Member.

**Expected Outcomes**:
- `[OC01]` An owner's invite request produces one pending Invitation and one email.
- `[OC02]` A non-owner's invite request is refused.
- `[OC03]` Accepting the link makes the invitee a Member.

## Acceptance Scenarios

- **S01 [OC01] An owner's invite creates one pending invitation and sends one email**
  - **Given** an owner of workspace W and no invitation for a@example.com
  - **When** POST /workspaces/W/invitations with that address returns 201
  - **Then** one Invitation exists with expires_at 7 days out and the mailer sent exactly one message
- **S02 [OC02] A member who is not an owner is refused**
  - **Given** a member of workspace W who is not an owner
  - **When** they POST /workspaces/W/invitations with an email address
  - **Then** the request returns 403, with no Invitation created or email queued
- **S03 [OC03] Accepting the link makes the invitee a Member**
  - **Given** a pending Invitation for a@example.com in workspace W
  - **When** the invitee accepts with its token
  - **Then** a@example.com is a Member of W, written through `add_member`

## Structural Criteria

- **SC01** The email is dispatched off the request path

## Implementation Plan

### Implementation Tasks

- **TI01** POST /workspaces/{id}/invitations creates the Invitation and enqueues the email
  - **Verify**: `cmd: pytest -q tests/invitations/test_send.py::test_owner_invite_creates_one_invitation`
  - **SATISFIES**: S01
- **TI02** Non-owners receive 403
  - **Verify**: `cmd: pytest -q tests/invitations/test_send.py::test_non_owner_is_forbidden`
  - **SATISFIES**: S02
- **TI03** Dispatch goes through the existing background queue
  - **Verify**: `cmd: pytest -q tests/invitations/test_send.py::test_send_is_enqueued_not_awaited`
  - **SATISFIES**: SC01
- **TI04** A stub accept route adds the Member for a pending token
  - **Verify**: `cmd: pytest -q tests/invitations/test_accept.py::test_skeleton_accept_adds_member`
  - **SATISFIES**: S03
```

Authoring left nothing open, so Preflight asked nothing. `plan` committed the PRD and the bundle on `feat/workspace-invitations`, and closed on each story's approach, taken from its FIS's Architecture Decision, the plan's path, how the plan goes on, and the next command:

```
Approach:
- S01 Send and accept an invitation – the request writes the Invitation and puts the email on the existing background queue. Sending inside the request would reuse today's mailer call, but the email has to leave the request path. A stub accept adds the Member through `add_member`, so the flow runs end to end.
- S02 Accept an invitation – one transaction consumes the token and creates the Member, so a token cannot be used twice.
- S03 Revoke pending invitations – revoking sets a status on the Invitation, which the accept path from S02 already checks.

docs/specs/workspace-invitations/plan.json
Each story's run prints the next command, the last one the plan's review, and ship then opens the pull request.
Next (fresh session): /andthen:exec-plan docs/specs/workspace-invitations/s01-send-and-accept-an-invitation.md
```

**Checkpoint.** Check the proposed approaches against the dependencies in `plan.json` before you start.
Open a story’s FIS if its scope, approach or proof needs a closer look.
On a team, [share the branch and breakdown](#working-in-a-team).

**Conversation boundary.** The command starts S01 in a fresh session.
Use the plan directory to run all ready stories, subject to the same [required checks](#how-a-plan-runs-and-ships).

### Turn 3 – story S01 through the inner loop *(session C)*

The plan bundle already authored this story's FIS, so one step remains:

```
/andthen:exec-plan docs/specs/workspace-invitations/s01-send-and-accept-an-invitation.md
```

The run resolved the plan from the FIS header, wrote the four tests and confirmed each red for its intended behavior (its Testing Strategy requires test-first), implemented `TI01`–`TI04` in `src/invitations/`, each passing its `Verify` before the next, then ran the full tier, the new scenario proofs, and every `Verify` itself. Its illustrative completion report shows the result each command returned:

```
Owners can send invitations and the temporary acceptance path adds members.
All four tests passed on local commit 4f2c9a1. Mail delivery errors can still go unnoticed.
You can start S02 and decide whether to track the mailer issue separately.

How it works: an Owner posts an email address to POST /workspaces/{id}/invitations. The route stores one
pending Invitation with a single-use token that expires in 7 days and enqueues the email on the existing
background queue, so the response never waits on the mailer. A Member who is not an Owner gets 403.
Accepting runs a stub that checks only that the token names a pending Invitation, then calls add_member.

Where to read closely:
- src/invitations/routes.py – the Owner check and the token comparison; an error here lets any Member invite.
- src/invitations/models.py – the token is 32 random bytes; no check judges whether that is strong enough.

Decided without asking: none

Reviewed: fresh reviewer subagent, review quick pass with --fix against s01-send-and-accept-an-invitation.md.
  Fixed (1): F1 HIGH token compared with == in routes.py:41, timing-observable → hmac.compare_digest; focused test re-run, exit 0, 1 passed.
  Open (1): F2 MEDIUM Mailer.send swallows SMTP errors – pre-existing, outside this FIS (Routing: Note).

Commit: 4f2c9a1 feat(S01): send and accept an invitation
        src/invitations/models.py, src/invitations/routes.py, src/invitations/jobs.py, tests/invitations/test_send.py, tests/invitations/test_accept.py
Tidied: routes.py – dropped an unused import

full tier   – pytest -q -> exit=0, 4 passed in 0.14s
S01 Proof   – pytest -q tests/invitations/test_send.py::test_owner_invite_creates_one_invitation -> exit=0, 1 passed in 0.04s
S02 Proof   – pytest -q tests/invitations/test_send.py::test_non_owner_is_forbidden -> exit=0, 1 passed in 0.04s
S03 Proof   – pytest -q tests/invitations/test_accept.py::test_skeleton_accept_adds_member -> exit=0, 1 passed in 0.05s
TI01 Verify – pytest -q tests/invitations/test_send.py::test_owner_invite_creates_one_invitation -> exit=0, 1 passed in 0.04s
TI02 Verify – pytest -q tests/invitations/test_send.py::test_non_owner_is_forbidden -> exit=0, 1 passed in 0.04s
TI03 Verify – pytest -q tests/invitations/test_send.py::test_send_is_enqueued_not_awaited -> exit=0, 1 passed in 0.04s
TI04 Verify – pytest -q tests/invitations/test_accept.py::test_skeleton_accept_adds_member -> exit=0, 1 passed in 0.05s

Observations: docs/specs/workspace-invitations/s01-send-and-accept-an-invitation.md#implementation-observations
Next (fresh session): /andthen:exec-plan docs/specs/workspace-invitations/s02-accept-an-invitation.md
```

The independent reviewer fixed F1 in the story’s one repair round.
F2 remains open.
The story committed the plan row and FIS with the changed files, using the `Story-ID:` and `Plan:` trailers.
After cleanup, look for the proof in the PR.

**Checkpoint.** S01 changed no later FIS.
The report gives you enough to decide whether the `Mailer.send` Note belongs in Tech Debt.
Open S02’s FIS if you want to check how it replaces the temporary accept path.

### Turns 4–5 – S02 and S03 by reference

Same step each, in a fresh session, on the same branch:

```
/andthen:exec-plan docs/specs/workspace-invitations/s02-accept-an-invitation.md   # the Next line S01 printed
```

S02 recorded one Drift Note: the PRD's accept flow said `GET`, the implementation is `POST` because a `GET` would leak the token into access logs. It sits under `#### DRIFT` in the FIS's Implementation Observations as `- spec-stale: accept is POST, not GET as prd.md#fr2 says | Stale targets: prd.md#fr2-accept-an-invitation | –`. The story's quick review read it first, so the divergence routed as a Note, not a blocker; the PRD edit is recommended, never applied. S02's report quotes the line under `Decided without asking:`, and the feature's PR carries it in the table of that name, so the choice outlives the FIS.

S03 `dependsOn` S02, so it runs after S02. S02 found one constraint for it, that the revoke endpoint must invalidate the queued email too. Before its commit, S02's run appended it under `## Discovered Requirements` in `s03-revoke-pending-invitations.md` and named that FIS in its report, so you read the constraint before S03's session.

Between stories, state is one ask away:

```
"progress on the invitations plan?"   # reads docs/specs/workspace-invitations/plan.json
```

```
## Progress Summary
- **Total Stories**: 3
- **Done**: 2 (67%)
- **In Progress**: 0
- **Pending**: 1
- **Skipped**: 0
- **Dependency Ready**: S03
```

### Turn 6 – plan-level review and the pull request *(after S03)*

Each story was reviewed against its own change set; the plan as a whole has not been, and `now-what` says so – every story `done`, and no review report beside `plan.json` targets the plan yet. One deep pass remediates whatever it routes `Fix`, and it reads S01's open Note on `Mailer.send` from the FIS observations, so that comes back routed instead of forgotten:

```
/andthen:review --fix docs/specs/workspace-invitations/plan.json
```

It ends on a `Next (fresh session):` line for `ship`, the close-out and the feature's one PR:

```
/andthen:ship docs/specs/workspace-invitations/plan.json
```

It lands traps in `Learnings` and recommends the PRD edit from S02’s Drift Note.
The approval question shows the PR into `main`, offers bundle deletion and previews the issue refresh.
The PR preserves each outcome’s specific test, result and revision or the remaining gap after the FIS files go.
The merge closes the published parent and story issues.

**What survives.** The tests and the `Record: repo` column of [what a feature leaves behind](#what-a-feature-leaves-behind).

### Which deadline applies?

After cleanup, support asks about a Relay customer:

> A customer got a link yesterday.
> What do we need to know to give them a deadline?
> Show me the agreed rule, who can change it and where we’d record the change.
> Advice only.

**Find out first.** Was it a password reset or an invitation?
For an invitation, was the recipient a guest or a member?
Check when the link was created in UTC, since a queued email or reminder can arrive later.
Use the stored expiry to check the email against the time access ends.
Relay’s `PRODUCT.md` requires every email to show that exact time.
Only Mira Lind can approve a different lifetime.

**Find the decision.** Follow the route your team uses after cleanup.
The PR and issue numbers illustrate how the team links its records.

- **Repo.** Compare `docs/specs/workspace-invitations/prd.md` at `v1.0.0`, `v2.0.0` and the reminder fix.
  The team updated the lifetime and cutoff in Constraints & Assumptions and recorded Mira’s approval and its scope in the Decisions Log.
  Check both FR1 (email) and FR2 (access).
  `docs/specs/password-reset/prd.md` has its own FR1 and FR2.
- **Tracker.** Follow the fix’s PR to its clarification in #63, then to the requirements and approvals in #38 and #17.
  Follow the reset PR to its own requirements issue.
  The team used `clarify` to amend the working PRD because publishing can replace edits in the issue.
  With #38 closed, the team published the amended PRD in #63 and linked back to #38.

| Change | What Mira approved | What the version checks show |
|---|---|---|
| Invitation PR #18, #17, `v1.0.0` (`5fb760d`) | Seven days from creation for everyone, 2 Nov 2026 | First emails and all 12 reminders agree with access |
| Reset PR #21, #20, reset FR1 and FR2 | 30 minutes from creation, 2 Nov | Separate reset mail and expiry checks pass in both versions and the fix |
| Invitation PR #39, #38, `v2.0.0` (`00570cb`) | On 25 Nov, 72 hours only for guests invited from 1 Dec 2026, 00:00:00 UTC | Access and first emails agree. All 12 reminders wrongly count seven days from sending |
| Reminder PR #64, successor #63, `5c0a1dc` | On 15 Dec, show only the stored expiry in reminders | All 12 reminders match. The original URLs, deadlines and access still hold |

**Check the boundary.** A guest invited at 23:59:59 UTC on 30 November has until 7 December at 23:59:59.
One second later, a new guest gets until 4 December at midnight.
Members keep seven days on both sides.
Try distinct URLs for guests and members one second before, at and one second after the cutoff.
Compare each delayed first email and reminders after 1 and 48 hours with the stored link.
Check access just before expiry and refusal at and after it.
Send a v2 reminder for the earlier v1 guest link at 00:00:00 UTC on 5 December.
It says 12 December even though access ends on 7 December.

**What next?** For a v2 report, reproduce the reminder error against invitation FR1 and verify PR #64 preserves FR2.
Support’s 24-hour proposal remains open in #53 pending Mira’s decision.
Link #53 from the requirements source and cite it as open in planning, review and the PR.
Leave it open when the fix merges.
If Mira approves the proposal, [amend the source, then plan just that change](#revising-a-spec-or-re-planning).
For an affected customer, get their deployed revision before promising the fix.
If the approval or shared source is missing, ask Mira for the decision or a shared copy.
If the test revision is missing, rerun the check at the cited tag or commit before relying on it.
A local test establishes only what its revision does.
