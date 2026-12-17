# AndThen Plugin Architecture

How the AndThen plugin is structured: the skill loading model, how shared content is propagated at install time, which documents the skills own, what each main skill is responsible for, and where the pipeline crosses a conversation boundary. Read this when working on changes that touch skill structure, a skill's responsibility, shared references, the install pipeline, or how skills consume project context.

For everyday rules and routing, see `CLAUDE.md` instead.


---


## One Plugin, One Marketplace

**`andthen`** (`plugin/`, 21 skills) is the pipeline end to end – `init`, `now-what`, `clarify`, `decide`, `plan`, `exec-plan`, `implement-fix`, `review`, `ship`, `triage`, `testing`, `handoff`, `architecture`, `describe`, `domain`, `ui-ux-design`, `visual-validation` – plus `tracker` for the issue tracker (`publish`, `triage`, `setup`) and the solo tools `spike`, `simplify-code`, `visualize`. Both marketplace files carry the one entry.

**Document ownership.** The plugin owns all three domain documents – scaffold, write, and read.

| Document | Scaffold | Write | Read |
|---|---|---|---|
| Ubiquitous Language | `init` – when chosen in its documents question, or `init seed` dispatched by `domain --mode glossary` on the first write | `domain --mode glossary`; `clarify` adds rows as terms settle, once it exists | `clarify`, `plan`, `review`'s code lens, `handoff`, `domain`, `visualize` |
| Domain Map | `init seed`, dispatched by `domain` on the first write | `domain --mode subdomains` and `contexts` | `clarify`, `decide`, `plan`, `describe`, `architecture`, `domain`, `now-what`, `visualize` |
| Models (committed, `docs/models/`) | none – the first writer adds the entry | `describe --model` (architecture model), `domain --mode event-storming` (board) | `plan`, `domain`, `visualize` |

The Document Index entry, not the path, is the contract. The map is named `Domain Map` for what it answers, the business's parts and who owns them, and not after contexts, since "context" is the most overloaded word in the agent world.

**Working artifacts are branch-scoped; the requirements source – `prd.md`, or the tracker item a plan with `prd: null` came from – is the surviving product record.** `plan.json` and FIS files stay on the branch and are deleted before the merge unless the user keeps them, in which case a ready plan carries a `shipped: {at, pr}` marker and `now-what` reads it as a record. Under `Record: tracker` in the `Issue Tracker` document, `prd.md` goes with a deleted bundle: the PRD's issue carries the record, joined by one issue per story once the user runs `tracker publish` on the plan, each written from the bundle with no file or commit reference, and `ship`'s closing links close at the pull request into the default branch (ADR-028); for another base `ship` names the issues left open.
The `ship` skill lands or recommends each FIS's Implementation Observations before deleting the bundle, then commits, pushes, and opens the PR.
It is the one point where a branch's work goes public: in either `Record:` mode it refreshes a published plan's issues at every pull request, and under `Record: tracker` it publishes the PRD into its issue; it never publishes a plan's stories for the first time. `plan`, `exec-plan`, `review`, and `implement-fix` never write the tracker; `clarify` under `Record: tracker`, `tracker triage`, and a `tracker publish` run by hand are the other writers.
Attended publication asks once, including whether to delete the bundle; `--auto` authorizes publication and takes the cleanup recommendations.
The per-story commit `exec-plan` makes, staged by path, is a subject plus the `Story-ID:` and `Plan:` trailers its plan run finds it by. The why outlives the bundle in the requirements source and in the PR body `ship` writes from each FIS's Intent and Expected Outcomes, so it holds however the branch merges, squash included, and nothing links to a branch commit. The plan-level review, `implement-fix` on its report, and `now-what` hand off to it on a `Next (fresh session):` line once the plan is ready under `plan-schema.md` § Shipping. Skills never cite this document, because `ship` states the close-out.


---


## Skill Responsibilities

Each skill below owns one kind of decision, and the artifacts it writes, if any.
A change that moves a decision or an artifact between skills is a design change.
Such a change updates the row here, and is never made as a wording fix inside one skill.
The table records only boundaries the shipped text already states, so a skill's `SKILL.md` stays the authority on its behaviour.
`plugin/README.md` states what each skill promises its user, and § Conversation Boundaries states where one skill hands over to the next.

