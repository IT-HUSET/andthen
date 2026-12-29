# AndThen Cookbook

What to type in a given situation, and what comes back. Each recipe is a situation, a prompt to paste and adapt, and the result in a line or two. The [README](README.md) says what AndThen is; the [skill reference](plugin/README.md) carries every flag, mode and edge case.

**Say what you want in your own words.** A skill reads the mode, the scope and your limits from the sentence you give it, so most prompts below carry no flag. The few flags left are deliberate switches, such as `--fix` (a review may edit code) and `--auto` (nobody is there to answer).

Prompts are in Claude Code form (`/andthen:<skill>`), which GitHub Copilot shares; Codex uses the same skill names in its own syntax. A chain runs one step per fresh session, and each step ends by printing the next command in full, so after the first you only paste.

**Contents**

- **[Steer with a sentence](#steer-with-a-sentence)**: the words that replace a flag
- **[Starting work](#starting-work)**: [Choosing a path](#choosing-a-path) · [A small change](#a-small-change) · [A bug or a broken build](#a-bug-or-a-broken-build) · [One story or several](#one-story-or-several) · [How a plan runs and ships](#how-a-plan-runs-and-ships) · [A new project](#a-new-project-from-a-brief) · [An existing codebase](#an-existing-codebase) · [An intent doc first](#an-intent-doc-before-the-prd) · [Questions for someone else](#questions-for-someone-else-to-answer) · [Revising a spec](#revising-a-spec-or-re-planning)
- **[Design](#the-design-stage)**: [Technical decisions](#technical-decisions-or-an-architecture-question) · [Event storming](#event-storming-a-new-domain-or-a-system-to-rewrite) · [The Domain Map](#the-domain-map-for-a-domain-heavy-project) · [Research, design system, wireframes, mockups](#research-a-design-system-wireframes-mockups) · [A second opinion](#a-second-opinion-before-committing-to-a-decision)
- **[Reviewing](#reviewing)**: [A quick look, a big PR, one pass](#a-quick-look-a-big-pr-one-pass) · [Spec fit or problem fit](#does-it-match-the-spec-or-does-it-solve-the-problem) · [Review, then fix](#review-then-remediate) · [Review and fix until clean](#review-and-fix-until-clean-from-a-coordinating-session)
- **[Everyday one-liners](#everyday-one-liners)**: tests, cleanup, a built screen against its design, a diagram
- **[Running unattended](#running-unattended)**: [Unattended execution](#unattended-execution) · [In a container](#andthen-in-a-container-or-an-image-build)
- **[Across people and sessions](#across-people-and-sessions)**: [Working in a team](#working-in-a-team) · [GitHub Projects as your roadmap](#github-projects-as-your-roadmap) · [Resuming interrupted work](#resuming-interrupted-work) · [A retrospective](#run-a-retrospective) · [A recipe you run every week](#a-recipe-you-run-every-week) · [A backlog pass](#a-bounded-backlog-pass)
- **[The worked example](#the-worked-example-workspace-invitations)**: one feature in six steps
- **[Coming from Spec Kit, Kiro, BMAD, or GSD](#coming-from-spec-kit-kiro-bmad-or-gsd)**: where AndThen sits beside them

## Steer with a sentence

Add the words to the prompt of the skill named. No flag needed.

```
/andthen:plan "docs/specs/workspace-invitations/ – show me the stories and wait before writing any FIS"
```

| You want | Say | To |
|---|---|---|
| Advice only, nothing changed | "I just want to discuss it." | `now-what` |
| One story, not several | "…as one story" | `plan` |
| One feature, not the whole product | "treat this as feature scope: shared inboxes" | `clarify` |
| To see the stories before the specs are written | "show me the stories and wait before writing any FIS" | `plan` |
| A stop after every story | "I want to read each part." | `plan` |
| The whole build, but no pull request yet | "Build and review after my approval. Hold the PR." | `plan` |
| A review that also fixes | "review src/export/ and fix what you find" | `review` |
| A big review in one pass | "don't split this into partitions" | `review` |
| Questions you can forward | "give me the complete set of questions as one list I can paste into a reply" | `clarify`, `decide` |
| A narrower comparison | name the options, or say how many you want | `decide` |
| The pull request against another branch | "into feat/workspace-invitations" | `ship` |
| A diagram in the pull request | "with an SVG diagram of the invitation flow" | `ship` |
| To know where a plan stands | "progress on the invitations plan?" | any session |


## Starting work

### Choosing a path

You don't know yet whether to build something, or where to start.

```
/andthen:now-what "We’re considering a new support panel for failed exports. How can we tell if we need it? I just want to discuss it."
```

**You get** what speaks for and against, and what to find out first. Advice changes nothing in the project; ask for a `clarify` interview when you want the requirements agreed.

If you already know what you have, go straight to its recipe:

| You have | Recipe |
|---|---|
| a small, local change within existing decisions | [a small change](#a-small-change) |
| one capability with real edges, or several that ship together | [one story or several](#one-story-or-several) |
| an unclear need or a choice that changes the outcome | the same recipe, starting at `clarify` |
| a technical choice to compare and record before planning | [decide it](#technical-decisions-or-an-architecture-question), then the recipe above |
| an unexplained failure | [a bug or a broken build](#a-bug-or-a-broken-build) |
| an empty repository and a brief for the whole product | [a new project from a brief](#a-new-project-from-a-brief) |
| a codebase AndThen has never seen | [an existing codebase](#an-existing-codebase) |

A request that already exists (a brief, a Notion export, a GitHub issue) is the argument itself, a path or a URL:

```
/andthen:plan https://github.com/org/repo/issues/42        # the source settles the requirements
/andthen:clarify docs/requests/export-brief.md             # the source leaves them open
```

### A small change

You can state exactly what should change, and existing decisions cover it.

```
/andthen:implement-fix "Return 404 for an unknown export ID. Keep 403 for an existing job without access."
```

**You get** the change, test-first where it adds a branch, with the project's checks run, the diff reviewed and the result committed. A larger issue it noticed comes back under `NOTICED BUT NOT TOUCHING:`, and work too big for this stops and points at `plan`. Reference: [`implement-fix`](plugin/README.md#implement-fix).

### A bug or a broken build

Something is red and you don't know why.

```
/andthen:triage "tests fail on main since yesterday"
/andthen:triage https://github.com/org/repo/issues/57                 # the bug report is the scope
/andthen:triage --plan-only "checkout returns 500 on an empty cart"   # diagnosis and a fix plan, no edits
/andthen:testing "prove it with a test: login fails when the email has a plus sign"
```

**You get** the symptom reproduced, the root cause, the fix, and the original symptom checked again, because a green local test is not the gate. The last prompt is for a defect you already understand: it writes the failing test before any production change. Reference: [`triage`](plugin/README.md#triage), [`testing`](plugin/README.md#testing).

### One story or several

A feature with real edges. `plan` sizes a PRD, a requirements file or an issue itself, and a one-line description stays one story. Say "as one story" when you want one from a written source.

```
/andthen:init                                                             # once per project, then commit what it wrote
/andthen:plan "users can export their workspace as a zip"                 # or a PRD directory, a requirements file, an issue URL
/andthen:exec-plan docs/specs/workspace-export/s01-workspace-export.md    # builds and proves the story
/andthen:review --fix docs/specs/workspace-export/plan.json               # one review of the whole plan
/andthen:ship docs/specs/workspace-export/plan.json                       # the pull request
```

**You get** a spec per story (the FIS) and a `plan.json`, each story built, proved, reviewed and committed, then one review of the plan and one pull request.

- **Requirements still open?** Start with `/andthen:clarify "workspace invitations by email"`. It interviews you and writes the PRD that `plan` takes. The [worked example](#the-worked-example-workspace-invitations) follows that path through three stories.
- **The whole plan in one run:** give `exec-plan` the plan directory. `--worktree` runs independent stories in parallel.
- **Choices made for you** are `ASSUMPTION:` lines in the FIS. Overturn one by [revising the story](#revising-a-spec-or-re-planning) with your answer.
- **A story too big for one run** is flagged `OVERSIZE:`, and `plan` offers to split it, through `clarify` when the source was a description.
- **More than one release in the PRD?** Before planning: `/andthen:clarify "docs/specs/<feature>/prd.md – keep the first release; defer the rest as features of their own"`. Each deferred part becomes a `Roadmap` line, and later its own PRD.

Reference: [`plan`](plugin/README.md#plan), [`exec-plan`](plugin/README.md#exec-plan).

### How a plan runs and ships

You want to decide where the run waits for you, and how many pull requests the plan becomes. Put the stop in the prompt that asks for the plan.

```
/andthen:plan "docs/specs/workspace-invitations/ – I want to read each part."
/andthen:plan "docs/specs/workspace-invitations/ – build the whole feature after I approve the plan."
/andthen:plan "docs/specs/workspace-invitations/ – build and review after my approval. Hold the PR."
/andthen:plan "docs/specs/reporting/ – the reporting lead must approve S01's sample before S02."
```

**You get**, in the same order:

- the result after each story, with the next one waiting for your word.
- the whole build through the integrated checks, started by your approval of the plan.
- that build plus a fresh reviewer's findings, then a stop before `ship`. Fixes are a separate ask, naming the findings you want repaired.
- a run that stops before S02 until the lead confirms, even under `--auto`. Give `now-what` the confirmation to resume.

A suggestion to read something stops nothing, and the merge stays yours.

| Pull requests | How |
|---|---|
| One for the plan (default) | every story on the plan's branch, then `review --fix` and `ship` |
| One per story | each story on its own branch off the plan's branch. Say "into feat/workspace-invitations" on every `ship`, and run `ship` where the report offers the next story |
| One for several stories | run them on one branch, then `ship`, naming the base when it is not the default branch |

Reference: [`plan`](plugin/README.md#plan), [`exec-plan`](plugin/README.md#exec-plan), [`ship`](plugin/README.md#ship).

### A new project from a brief

An empty repository and a brief for the whole product, or just the idea in a sentence.

```
/andthen:init                                                         # then commit what it wrote
/andthen:clarify docs/case-brief.md                                   # the product: writes docs/PRODUCT.md and docs/ROADMAP.md
/andthen:clarify --mode feature "class booking with a waiting list"   # the first feature: the line the product run prints
```

**You get** `PRODUCT.md` (vision, users, non-goals, and the stage and scale every later proposal is sized against) and a `ROADMAP.md` whose top line is the next feature. Each feature then goes [one story or several](#one-story-or-several), and `now-what` offers the top line whenever you name no work.

- A small tool can skip the product run: start at the feature, or say "feature scope".
- `clarify` states the scope it read before its first question, so you can still redirect. Later, `/andthen:clarify "clarify the product vision for Relay"` revises the product document.
- Create the remote before the first feature if you want pull requests.

Reference: [`init`](plugin/README.md#init), [`clarify`](plugin/README.md#clarify).

### An existing codebase

AndThen has never run here, and the project has history nobody wrote down.

```
/andthen:init                                                     # then commit what it wrote
/andthen:describe                                                 # optional: map the code
/andthen:decide docs/decisions-discovered.md                      # confirm the decisions describe read out of the code
/andthen:clarify --mode product docs/requirements-discovered.md   # optional: the product vision and a roadmap
```

**You get** the Project Document Index in your instruction file and the dev commands from your manifest. Mapping adds the architecture docs plus the requirements and decisions it found, for you to confirm. Only `init` is needed: your first change can start at [choosing a path](#choosing-a-path) right after it. Reference: [`init`](plugin/README.md#init), [`describe`](plugin/README.md#describe).

### An intent doc before the PRD

The idea is yours alone so far, and you want to sharpen it and show it to someone before committing to a PRD. It works for a proposal or a decision too.

```
/andthen:clarify --brief "workspace invitations by email"
/andthen:clarify --brief "should we move the team to trunk-based development"
/andthen:clarify docs/specs/<feature>/                # later, over the edited intent doc: the PRD
```

**You get** `docs/specs/<subject>/intent.md`: the problem, the proposed outcome, constraints, and the open questions, each with a recommended answer. Edit it or hand it round. The later run folds it into the PRD and asks only what is still open.

### Questions for someone else to answer

The answers sit with whoever filed the issue, a colleague or a customer, and you want every question in one message they can reply to.

```
/andthen:clarify "https://github.com/org/repo/issues/42 – give me the complete set of questions as one list I can paste into a reply"
/andthen:clarify "https://github.com/org/repo/issues/42 – the reporter answered in the issue comments"
/andthen:now-what "Finance says round to two decimal places, ties to even."   # a partial answer is enough
```

**You get** a numbered list, each question with a recommended answer; ask for another language in the same prompt. A reply goes back into the PRD and leaves other people's questions open, and `now-what` lists who still owes what. `decide` takes the same request for technical choices.

### Revising a spec or re-planning

The approach, the promise or the story list has changed.

```
# same promise, different implementation: revise the pending story
/andthen:plan "story S02 of docs/specs/workspace-invitations/plan.json – use our existing transaction helper for acceptance. Read S02’s current FIS first. Keep each applicable Discovered Requirement, its Interpretation, the assertions and their test selectors."

# the code moved since planning: revise the pending story and check it against the code
/andthen:plan --cold-read "story S03 of docs/specs/workspace-invitations/plan.json – the invitation service was refactored since planning. Read S03’s current FIS first and keep its Discovered Requirements."

# the promise changed: amend the PRD first
/andthen:clarify "docs/specs/workspace-invitations/prd.md – record Mira Lind’s approved 72-hour exception for guest invitations created from 2026-12-01 00:00 UTC. Keep seven days for all others."

# no active plan: plan just the change
/andthen:plan "docs/specs/workspace-invitations/prd.md – plan just the approved guest exception. Test existing links and member invitations too."
```

**You get** only the named part rewritten.

- `plan` writes a story's FIS afresh from your request and its sources, so name what must survive from the old one, as the first prompt does.
- A PRD amendment adds a Discovered Requirement to each pending story it affects and prints the command that revises the first. Revise the others before they run.
- Once a story has started, its row and FIS stay as written. A change to its work, or a story added to a started plan, becomes new stories in the same plan: name the change and the discoveries, checks and proofs that must still hold, even from completed stories.
- `--cold-read` has fresh readers do the executor's job on the revised FIS against today's code and fixes what they find stale before Preflight. It works on a whole bundle too.
- To drop a story that is not done from a plan already cut, set its status to `skipped` in `plan.json` by hand, and do the same for each story that depends on it, which otherwise stays blocked.
- A plan marked `shipped` is history. Plan the change in a free sibling directory against the same requirements. Under `Record: tracker`, give `clarify` the PRD's issue URL instead of `prd.md`.
- Behavior that breaks the agreement is [a bug](#a-bug-or-a-broken-build), not a revision.

Reference: [`plan`](plugin/README.md#plan), [`clarify`](plugin/README.md#clarify).


## The design stage

### Technical decisions or an architecture question

You know what to build, and the how still has open choices that later stories build on. Or you only want advice.

```
/andthen:decide docs/specs/workspace-export/                          # settle the technical choices a PRD leaves open
/andthen:decide "compare approaches for running our export jobs"      # a weighted comparison
/andthen:architecture "how should the export pipeline be structured so a failed step can be retried without redoing the others?"
/andthen:spike "can a technician file a report offline, close the app and reconnect to find exactly one server copy?"
```

**You get**

- from `decide`, an interview on the choices that bind beyond one story or are costly to reverse, each with a recommendation, then an ADR under `docs/adrs/` and a row in `docs/DECISIONS.md` per real decision. In a comparison you can change the shortlist, the criteria and their weights before it researches the options.
- from `architecture`, advice in prose, sized to your project. It changes no code.
- from `spike`, a throwaway prototype and a verdict, for a question only running the thing answers. `--delusional` adds a bolder experiment that challenges an assumption behind yours.

Reference: [`decide`](plugin/README.md#decide), [`architecture`](plugin/README.md#architecture), [`spike`](plugin/README.md#spike).

### Event storming a new domain or a system to rewrite

The domain is new to you, or you are taking over a system, and you want its events, actors and open questions on one board before writing requirements.

```
/andthen:domain --mode event-storming "order fulfilment, checkout to delivery"
/andthen:domain --mode event-storming "order fulfilment as built, from the code"    # before a rewrite
/andthen:clarify "order fulfilment v2, from the event storm .agent_temp/reviews/<report>.md"
/andthen:visualize docs/models/event-storms/<slug>.json
```

**You get** a report and a board, with you as the domain expert asked where the timeline has gaps. Its hotspots are open questions, which makes the report a good `clarify` source, and `visualize` draws the board as a page. For a rewrite, storm the system as built, then the target, and ask what is kept, renamed and dropped. Reference: [`domain`](plugin/README.md#domain).

### The Domain Map for a domain-heavy project

Several teams or modules will own parts of the business, and nobody has written down which part is the competitive edge or who owns what.

```
/andthen:domain --mode subdomains,contexts,glossary "order fulfilment and billing"
```

**You get** `docs/DOMAIN-MAP.md`: each part of the business classed as core, supporting or generic, the bounded contexts with their owners and how each pair integrates, and a glossary grouped by context. You confirm or correct each step, and each mode also runs alone. A library or a CRUD tool skips the map. Reference: [`domain`](plugin/README.md#domain).

### Research, a design system, wireframes, mockups

UI work is coming, and the spec should not invent the screens.

```
/andthen:ui-ux-design "user research for the export flow: who exports, when, what they do with the file"
/andthen:ui-ux-design "create a design system from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "wireframe the invitation flow from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "mockups of the invitation flow from docs/specs/workspace-invitations/prd.md"
/andthen:ui-ux-design "research, then a design system, then wireframes for the onboarding flow in docs/specs/onboarding/prd.md"
```

**You get** what the wording names: research as an answer in the conversation, a design system under `docs/design-system/`, grayscale wireframes under `docs/wireframes/<feature>/`, or clickable mockups under `docs/mockups/<feature>/`, which need the design system. Name several in order, as in the last prompt, and they run as one chain. `plan` then cites the screens, `exec-plan` builds to them, and `visual-validation` judges the build against them. Reference: [`ui-ux-design`](plugin/README.md#ui-ux-design).

### A second opinion before committing to a decision

The session has proposed a design, a scope cut or a plan shape, and you want an independent view before acting.

```
Ask an oracle for a second opinion in a fresh context without our chat history. Give it the decision, your reasoning, the constraints, and the alternatives you rejected. Ask where the decision is wrong.
```

**You get** the wrong assumption or failure mode it finds, with evidence, or an agreement that names what it checked. It touches nothing, and the decision stays yours. To get one every time, write the ask as a rule in your project's instruction file. Reference: [Delegation](plugin/README.md#delegation).


## Reviewing

### A quick look, a big PR, one pass

```
/andthen:review --quick "quick look at src/export/ – return the findings here, no report file"
/andthen:review "review PR 418"
/andthen:review "review src/billing/ in one pass – don't split this into partitions"
/andthen:review "security review of src/auth/"
```

**You get** findings by severity, in a report file unless you pass `--quick`. Your words pick the lens: a plain review reads the code, and security words bring the security lens. A large diff is split into partitions on its own. A PR is reviewed in a scratch copy; on a fork PR, say "run the checks" if you want them run. Reference: [`review`](plugin/README.md#review).

### Does it match the spec, or does it solve the problem

A story or the whole plan is built. The two questions need different evidence.

```
/andthen:review "does this match the spec?" docs/specs/workspace-invitations/s02-accept-an-invitation.md
/andthen:review --mode gap docs/specs/workspace-invitations/plan.json          # every story against its spec
/andthen:review --mode outcome docs/specs/workspace-invitations/plan.json      # the built feature against its PRD
```

**You get**, for the spec question, every acceptance scenario and criterion checked against the code, with a `PASS` or `FAIL` verdict. For the problem question, the product walked as the PRD's users along their flows, unhappy paths included. Reports land beside the plan. After a full plan run, the review `exec-plan` prints next covers both. Reference: [`review`](plugin/README.md#review).

### Review, then remediate

You want the findings fixed, not only listed, or you have a report from an earlier pass.

```
/andthen:review "review src/export/ and fix what you find"
/andthen:review --quick --fix src/export/                 # a small change: fix directly, findings inline
/andthen:implement-fix docs/specs/workspace-invitations/workspace-invitations-andthen-mixed-review-claude-2026-09-15.md
```

**You get** one round. With `--quick --fix` the reviewer fixes and re-checks directly and returns the findings inline, with no report file. Full `--fix` writes the report and hands it to `implement-fix`, which fixes and verifies from it. Either way a standalone review commits the verified fixes; inside a story the story commits them, and push and PR stay with `ship`.

- Findings that need your call come back as `Note` instead of being edited.
- "This should be cleaned up" is no order to fix. Without `--fix` or a direct "fix it", the target stays untouched and you get the open findings and outstanding checks.
- `--fix` on a PR target is rejected, because its scratch copy is discarded.

Reference: [`implement-fix`](plugin/README.md#implement-fix).

### Review and fix until clean, from a coordinating session

A plan is built, and you want one session to coordinate the remaining review and fix rounds.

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

**You get** one full review, then narrower follow-ups, each saying which findings are resolved and which checks are still due. It ends with the final verdict and what stays open.


## Everyday one-liners

Each skill also works on its own, with no spec or plan.

```
/andthen:testing src/billing/                                                                # write tests for a scope
/andthen:simplify-code src/billing/invoice.ts                                                # same behavior, less code
/andthen:architecture "should I use event sourcing for the order domain?"                    # advice, text only
/andthen:visual-validation "checkout screen, mobile and desktop" docs/mockups/checkout/      # a built screen against its design
/andthen:visualize docs/specs/export/plan.json                                               # the plan as a diagram
```

Reference: [every skill](plugin/README.md#skill-reference).


## Running unattended

### Unattended execution

CI or an agent runner drives the pipeline, and nobody will answer a question. Every skill in the chain takes `--auto`:

```
/andthen:plan --auto docs/requests/workspace-invitations.md
/andthen:exec-plan --auto docs/specs/workspace-invitations/                 # runs every ready story
/andthen:review --auto --fix docs/specs/workspace-invitations/plan.json
/andthen:ship --auto docs/specs/workspace-invitations/plan.json             # pushes the branch and opens the PR
```

From CI, give each stage its own fresh session:

```bash
claude -p "/andthen:plan --auto docs/specs/workspace-invitations/"
claude -p "/andthen:exec-plan --auto docs/specs/workspace-invitations/"     # only if the previous run succeeded
```

**You get** runs that ask nothing and record each choice they make as an `ASSUMPTION:` line. Read those before trusting the result, and overturn one by [revising the story](#revising-a-spec-or-re-planning). A run that cannot continue ends on `BLOCKED: <what is needed>`. A runner that handles delivery itself adds `--no-push` to `ship`. Codex is the same shape through `codex exec`. Reference: [Unattended runs](plugin/README.md#workflows).

### AndThen in a container or an image build

Agents run in a container or VM, such as a CI image or a sandbox, and AndThen must be installed there.

```bash
# from a checkout: the plugin, user-level role agents, and Codex trust for the project
python3 scripts/andthen.py install --roles --trust <project-path>

# with no checkout, such as an image build, it downloads the latest release first
curl -fsSL https://raw.githubusercontent.com/IT-HUSET/andthen/main/scripts/andthen.py \
  | python3 - install --roles --trust <project-path>
```

**You get** the plugin on every host whose CLI is on `PATH`, with the installed version read back and a non-zero exit on any mismatch.

- `--dry-run` prints the plan and writes nothing. `--ref v<version>` pins a release. `--replace-roles` overwrites a role file that differs from AndThen's, which is otherwise refused.
- The download lands in `${XDG_DATA_HOME:-~/.local/share}/andthen/<version>` and stays, because Copilot loads it live.
- Install when the image is built. A volume mounted over the home folder (`~/.claude`, `~/.codex`, `~/.copilot`, `~/.local/share`) hides what the build placed there, so install at start instead; a second run changes nothing.
- The critical rules come from `init`. An image shared across repos that wants them at user level copies its own instruction file in its Dockerfile: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md`.
- Run one short prompt per host afterwards, because a finished install does not prove the sandbox's plan offers the models the role agents pin.

Limiting what the agent's commands reach is in the [permission and sandbox examples](README.md#permissions-sandboxing-and-hooks).


## Across people and sessions

### Working in a team

Several people take stories from one plan: one feature branch, one pull request.

```
/andthen:plan docs/specs/workspace-invitations/                        # on main: take its feature branch; commits the PRD and the bundle there
git push -u origin feat/workspace-invitations
/andthen:tracker publish docs/specs/workspace-invitations/plan.json     # optional: one issue per story, to claim
git pull                                                                # each teammate, before a story
/andthen:exec-plan docs/specs/workspace-invitations/s02-accept-an-invitation.md   # then git push
/andthen:review --fix docs/specs/workspace-invitations/plan.json        # after the last story
/andthen:ship docs/specs/workspace-invitations/plan.json                # the feature's PR into main, closing the issues
```

**You get** a plan the team can read before any story runs, a story issue each teammate assigns to themself, and one pull request that closes them. `plan.json` on the branch owns the status. Change a requirement through `clarify`, never by editing an issue, because the next publish replaces an edit made in the tracker. Reference: [`tracker`](plugin/README.md#tracker), [`ship`](plugin/README.md#ship).

### GitHub Projects as your roadmap

Your team orders upcoming features on a GitHub Projects board, and each agreed PRD should show up there as one item.

```
/andthen:clarify "shared inboxes for support teams"       # publishes the agreed PRD to its feature issue, labelled prd
/andthen:plan https://github.com/org/repo/issues/63       # when the team picks that feature
```

**You get** one roadmap item per feature, with the PRD in its issue. Story specs stay on the feature branch, and story issues exist only if you [publish the breakdown](#working-in-a-team). Set it up once:

1. Set `Record: tracker` in the `Issue Tracker` document.
2. In your Project Document Index, point `Roadmap` at the view, for example `- **Roadmap** – the Ready column of the Product board, highest priority first.`
3. In the project's **… → Workflows → Auto-add to project → Edit**, select your repository, enter `is:issue label:prd` (or the label your Label Role Mapping uses for `prd`), and choose **Save and turn on workflow**. Add existing matches once by hand, because auto-add runs only when an issue is created or updated.

For a goal that spans several features, link each feature issue to an epic as a sub-issue. Reference: [`tracker`](plugin/README.md#tracker).

### Resuming interrupted work

Context is running out, the session is ending mid-story, or you are picking up someone else's branch.

```
/andthen:handoff "finish S02 – accept path is green, revoke check still red"   # before you stop
```

In the fresh session, paste the line the handoff printed:

```
Resume from .agent_temp/handoff/handoff-20260831-142210.md
```

**You get** a file the next session reads cold: open questions, what was tried, the next action and, for plan work, your order, where you asked it to stop and the approvals given. "Continue" allows what that order allowed.

- **No handoff.** Ask `now-what` to resume the feature on its plan branch, and tell it what only the old chat held: the approvals, where you asked it to stop and, after a `--worktree` run, which story worktree was interrupted (`git worktree list` shows them).
- **Only a colleague's branch.** The commits travel; their uncommitted edits, worktrees and handoff do not. Find the plan with `git log -5 --format='%h %(trailers:key=Plan)' --grep='^Plan:'`, ask the sender what your checkout lacks, and give `now-what` that in your own checkout. Don't continue an interrupted story from a clean checkout, because its uncommitted work is still in the sender's copy.

Reference: [`handoff`](plugin/README.md#handoff), [`now-what`](plugin/README.md#now-what).

### Run a retrospective

Agents keep asking about a rule you thought was documented.
Start with the files, or ask about the agents' work to include matching local transcripts.

```
/andthen:retro "Where could a new agent find conflicting advice about running our tests? Which Learnings can we retire?"
/andthen:retro "Before we ship workspace invitations, compare the plan, FIS files and reviews with the agreed requirements."
/andthen:retro --auto "Analyze agent work on this project over the last seven days. Did moving the test commands into one place reduce rework?"
```

**You get** evidence and suggested changes in the conversation, including what to check on the next comparable task.
The [`retro` skill (Preview)](plugin/README.md#retro) leaves the project untouched.

### A recipe you run every week

You paste the same recipe with the same paths and flags several times a week. Wrap it in a project skill of your own, in the session that just ran it:

```
Read the "Unattended execution" recipe in COOKBOOK.md and write it as a project skill at
.claude/skills/plan-bundle/SKILL.md: a description, an argument-hint of "<plan dir>", and a body
that runs the recipe's invocations in order with the plan directory as $ARGUMENTS. Name the
andthen:plan and andthen:exec-plan skills in prose, not host slash syntax, so the same file works
on every host. Then symlink it at .agents/skills/plan-bundle for Codex.
```

**You get** `/plan-bundle docs/specs/workspace-invitations/` on Claude Code and Copilot, and the same skill in Codex's `/skills` picker, from one committed file. Wrap only what never changes (a plan directory, `--auto`, a review mode) and keep the request itself as the argument.

### A bounded backlog pass

Untriaged tracker items are piling up.

```
/andthen:tracker triage "the ten oldest"
/andthen:tracker triage 212 215                          # specific items
```

**You get**, per item, a category, one recommended state (`needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`, or close as already implemented) and a one-line reason. Nothing is labelled or commented until you approve. An item ready for an agent gets a brief and the next command for its size. Reference: [`tracker`](plugin/README.md#tracker).


## The worked example: workspace invitations

One feature from a one-line request to a pull request: three stories, one branch, six steps. Each prompt runs in a fresh session and prints the next.

**1. The request.**

```
/andthen:clarify "we need a way to invite people to a workspace by email"
```

You can say the same thing in chat. Two rounds of questions, then `docs/specs/workspace-invitations/prd.md`. One question stays open for the product owner: should an invitation expire after seven days?

**2. The owner's answer.**

```
/andthen:clarify "docs/specs/workspace-invitations/prd.md – Mira Lind approved seven days from creation for all invitations on 2 November 2026."
```

The PRD now records the rule and who approved it.

**3. The plan.**

```
/andthen:plan docs/specs/workspace-invitations/
```

Three stories in `plan.json`, each with its own spec: send and accept end to end, real acceptance, then revoke. The reply gives each story's approach in a sentence or two. Check them before you start. A spec ties each outcome to the scenario that proves it and the task that delivers it:

```markdown
**Intent**: an owner must be able to bring a teammate in without an admin, so an invitation emails the invitee a single-use link, and accepting it makes them a Member.

- `[OC01]` An owner's invite request produces one pending Invitation and one email.

- **S01 [OC01] An owner's invite creates one pending invitation and sends one email**
  - **Given** an owner of workspace W and no invitation for a@example.com
  - **When** POST /workspaces/W/invitations with that address returns 201
  - **Then** one Invitation exists with expires_at 7 days out and the mailer sent exactly one message

- **TI01** POST /workspaces/{id}/invitations creates the Invitation and enqueues the email
  - **Verify**: `cmd: pytest -q tests/invitations/test_send.py::test_owner_invite_creates_one_invitation`
  - **SATISFIES**: S01
```

**4. The first story.**

```
/andthen:exec-plan docs/specs/workspace-invitations/s01-send-and-accept-an-invitation.md
```

Tests first, as the project's Testing Strategy asks, then the code, the full checks, a fresh reviewer and one commit. The report opens with the result:

> Owners can send invitations and the temporary acceptance path adds members.
> All four tests passed on local commit 4f2c9a1. Mail delivery errors can still go unnoticed.
> You can start S02 and decide whether to track the mailer issue separately.

The reviewer fixed one HIGH finding, a token compared with `==`, and left the mailer issue as a Note.

**5. The other two stories.** The same step, with the command each report prints. S02 made the accept route a `POST` where the PRD said `GET`, because a `GET` would leak the token into access logs. It recorded the deviation, recommended the PRD edit, and wrote a constraint it found for S03 into S03's spec. Between stories, ask:

```
progress on the invitations plan?
```

**6. Review and ship.**

```
/andthen:review --fix docs/specs/workspace-invitations/plan.json
/andthen:ship docs/specs/workspace-invitations/plan.json
```

One review of the whole plan, then the pull request into `main` once you approve it. The PR keeps each outcome with the test that proves it, the lessons go to `Learnings`, and the spec files are deleted on your yes.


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
