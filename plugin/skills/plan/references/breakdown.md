# Several-Story Breakdown

Turn a written source into `plan.json` per `plan-schema.md` and one reviewed, preflighted FIS per story. Never author a FIS yourself: Step 4 gives each story its own subagent. Integrating a Preflight answer or an `ASSUMPTION:` line is not authoring.

## Workflow

### 1. Read the source

`OUTPUT_DIR` is the directory the skill's Output names for the source.

- Route each asset the stories build on – beside the source, or at the `Decisions`, `Design System`, `Mockups` and `Wireframes` entries – to the `assetRefs` of the stories that need it, so no story's spec re-reads every ADR.
- Module and context boundaries are in the `Models` Index entry's `architecture-model.json` and the `Domain Map` document, where present.

Ask every gap the cut or a story's intent turns on, at requirements altitude – the outcome or user-visible end state, an actor, a threshold, an unhappy path – in one round per `preflight.md`'s sitting before any story is authored, since story subagents cannot ask.
An answer is a requirement the stories are cut from: land it as Step 6 lands a requirement-level answer, or in the story's brief, since those are all a story subagent reads.

### 2. Cut the stories

Cut the fewest non-overlapping vertical slices, each independently demonstrable or, for infrastructure and migrations, testable.

- **Single-session rule** – each slice must fit a fresh session with room for verification, per step 3 of the skill.
- Record required sign-offs per `plan-schema.md` § Story prerequisites before dispatching authors.
- **Walking skeleton** – when the source's main flow spans several stories or code the plan leaves unchanged, deliver its thinnest end-to-end path as the first story.
  Name the flow and every stub in its `scope`.
  Each story thickening it names the skeleton in `dependsOn`.
- Merge work that shares an outcome and can start together, especially across a shared screen, route or record.
  Keep the walking skeleton separate.
  Pin interfaces crossing stories in `sharedDecisions`.
- `dependsOn` holds every order the run must keep, and nothing else: each predecessor whose artifact, contract or decision the story consumes, or that changes the same or adjacent lines.
  Independent stories can run concurrently in worktrees, where overlapping edits can fail the merge.
- Keep the brief to scope, seams, sources and sequencing.
  Link requirements through `sourceRefs`, or give `provenance` for unsourced work.
  Leave scenarios, criteria and approach to the FIS.

**Gate**: each seam has one owner in `scope`, and `sequencing` explains necessary boundaries and dependencies.

### 3. Write `plan.json`

On revision, merge the changes into the active plan, preserving started and unaffected rows and their FIS files.
Only added or revised pending stories go to Step 4.

Write `OUTPUT_DIR/plan.json` per `plan-schema.md`, checked against `plan.schema.json`, with its two optional arrays:

- `sharedDecisions`: each required sign-off from Step 2, and one entry per cross-story contract.
  An invented entry binds every story downstream.
  An entry for an identity or stored record existing code writes names the writing `file#symbol`, each entry point reaching it, the key it is stored and read under, and what shares one instance.
  How stories execute – which checkout, one at a time or in parallel worktrees, which ports their servers bind – is never one, because the `andthen:exec-plan` run decides it.
- `bindingConstraints`: a pointer to each at-risk "must" or "must not" span in the source, never its text.

**Gate**: each identity or stored record crossing stories has its `sharedDecisions` entry.

### 4. Author the FIS

- Spawn each author as a fresh implementer subagent invoking the `andthen:plan` skill with `--auto --batch story {story_id} of {OUTPUT_DIR}/plan.json`.
  Pass each author the Discovered Requirements and proof obligations the request carries for its story.
- When this pass includes the walking skeleton, author it first and write its row, as below, before dispatching the others, which read its FIS.
- Dispatch every other author in one parallel batch.

**Size signal**: an `OVERSIZE:` story is too broad. Re-cut it at Step 2, or trade the requirement its Architecture Decision names at Step 6, and author the resulting stories in its place.

A reported path is model output, so once every return is in hand, check each against the story's canonical target (`plan-schema.md` § FIS identity) and the FIS's `**Plan**:` / `**Story-ID**:` header.
Then write the batch's rows in one pass, `status` staying `pending` and `fis` the basename, or literal `null` for invalid or missing output.

**Gate**: every story has a FIS, and every `OVERSIZE:` story is re-cut or a Step 6 trade item. A story left without one stops the run before Step 5 on a partial-bundle summary naming each story ID and its evidence.

### 5. Review the bundle

Spawn one fresh reviewer subagent as in the skill's step 7.
Its prompt names `self-review.md` § FIS and § Bundle, `fis-authoring-guidelines.md` and `fis-contract.md` by absolute path, `plan.json`, every FIS path, and the source with the requested scope as Intent Context.

- Return an unowned chain leg required in scope to Steps 2 and 3 to assign it to a story or cut one.
- Author the new or changed briefs through Step 4, then have one fresh reviewer check those FIS and their seams.
- Send remaining Notes, `Scope trades:`, and cross-story contract changes to Step 6 with their story IDs.

**Gate**: the per-FIS rosters cover the latest version of every `stories[].fis`.

### 6. Preflight

Before it, take one second opinion, once per run.

- Spawn one fresh read-only oracle subagent with `plan.json`, every FIS, the source, the `Product` document, Step 5's return, and the items so far: Step 1's unasked gaps, the open items from each story's latest `--batch` report, Step 5's residue, and any cold read's Notes.
  Its prompt names `self-review.md` § The contract by absolute path for the shape of a Note.
- It returns the answer it would give each item, with its evidence.
- It returns as a Note each answer that differs from, splits, or widens its item, and each guess an executor would still make that changes what gets built and that no item or Note names.
- Use an accepted replacement Note in place of the item it revises.
- Close an item on a line it cites only after reading that line, and where you keep your answer over its, offer its as an alternative.

Record each remaining item or Note with `blocks: no` as an `ASSUMPTION:` where it bites, replacing its earlier line if present.
Include these assumptions under `Assumed:` in the closing reply.
Run `preflight.md` once over every item and Note not recorded as an assumption, even when nothing is open.

Integrate each answer yourself where it is owned.

- Requirement-level → `prd.md` through the `andthen:clarify` skill's amendment for a `prd.md` source, else `sharedDecisions`; and each FIS it changes.
- Cross-story contract → `sharedDecisions`.
- Story-local → its FIS.
- A prerequisite another story produces → name the producing task in the `sharedDecisions` entry stating it, and add a `dependsOn` edge to that story from each story needing it.
  Return unowned work to Step 5.

Refresh affected `sourceRefs` after amendments.
A story added by a Preflight answer keeps the approved source, including any amendments from Preflight.

- Return an unsupported FIS to Step 5.
- If still invalid, set its row’s `fis` to `null` and take Step 4’s partial-bundle stop.
- Report outstanding items and trades.

**Gate**: every Preflight item decided or assumed; every story has a valid FIS.

## Follow-up

Give the `plan.json` path, then close per the skill's Follow-up, taking the first dependency-ready story's FIS relative to the project root for `Otherwise`.