Work that gets a spec runs `[clarify] → [decide] → [ui-ux-design] → plan → exec-plan → review → ship`, the bracketed steps optional.
`implement-fix` and `triage` change code without a spec, and `now-what` chooses where a request starts.

| Skill | Decides and writes | Leaves to |
|---|---|---|
| `now-what` | Which action a request means, and which work in progress it continues | Project edits and external writes, to the skill it starts on the user's order or yes |
| `init` | The root instruction file, the Project Document Index, and a missing document's first write (`seed`) | Existing content, which it preserves; `Product`'s content, to `clarify` and, for Proportionality, the first proposal skill |
| `clarify` | What is required and why: the PRD, `intent.md`, `Roadmap` lines, the `Product` document at product scope, its Non-Goals at feature scope | Every technical choice, which the interview leaves open for `decide` and `plan` |
| `decide` | A technical choice brought to it that binds beyond one story or is costly to reverse: ADRs and `Decisions` lines | A requirement, to `clarify`; a choice local to one story, to `plan`; all code |
| `plan` | One story or several, each story's how and proof, and a needed decision nothing settles: `plan.json`'s planning fields, FIS prose until execution starts | All code; a requirement-level answer, to `clarify`; execution, to `exec-plan`; an ADR for its decision, offered to `decide` |
| `exec-plan` | How the stories run, and that a story is done on executed proof: the code, the story's commit, its `plan.json` row | A missing plan or row, to `plan`; a scope change, to `clarify`'s amendment; a pivot's ADR, to `decide` |
| `review` | Findings, each routed `Fix` or `Note`, and the verdict: the review report | The target, read-only without `--fix`; a full review's repairs, to `implement-fix` |
| `implement-fix` | The smallest verified change for a request or for authorized `Fix` findings: the report's annotation, `Tech Debt` and `Learnings` entries | `plan.json`; work beyond a small change, to `plan`; work an active plan covers, to `now-what` |
| `triage` | A failure's root cause and its fix under a failing test: `Learnings` and `Tech Debt` entries | Labelling tracker items, to `tracker`; a feature-sized discovery, offered to `clarify` |
| `ship` | What the branch leaves behind and publishes: `Learnings` bullets, bundle cleanup, the commit, the PR | Each external publish, to the user's approval; decisions and upstream documents, as recommendations |
| `tracker` | The tracker's content, written only through its verbs (`clarify` and `ship` invoke `publish`), the `Issue Tracker` document, and a ratified `wontfix` as a `Product` Non-Goal | `plan.json`; an edit worth keeping, to its source: `prd.md` through `clarify`, or the FIS |


---


## Project Context Discovery

Skills read the **user's project** `CLAUDE.md` (not this repo's) for two key integration points:

- **Project Document Index** – a list mapping each document the project has to its file path (specs, plans, ADRs, etc.). Skills use this to determine where to read/write output. It lists only documents and folders that exist: `init` adds a line for each it finds or seeds, and the first writer of any other appends its line from `plugin/references/project-document-templates.md` § Index entries, one bullet per entry holding the name, the location, what the document holds where the name does not say it, and when to read and update it. `plugin/skills/init/templates/CLAUDE.template.md` carries the preamble and the `Agent Temp` entry.
- **Project-Specific Guidelines and Rules** – project conventions and workflow notes. The `andthen:init` skill offers critical rules directly in the root instruction file; dual-host projects share `AGENTS.md` through a thin `CLAUDE.md` import. The shipped guideline is a starter, not a runtime dependency: the project owns its adopted policy, customizations and opt-out survive reruns, and existing referenced policies remain valid. `init` edits the rule section between its own heading and the next heading outside the guideline, at project scope by default; personal rules and the separate `concise-critical` conversation style are configured only on request.

**Runtime state lives in one place.** Schema v2 `plan.json` is the machine truth for every story, standalone features included – the `andthen:plan` skill writes a one-story plan beside a standalone FIS, so there is one state shape, one reader, and no second schema. **One writer per copy**: the session executing a story writes that story's row with its file tools and commits it with its work – under `--worktree` in its own worktree copy, which the merge brings back – and under `--worktree` the plan run commits each batch's `in-progress` rows before the batch branches, so no copy has two writers at once, the race that dropped a status write. Continuity across sessions remains the `andthen:handoff` skill's on-demand document. [ADR-003](adrs/ADR-003-runtime-state.md) records the rationale.

