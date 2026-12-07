# Several-Story Breakdown

Turn a written source into `plan.json` per `plan-schema.md` and one reviewed, preflighted FIS per story. Never author a FIS yourself: Step 5 gives each story its own subagent. Integrating a Preflight answer or an `ASSUMPTION:` line is not authoring.

## Workflow

### 1. Read the source

`OUTPUT_DIR` is the directory the skill's Output names for the source. Route each asset the stories build on – beside the source, or at the `Decisions`, `Design System`, `Mockups` and `Wireframes` entries – to the `assetRefs` of the stories that need it, so no story's spec re-reads every ADR. Module and context boundaries are in the `Models` Index entry's `architecture-model.json` and the `Domain Map` document, where present. An Index entry still named `Context Map` is read as the `Domain Map`.

Ask every gap the cut or a story's intent turns on, at requirements altitude – the outcome or user-visible end state, an actor, a threshold, an unhappy path – in one round per `preflight.md`'s sitting before any story is authored, since story subagents cannot ask. An answer is a requirement the stories are cut from: it goes into `prd.md` through the `andthen:clarify` skill's amendment for a `prd.md` source, else into `sharedDecisions` or the story's brief, since those are all a story subagent reads.

### 2. Cut the stories

Cut the fewest stories that cover the source, none overlapping, each a vertical slice demoable through every layer.
A story with no user-facing behavior (infrastructure, a migration) is cut by module and proven by tests.

- **Single-session rule**: a story fits one fresh-context exec run with headroom, the measure in the skill's step 3. An oversized story splits into thinner vertical slices, never into layers.
- **Walking skeleton**: where the source's main flow crosses several stories or code the plan does not change, the first story is that flow's walking skeleton; its `scope` says so and names the flow.
  Each story thickening it consumes that path, so it carries the skeleton in `dependsOn`.
- **Module fan-out**: where module boundaries are strong, a feature crossing modules splits along the seam into per-module stories, each vertical within its module, the interface pinned in `sharedDecisions`.
- Merge stories that touch substantially the same files, the walking skeleton and its thickeners excepted, or that chain with no independent demo ("define endpoint", "wire handler", "surface in UI").
- `dependsOn` holds every order the run must keep, because the executor reads no other field: a predecessor whose artifact, contract or decision the story consumes, or one that changes the same or adjacent lines.
  `andthen:exec-plan --worktree` runs two stories with no edge between them side by side, and fails the second merge where their lines overlap.
  Cut so the second kind is rare: one list or registry that every story edits orders them all.
- A story entry is a brief its authoring subagent reads once before the FIS supersedes it. Keep out what the FIS will state (scenarios, criteria, approach, file paths) and the source's rationale. Cite the source through `sourceRefs`; a story no source covers carries `provenance` saying why.

**Gate**: each seam is named once in domain terms in the owning story's `scope`.

### 3. Write `plan.json`

Write `OUTPUT_DIR/plan.json` per `plan-schema.md`, with its two optional arrays:

- `sharedDecisions`: one entry per real cross-story contract, an interface, name or abstraction two stories must agree on. Zero or one is normal, and an invented entry binds every story downstream. How stories execute – which checkout, one at a time or in parallel worktrees, which ports their servers bind – is never one, because the `andthen:exec-plan` run decides it.
- `bindingConstraints`: a pointer to each at-risk "must" or "must not" span in the source, never its text.

### 4. Check the cut _(only under `--stories-only`)_

Spawn one fresh reviewer subagent as in the skill's step 7, its prompt naming `self-review.md` § Bundle by absolute path, `plan.json`, and the source as Intent Context.
It applies that section's coherence and traceability checks to the story briefs: source coverage, overlapping scope, dependency gaps, and a cross-story contract `sharedDecisions` does not pin.

Then run `preflight.md` once over the cut, including the returned Notes whose `blocks:` is something other than `no`.
Its Ending gives each story's id, name, `dependsOn`, and scope in place of `Approach:`, and lists under `Assumed:` each returned Note with `blocks: no`, recorded as an `ASSUMPTION:` line where Step 1 lands an answer, because a later story run reads only those.
The run takes none of Steps 5–7 and goes on to the skill's step 10.

