# Several-Story Breakdown

Turn a written source into `plan.json` per `plan-schema.md` and one reviewed, preflighted FIS per story. Never author a FIS yourself: Step 4 gives each story its own subagent. Integrating a Preflight answer or an `ASSUMPTION:` line is not authoring.

## Workflow

### 1. Read the source

`OUTPUT_DIR` is the directory the skill's Output names for the source. Route each asset the stories build on – beside the source, or at the `Decisions`, `Design System`, `Mockups` and `Wireframes` entries – to the `assetRefs` of the stories that need it, so no story's spec re-reads every ADR. Module and context boundaries are in the `Models` Index entry's `architecture-model.json` and the `Domain Map` document, where present. An Index entry still named `Context Map` is read as the `Domain Map`.

Ask every gap the cut or a story's intent turns on, at requirements altitude – the outcome or user-visible end state, an actor, a threshold, an unhappy path – in one round per `preflight.md`'s sitting before any story is authored, since story subagents cannot ask. An answer is a requirement the stories are cut from: it goes into `prd.md` through the `andthen:clarify` skill's amendment for a `prd.md` source, else into `sharedDecisions` or the story's brief, since those are all a story subagent reads.

### 2. Cut the stories

Cut the fewest stories that cover the source, none overlapping, each a vertical slice demoable through every layer.
A story with no user-facing behavior (infrastructure, a migration) is cut by module and proven by tests.

- **Single-session rule**: a story fits one fresh-context exec run with headroom, the measure in the skill's step 3. An oversized story splits into thinner vertical slices, never into layers.
- **Walking skeleton**: where the source's main flow crosses several stories or code the plan does not change, the first story is that flow's walking skeleton.
  It reaches the flow's final outcome through the thinnest version of each step, and its `scope` says so, naming the flow and each stub.
  Each story thickening it consumes that path, so it carries the skeleton in `dependsOn`.
- **Module fan-out**: where module boundaries are strong, a feature crossing modules splits along the seam into per-module stories, each vertical within its module, the interface pinned in `sharedDecisions`.
- Merge stories that touch substantially the same files, that chain with no independent demo ("define endpoint", "wire handler", "surface in UI"), or that would need a `dependsOn` edge only because they change the same screen, route or stored record.
  A merge stops at about 10 acceptance criteria per story, counting each EARS rule under a requirement the story owns, its `If` rules included, or each bullet of a requirement that has none.
  A requirement split across stories counts each bullet once, in the story that owns it.
  Nothing merges into the walking skeleton.
- `dependsOn` holds every order the run must keep, because the executor reads no other field: a predecessor whose artifact, contract or decision the story consumes, or one that changes the same or adjacent lines.
  `andthen:exec-plan --worktree` runs two stories with no edge between them side by side, and fails the second merge where their lines overlap.
- A story entry is a brief its authoring subagent reads once before the FIS supersedes it. Keep out what the FIS will state (scenarios, criteria, approach, file paths) and the source's rationale. Cite the source through `sourceRefs`; a story no source covers carries `provenance` saying why.

**Gate**: each seam is named once in domain terms in the owning story's `scope`.

### 3. Write `plan.json`

Write `OUTPUT_DIR/plan.json` per `plan-schema.md`, with its two optional arrays:

- `sharedDecisions`: one entry per contract two stories must agree on, such as an interface or a name.
  An invented entry binds every story downstream.
  An entry for an identity or stored record existing code writes names the writing `file#symbol`, each entry point reaching it, the key it is stored and read under, and what shares one instance.
  How stories execute – which checkout, one at a time or in parallel worktrees, which ports their servers bind – is never one, because the `andthen:exec-plan` run decides it.
- `bindingConstraints`: a pointer to each at-risk "must" or "must not" span in the source, never its text.

**Gate**: each identity or stored record crossing stories has its `sharedDecisions` entry.

### 4. Author the FIS

- Spawn each author as a fresh implementer subagent invoking the `andthen:plan` skill with `--auto --batch story {story_id} of {OUTPUT_DIR}/plan.json`.
- When this pass includes the walking skeleton, author it first and write its row, as below, before dispatching the others, which read its FIS.
- Dispatch every other author in one parallel batch.

**Size signal**: an `OVERSIZE:` story is too broad. Re-cut it at Step 2, or trade the requirement its Architecture Decision names at Step 6, and author the resulting stories in its place.

Take a required subagent result from the dispatch's own return, else the host's blocking wait call, else the subagent's completion notice, never by polling a file, a process, or the clock.
As a subagent yourself, never end your turn to await a notice, because your ended turn hands back your run.
A reported path is model output. With every return in hand, check each against the story's canonical target (`plan-schema.md` § FIS identity) and the FIS's `**Plan**:` / `**Story-ID**:` header, and write the batch's rows in one pass, `status` staying `pending`: `fis` the basename, or literal `null` for invalid or missing output.

**Gate**: every story has a FIS, and every `OVERSIZE:` story is re-cut or a Step 6 trade item. A story left without one stops the run before Step 5 on a partial-bundle summary naming each story ID and its evidence.

### 5. Review the bundle

Spawn one fresh reviewer subagent as in the skill's step 7. Its prompt names `self-review.md` § FIS and § Bundle, `fis-authoring-guidelines.md` and `fis-contract.md` by absolute path, `plan.json`, every FIS path, and the source as Intent Context.

- Return an unowned chain leg the source requires to Steps 2 and 3 to assign it to a story or cut one.
- Author the new or changed briefs through Step 4, then have one fresh reviewer check those FIS and their seams.
- Send remaining Notes, `Scope trades:`, and cross-story contract changes to Step 6 with their story IDs.

**Gate**: the per-FIS rosters cover the latest version of every `stories[].fis`.

### 6. Preflight

Before it, take one second opinion, once per run.

- Spawn one fresh read-only oracle subagent with `plan.json`, every FIS, the source, the `Product` document, Step 5's return, and the items so far: Step 1's unasked gaps, the open items from each story's latest `--batch` report, and Step 5's residue.
  Its prompt names `self-review.md` § The contract by absolute path for the shape of a Note.
- It returns the answer it would give each item, with its evidence.
- It returns as a Note each answer that differs from, splits, or widens its item, and each guess an executor would still make that changes what gets built and that no item or Note names.
- Use an accepted replacement Note in place of the item it revises.
- Close an item on a line it cites only after reading that line, and where you keep your answer over its, offer its as an alternative.

Record each remaining item or Note with `blocks: no` as an `ASSUMPTION:` where it bites, replacing its earlier line if present.
Include these assumptions under `Assumed:` in the closing reply.
Run `preflight.md` once over every item and Note not recorded as an assumption, even when nothing is open.

Integrate each answer yourself where it is owned, a sign-off's or manual check's only when it produces a state a story needs before it runs:

- Requirement-level → `prd.md` through the `andthen:clarify` skill's amendment for a `prd.md` source, else `sharedDecisions`; and each FIS it changes.
- Cross-story contract → `sharedDecisions`.
- Story-local → its FIS.
- A state stories need before they run → the task producing it, named in the `sharedDecisions` entry stating the state, with a `dependsOn` edge from each other story needing it, or a new story through Step 5's unowned-leg route, its review's Notes recorded as assumptions, or the named person's step in `sharedDecisions`.

**Gate**: every item decided or assumed; every story has a FIS.

## Follow-up

Close as the skill's Follow-up says, with the `plan.json` path before the `Next (fresh session):` line, whose `Otherwise` case is the `andthen:exec-plan` skill on the first dependency-ready story's FIS, relative to the project root, so a person reads every result, and any stop Preflight settled for their look, before the next story runs.