**External artifact compatibility is fixture-bound.** `scripts/fixtures/renders/` publishes one minimal, real-shaped artifact per type, and a downstream consumer pins that directory by AndThen tag. That consumer owns its real adapter and compatibility run; a breaking candidate waits for that repository to pass the pinned corpus. AndThen carries neither adapter copies nor cross-repository CI.


---


## Skill Anatomy

Skills live in `plugin/skills/<name>/`, the plugin dir under its Claude Code and Codex manifests (Copilot reads the Claude Code ones). Each skill contains:

- `SKILL.md` – the skill prompt (with frontmatter: `description`, `argument-hint`, and optional `context`, `agent`). Frontmatter and description craft is in `docs/SKILL-AUTHORING-GUIDELINES.md` § Skills.
- `agents/openai.yaml` – OpenAI/Codex agent metadata for cross-agent portability.
- Optional subdirectories for templates, checklists, or references.


---


## Self-Contained Skills

Skills are fully self-contained: each skill owns its `references/`, `templates/`, and `scripts/` locally, and no skill file reaches into another skill's directory – `../<other-skill>/...` fails validation like every `..` path but the canonical one. A skill that needs another skill's rubric spawns a subagent that invokes that skill, so the skill body loaded there is the one copy and no install tier has a cross-skill path to resolve.

**Shipped text cites nothing outside `plugin/`.** Only `plugin/` ships, so a rule a skill needs is stated in the skill or a shared canonical, never cited from this repository's `docs/`, its ADRs, or `AGENTS.md`. A path naming a file in the user's project, such as a Project Document Index default (`docs/PRODUCT.md`), their `AGENTS.md`, or their ADRs, is not such a citation. `scripts/validate-plugin.py` rejects only `..` paths, so a prose citation passes validation and only review catches it.

**References are one level deep**: no file in a skill but `SKILL.md` links or paths to another file – the skill body naming a load site names its whole read-set, since a chained reference is invisible to a reader who previews the intermediate file – and `scripts/validate-plugin.py` fails on any such link or path, naming file and line (a bare filename in prose stays a legal mention). The load and mention rule itself is in `docs/SKILL-AUTHORING-GUIDELINES.md` § Scripts and references.

Reusable canonical content lives at `plugin/references/` and is consumed via `../../references/<asset>` – see **Shared Plugin Assets** below. Canonicals are shared by multiple skills; a single-consumer template lives in its owning skill's own `references/` instead (`fis-template.md` under `plan`, `prd-template.md` under `clarify`), so a dedup pass has nothing to promote back. A loose install (`scripts/andthen_loose.py`) inlines each canonical into every consuming skill at install time, so installed bundles stay self-contained.

**Forking shared content** – when a consumer genuinely needs a divergent version, fork explicitly: copy the canonical into the skill's local `references/` under a distinct name (e.g. `triage-plan-schema.md` as a triage-only fork of `plan-schema.md`) and point that skill's references at the local copy. Don't preemptively duplicate – fork on demand, not by default.


---


## Shared Plugin Assets

The canonical assets live at `plugin/references/` – a single canonical location for install-inlined reference content. **Consumed by** lists the skills each asset installs into: the direct references `scripts/andthen_loose.py` finds in that skill's own files. A canonical naming another canonical by bare filename is prose, not a load – references are one level deep (see above), so that mention never pulls the named asset into a consumer that doesn't reference it itself.

**One canonical.** `../../references/` climbs from a skill root into `plugin/references/`, which stays the one place an asset is edited. No build step, no symlinks (Windows checkout), no copies to keep in sync. A skill-local reference is not covered by any of this – nothing syncs two skills' own copies – so a second consumer is a reason to promote the file to a canonical, not to fork it.