**Gate**: every item decided or assumed and landed where Step 1 says.

### 5. Author the FIS

- Spawn each author as a fresh implementer subagent invoking the `andthen:plan` skill with `--auto --batch story {story_id} of {OUTPUT_DIR}/plan.json`.
- When this pass includes the walking skeleton, author it first and write its row, as below, before dispatching the others, which read its FIS.
- Dispatch every other author in one parallel batch.

The `--batch` report returns the FIS path, `PHANTOM_SCOPE` entries, any `OVERSIZE:` line, and open items.

**Size signal**: an `OVERSIZE:` story is too broad. Re-cut it at Step 2, or trade the requirement its Architecture Decision names at Step 7, and author the resulting stories in its place.

A reported path is model output. Await every return, since a turn ended mid-batch writes no row, then check each against the story's canonical target (`plan-schema.md` § FIS identity) and the FIS's `**Plan**:` / `**Story-ID**:` header, and write the batch's rows in one pass, `status` staying `pending`: `fis` the basename, or literal `null` for invalid or missing output.

**Gate**: every story has a FIS, and every `OVERSIZE:` story is re-cut or a Step 7 trade item. A story left without one stops the run before Step 6 on a partial-bundle summary naming each story ID and its evidence.

### 6. Review the bundle

Spawn one fresh reviewer subagent as in the skill's step 7. Its prompt names `self-review.md` § FIS and § Bundle, `fis-authoring-guidelines.md` and `fis-contract.md` by absolute path, `plan.json`, every FIS path, and the source as Intent Context.

- Return an unowned chain leg the source requires to Steps 2 and 3 to assign it to a story or cut one.
- Author the new or changed briefs through Step 5, then have one fresh reviewer check those FIS and their seams.
- Send remaining Notes, `Scope trades:`, and cross-story contract changes to Step 7 with their story IDs.

**Gate**: the per-FIS rosters cover the latest version of every `stories[].fis`.

### 7. Preflight

Before it, take one second opinion, once per run.

- Spawn one fresh read-only oracle subagent with `plan.json`, every FIS, the source, the `Product` document, Step 6's return, and the items so far: Step 1's unasked gaps, the open items from each story's latest `--batch` report, and Step 6's residue.
  Its prompt names `self-review.md` § The contract by absolute path for the shape of a Note.
- It returns the answer it would give each item, with its evidence.
- It returns as a Note each answer that differs from, splits, or widens its item, and each guess an executor would still make that changes what gets built and that no item or Note names.
- Use an accepted replacement Note in place of the item it revises.
- Close an item on a line it cites only after reading that line, and where you keep your answer over its, offer its as an alternative.

Record each remaining item or Note with `blocks: no` as an `ASSUMPTION:` where it bites, replacing its earlier line if present.
Include these assumptions under `Assumed:` in the closing reply.
Run `preflight.md` once over every item and Note not recorded as an assumption, even when nothing is open.

When a sign-off or manual check's answer produces a state a story needs before it runs, use the pre-run state route below.

Integrate each other answer yourself where it is owned:

- Requirement-level → `prd.md` through the `andthen:clarify` skill's amendment for a `prd.md` source, else `sharedDecisions`; and each FIS it changes.
- Cross-story contract → `sharedDecisions`.
- Story-local → its FIS.
- An owner for a state stories need before they run → the owning task, named in the `sharedDecisions` entry stating the state, plus a `dependsOn` edge from every other story needing it, a new story through Steps 2, 3 and 5, or the named person's step in `sharedDecisions`.

**Gate**: every item decided or assumed; every story has a FIS.

## Follow-up

Close as the skill's Follow-up says, with the `plan.json` path before the `Next (fresh session):` line, whose `Otherwise` case is the first of these that applies:

- **Stopped at the cut, and the project has an `Issue Tracker` document or the plan cites a tracker item** – the `andthen:ship` skill on `<plan.json>`, because its pull request shares the cut and offers to publish it.
- **Stopped at the cut** – the `andthen:plan` skill on `story <id> of <plan.json>` for the first story with no dependencies.
- **Otherwise** – the `andthen:exec-plan` skill on the first dependency-ready story's FIS, relative to the project root, so a person reads every result, and any stop Preflight settled for their look, before the next story runs.