| Asset | Consumed by |
|---|---|
| `design-tree.md` | decide, clarify |
| `fis-contract.md` | plan, exec-plan, review |
| `fis-mutability.md` | exec-plan, review, implement-fix |
| `intent-and-rules-context.md` | review |
| `lens-adversarial.md` | review |
| `plan-schema.md` | clarify, decide, plan, exec-plan, review, implement-fix, ship, now-what |
| `plan.schema.json` | plan |
| `project-document-templates.md` | describe, init |
| `review-calibration.md` | review, architecture, domain, decide, implement-fix |
| `self-review.md` | clarify, plan |
| `unattended-runs.md` | clarify, plan, exec-plan, review, implement-fix, ship, triage, architecture, domain, decide, ui-ux-design, simplify-code, tracker, testing |
| `verification-evidence.md` | plan, exec-plan, implement-fix, review, testing, triage, simplify-code, ship, visual-validation |

A single-consumer canonical lives in that skill's own `references/` instead (`docs/SKILL-AUTHORING-GUIDELINES.md` § Repository constraints). A schema lives beside its prose reference, so `plan.schema.json` stays here with `plan-schema.md`, which has several consumers, and the model schemas live in `describe` and `domain` beside theirs.


---


## Reference Syntax in Skill Prompts

Every path in shipped skill content resolves from the skill's own directory, which every host announces to the model – Claude Code and Copilot as the skill's base directory, Codex as the `SKILL.md` path it loaded. Neither substitutes a variable in skill text – Claude Code's two path variables are retired and Codex never had them, so a token left in place cost the model a plugin-cache search before every read – and `scripts/validate-plugin.py` rejects both names anywhere under a plugin dir, naming the shape to use instead.

Three forms, and nothing else leaves the skill root:

- `references/<name>.md` – the skill's own reference.
- `../../references/<asset>.md` – a **shared canonical**. It climbs from the skill root to `plugin/references/`. In a markdown link the bare filename is the link text and the path the URL – `` [`<asset>.md`](../../references/<asset>.md) `` – so the rendered text stays stable across install tiers; the URL is what `scripts/andthen_loose.py` rewrites. Any other `..` path in a `SKILL.md` fails validation, named with its file and line; no file but `SKILL.md` paths to anything, code fences included (see **Self-Contained Skills**).
- `<skill-dir>/scripts/<name>` – **required for bash invocations of bundled scripts**, where the shell's cwd is the project, not the skill. `<skill-dir>` is a literal placeholder the model fills with the announced directory. Markdown links and prose references to bundled files may stay bare-relative – they are read, not executed.

A path is a load, a bare backticked filename a mention; the authoring guidelines state the rule, `scripts/validate-plugin.py` enforces it – a skill's canonical closure is exactly the `../../references/` paths in its own files, and a bare canonical name in a `SKILL.md` that never loads that canonical fails validation.


---


## Typed Artifacts

The architecture model has a typed data contract (schema canonical: `plugin/skills/describe/references/architecture-model.md`): `architecture-model.json`, produced by the `andthen:describe` skill with `--model` – deterministic extraction (dependency tooling, import scans, doc/manifest declarations, git change-coupling) owns nodes and edges, agent judgment is confined to clustering, naming, summaries, and tours, and every claim carries an `evidence` tag. Its schema ships beside its reference as the shape contract; no shipped verb validates a model, so a producer checks its own candidate before writing. The model is a **committed projection** under the `Models` Index location (default `docs/models/`), carrying the source revision in `meta.revision` – the code is the source of truth, and a `Domain Map` with a Bounded Contexts section, when present, owns bounded-context identity. The glossary has no typed model, because it would only repeat the Ubiquitous Language document (ADR-027, amended 2026-10-16). The one board model, `event-storm`, which the `andthen:domain` skill emits (schema canonical `plugin/skills/domain/references/board-models.md`), sits under the same location and carries `meta.revision` too, but is no projection: the committed board is its session's record, never regenerated or hand-edited, and a later run on the same scope resumes it.


---


## Conversation Boundaries

Every hand-off in the pipeline is either the same conversation or fresh context, and each fresh boundary exists for one of two reasons: **context rot** (a long-running context degrades, so heavy or independent work gets a clean one) or **reviewer independence** (an agent cannot review what it just wrote).
A skill can dispatch a named role or a generic subagent, or hand the next skill back to the user to start in a fresh session.
No skill declares `context: fork`.

Per transition – the boundary it crosses, then its reason:

- **`now-what` → the routed skill** – in place for ordinary routing, preserving fresh starts for delegated builds and independent reviews.
- **`clarify` → `decide` → `ui-ux-design` → `plan` → `exec-plan` → `review`** – fresh context limits accumulated conversation.
  Skip empty steps.
  `clarify` or `decide` recording a decision the FIS already states can return to execution.
  A skill invoked by another returns to its caller.
  For delegated work the host starts the authorized step when supported.
  Otherwise one paste-ready `Next (fresh session):` line carries the target, working copy, order, approvals and remaining work.
  The critical-rules starter offers to launch a recommended line where supported.
  `clarify` may add `Or:` alternatives.
- **`review --fix` → blocker resolution or follow-up review** – fresh session when there is a command to run.
  Open CRITICAL or HIGH blockers take priority, and the report carries any independent review still due.
- **`clarify` / `plan` → self-review** – fresh-context subagent loading the `self-review.md` rubric (§ PRD or § FIS, the latter beside `fis-authoring-guidelines.md` and `fis-contract.md`) by absolute path; the author-loaded guidelines carry no reviewer text, so the author never reads the rubric it is judged by. Reviewer independence: the author does not review its own document.
- **`decide` → the second opinion on its one-way doors** – one fresh read-only oracle subagent before the playback, once per run (ADR-031). Reviewer independence: an uncontested one-way door has no other reader before it is recorded.
- **`plan`'s breakdown → the second opinion before Preflight** – one fresh read-only oracle subagent over the reviewed bundle, the bundle review's return and the open items, once per run, on the several-story path only (ADR-031). It returns an answer per item and, as Notes, what an executor would still have to guess; the session weighs both into Preflight.
- **`plan` on several stories → per-story FIS authoring (`plan --auto --batch story <id>`)** – one subagent per story; the orchestrator leaves the body's one-story steps at the branch and never authors FIS content. Context rot: protects the orchestrator's context window.
- **`plan` on several stories → cross-cutting review** – fresh-context subagent on the same rubric (§ FIS and § Bundle), reading the PRD fresh and returning a per-FIS roster. Reviewer independence: the bundle's single fresh-context gate.
- **`exec-plan` on a plan → one story** – one fresh subagent per ready story invoking the `andthen:exec-plan` skill on its FIS with `--auto --no-full-tier`; it owns that story whole, down to the code commit; under `--worktree` a batch of the wave runs at once, one worktree each, merged back by the run session with `git merge --no-ff` – a conflict of lines both sides appended to the changelog or `Learnings` keeps both, and any other fails that story, worktree and branch kept, rather than being resolved blind. Context rot: the Single-session rule sizes a story to one fresh-context run, and each story's implementation, proof, and review output stays in its own ([ADR-014](adrs/ADR-014-story-runs-where-invoked.md)).
- **`exec-plan` → the story's code and proofs** – same conversation: it implements the FIS and runs its tier and every `Proof` and `Verify` where it was invoked. No boundary needed: a direct run starts in a fresh session, which the critical-rules starter offers when the user invokes it directly in one that already did other work, and under a plan run the story's subagent is that context.
- **`exec-plan` → documentation lookup, codebase reconnaissance** – read-only subagents returning distilled briefs. Context rot.
- **`exec-plan` → the per-story review** – one fresh reviewer subagent invoking the `andthen:review` skill with `--quick`, over the story's changed paths against its FIS, on every run. Reviewer independence: `exec-plan` wrote the code, so the independent pass is not its own; one quick pass is the depth a story earns, and the rest stays at the plan-level review ([ADR-014](adrs/ADR-014-story-runs-where-invoked.md)).
- **`exec-plan` → `visual-validation`** – subagent. Reviewer independence.
- **`exec-plan` → `simplify-code`** – one fresh subagent with `--auto` per story, over the lines the story changed, after its last task's `Verify` and before its Direct Checks, proofs, and review, so the story's reviewer covers its edits. Reviewer independence: the author is the worst judge of its own bloat.
- **`exec-plan` on a plan → plan-level review** – fresh independent session on the verified revision.
  The usual offer includes `--fix` for one round through `implement-fix`.
  Delegated review stops at findings unless repairs were requested.
- **`exec-plan` on a plan → final repair after a red full tier, or a red fast tier on a merged `--worktree` batch** – one fresh subagent invoking the `andthen:triage` skill with `--auto`, on the failing checks and the affected FIS paths; the run session re-runs what the repair invalidated. Context rot: the repair reads the failing checks, not the run's history.
- **`review` → a chain's lens pass, fan-out partitions and boundary pass** – fresh reviewer subagents, partitions dispatched as one flat batch. Context rot: a chain's rubrics, or a large diff's partitions, against a session that still owes filtering, verdict, and report. A single lens below the fan-out trigger runs in the invoking session, which the caller already made the independent reader; the Critic is a posture every lens applies, never its own pass.
- **any session → `handoff` → the next session** – the document is written for a fresh session. Context rot: the session is ending or low on context.


---


## Install-Time Propagation

`scripts/andthen_loose.py` (run as `andthen.py install --loose`) per-target behavior:

Before loose-skill copies begin, the installer derives each skill's direct canonical references – the `../../references/` paths in its own files, no transitive following. That required set must exactly match the skill's `_skill_assets_*` declaration. After rewriting a staged bundle, each required canonical asset and canonical markdown link is checked inside that bundle before it replaces the destination, so both declaration drift and copy/rewrite omissions fail before success is reported.

| Target | `../../references/<asset>` |
|---|---|
| Plugin install (any host) | No rewrite – the canonical travels with the plugin |
| `--loose`, default or `--skills-dir` (`~/.agents/skills/`) | Inline canonical into skill's `references/`; rewrite path to local-relative form |

The model fills `<skill-dir>` on every tier. Skills are the only propagated unit, exported as `andthen-<name>`: the installer rewrites `andthen:` to `andthen-` in markdown and `agents/openai.yaml`, so an identifier matched on read spells no `andthen:` (the tracker's `andthen-projection` line) or lives outside them (schema `$id`s). No plugin agent auto-loads; `init` carries opt-in role templates separately. A loose reinstall stages and replaces each owned surviving skill directory, removing stale files inside it. Removing or renaming a whole skill still does not delete its previously installed `andthen-*` directory.


---


## Distribution Channels

One source directory, four channels – `plugin/` is neither duplicated nor pre-built into the repo:

- **Claude Code plugin (primary)** – `.claude-plugin/marketplace.json` lists it (`andthen` → `./plugin`), shipped verbatim – no inlining, no path rewrites. The `concise-critical` output style lives under `plugin/skills/init/templates/output-styles/` (so it travels with the `init` skill on every channel) and is registered through the manifest's `outputStyles` field – opt-in via `outputStyle`, never `force-for-plugin` (that would silently override the user's own style). Codex ignores the field; where the plugin is not installed `init` copies the file to `~/.claude/output-styles/` when wiring.
- **ChatGPT/Codex plugin (primary)** – the same directory, described by its `.codex-plugin/plugin.json` and served by the repo-level `.agents/plugins/marketplace.json` (`codex plugin marketplace add IT-HUSET/andthen`). Codex copies a plugin directory whole into its versioned cache, so `plugin/references/` travels with the skills – no inlining, no build step, no rewrites. Skills register as `andthen:<name>`, byte-identical to Claude Code, which is why shipped prose uses that form. The `init` skill carries optional role templates as files.
  Once installed, Codex can select each role by name.
- **GitHub Copilot plugin (primary)** – the same directory through the Claude Code manifests, which Copilot reads natively (`copilot plugin marketplace add`, `install andthen@andthen`); no third manifest. Copilot ignores `outputStyles`, parses skill frontmatter as strict YAML, and lets a same-named project or personal skill shadow a plugin skill. Slash invocation is `/andthen:<name>`, while the model's skill tool takes the bare name, which a frontier model derives from `andthen:<name>` prose. The `copilot-load` CI job installs the plugin on a pinned CLI and fails on any skill that does not load; the evals do not cover Copilot.
- **Loose skills (secondary)** – `scripts/andthen.py install --loose` for the `~/.agents/skills` readers (Gemini CLI, Cursor, opencode, Amp, plugin-less Copilot or Codex). It exports `plugin/skills` as one skill set, inlining canonicals from `plugin/references/`. This is the only channel where bundles leave the plugin structure, so it performs the inlining and rewrites described above.

**Version contract**: four locations carry the same version – `CHANGELOG.md`, the `andthen` entry in `.claude-plugin/marketplace.json`, `plugin/.claude-plugin/plugin.json`, `plugin/.codex-plugin/plugin.json` – enforced by CI (`validate-plugin.yml`), because four hand-edited copies skew.
